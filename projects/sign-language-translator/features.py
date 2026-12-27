"""Turn 21 hand landmarks into position and size independent features."""


def normalize(points):
    if len(points) != 21 or any(len(p) != 3 for p in points):
        raise ValueError("expected 21 (x, y, z) points")
    wrist = points[0]
    shifted = [v - w for p in points for v, w in zip(p, wrist)]
    scale = max(abs(v) for v in shifted) or 1.0
    return [v / scale for v in shifted]
