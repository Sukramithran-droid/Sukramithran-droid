"""Web server: records training samples and predicts signs."""
import csv
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field

from features import normalize

app = FastAPI()
DATA = Path("data")
loaded = None


class Hand(BaseModel):
    points: list[list[float]]


class Sample(Hand):
    label: str = Field(min_length=1, max_length=30, pattern=r"^[A-Za-z0-9 ]+$")


def features(hand):
    try:
        return normalize(hand.points)
    except ValueError as error:
        raise HTTPException(422, str(error))


@app.get("/")
def index():
    return FileResponse("static/index.html")


@app.post("/samples")
def add_sample(sample: Sample):
    row = features(sample)
    DATA.mkdir(exist_ok=True)
    with open(DATA / "samples.csv", "a", newline="") as f:
        csv.writer(f).writerow([sample.label, *row])
    return {"saved": sample.label}


@app.post("/predict")
def predict(hand: Hand):
    global loaded
    row = features(hand)
    import torch
    from model import build

    if loaded is None:
        if not (DATA / "model.pt").exists():
            raise HTTPException(409, "Train the model first")
        saved = torch.load(DATA / "model.pt", weights_only=True)
        model = build(len(saved["labels"]))
        model.load_state_dict(saved["state"])
        loaded = (model.eval(), saved["labels"])
    model, labels = loaded
    with torch.no_grad():
        probabilities = model(torch.tensor([row])).softmax(1)[0]
    best = int(probabilities.argmax())
    return {"label": labels[best], "confidence": float(probabilities[best])}
