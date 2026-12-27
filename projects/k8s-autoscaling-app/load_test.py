"""Send concurrent requests: python load_test.py URL [seconds] [workers]"""
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor


def worker(url, end):
    ok = failed = 0
    while time.time() < end:
        try:
            urllib.request.urlopen(url, timeout=10).read()
            ok += 1
        except OSError:
            failed += 1
            time.sleep(0.2)
    return ok, failed


if __name__ == "__main__":
    url = sys.argv[1]
    seconds = int(sys.argv[2]) if len(sys.argv) > 2 else 180
    workers = int(sys.argv[3]) if len(sys.argv) > 3 else 20
    end = time.time() + seconds
    with ThreadPoolExecutor(workers) as pool:
        results = list(pool.map(lambda _: worker(url, end), range(workers)))
    print("ok:", sum(r[0] for r in results), "failed:", sum(r[1] for r in results))
