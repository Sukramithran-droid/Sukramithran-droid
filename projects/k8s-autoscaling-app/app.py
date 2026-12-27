"""Small CPU-bound API used to demonstrate Kubernetes autoscaling."""
import hashlib
import socket

from fastapi import FastAPI, Query

app = FastAPI(title="Autoscaling demo")


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/work")
def work(rounds: int = Query(200_000, ge=1, le=2_000_000)):
    digest = b"seed"
    for _ in range(rounds):
        digest = hashlib.sha256(digest).digest()
    return {"pod": socket.gethostname(), "digest": digest.hex()[:16]}
