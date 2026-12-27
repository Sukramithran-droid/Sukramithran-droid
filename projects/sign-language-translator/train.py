"""Train a classifier on data/samples.csv (label, 63 features)."""
import csv
import random

import torch
from torch import nn

from model import build

with open("data/samples.csv", newline="") as f:
    rows = list(csv.reader(f))
labels = sorted({r[0] for r in rows})
if len(labels) < 2:
    raise SystemExit("Record at least two different signs first.")
random.seed(0)
torch.manual_seed(0)
random.shuffle(rows)
x = torch.tensor([[float(v) for v in r[1:]] for r in rows])
y = torch.tensor([labels.index(r[0]) for r in rows])
split = int(len(rows) * 0.8)

model = build(len(labels))
optimizer = torch.optim.Adam(model.parameters(), lr=1e-3)
for _ in range(300):
    optimizer.zero_grad()
    nn.functional.cross_entropy(model(x[:split]), y[:split]).backward()
    optimizer.step()

model.eval()
with torch.no_grad():
    accuracy = (model(x[split:]).argmax(1) == y[split:]).float().mean().item()
print(f"held-out accuracy: {accuracy:.2%} on {len(rows) - split} samples")
torch.save({"labels": labels, "state": model.state_dict()}, "data/model.pt")
