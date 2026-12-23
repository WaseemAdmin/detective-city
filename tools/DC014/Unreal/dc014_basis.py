"""Find the importer's yaw and unit scale from the shared world bounds."""
import math


def xyz(value):
    return value["x"], value["y"], value["z"]


def basis(point, quarter, factor=1.0):
    x, y, z = xyz(point)
    a, b = z, x
    for _ in range(quarter):
        a, b = -b, a
    return tuple(axis * factor for axis in (a, b, y))


def infer(scene, low, high):
    """Do not silently guess if UE moves the pivot, changes axes or drops sections."""
    candidates = []
    for turn in range(4):
        a, b = (basis(scene[key], turn) for key in ("minimum", "maximum"))
        expected = [min(pair) for pair in zip(a, b)] + [max(pair) for pair in zip(a, b)]
        for scale in (100.0, 1.0):
            errors = [abs(actual / scale - ref) for actual, ref in zip((*low, *high), expected)]
            if all(math.isfinite(e) for e in errors):
                candidates.append((max(errors), turn, scale))
    candidates.sort()
    if not candidates or candidates[0][0] > .08 or candidates[1][0] < .08:
        raise ValueError(f"Import bounds mismatch or ambiguous orientation. Inspect pivot and scale. {candidates[:2]}")
    return candidates[0][1:]
