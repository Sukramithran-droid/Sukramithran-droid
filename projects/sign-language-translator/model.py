from torch import nn


def build(classes):
    return nn.Sequential(nn.Linear(63, 64), nn.ReLU(), nn.Linear(64, classes))
