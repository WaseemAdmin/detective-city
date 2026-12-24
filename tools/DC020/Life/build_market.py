"""Recompose DC017 Delivery with Blender's bundled Python and NumPy, offline."""
import hashlib
import json
from pathlib import Path
import struct
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(TOOLS / "DC015/Scene"))
from portable import Workshop

SOURCE = TOOLS / "DC017/Life/Delivery.glb"
EXPECTED = "deeb8f44195f6b1d0bd9e4e66e9ed785791d856aca603b5a8e4be65bf0f5f313"


def groups(index, points):
    # Primitive order matters. Cart planks and loose crates share materials.
    x, y = points[:, :2].T
    if 1 <= index <= 11:
        return np.full(len(x), "team")
    if index in (0, 12, 13):
        return np.where(x < -3, "exchange", "seller")
    if index >= 18 or index == 16:
        return np.where(y < -4.48, "shutters", np.where(x < 0, "stack", "goods"))
    return np.full(len(x), "shutters")


def arrange(name, p, n):
    # Metres in UE axis order. The two letter carriers move together.
    if name in ("shutters", "goods"):
        return p, n
    old_x, old_y, x, y, angle, scale = {
        "team": (0, -3.51, 3.95, 2.34, -15, 1.07),
        "exchange": (-4.75, -3.69, 6.75, -1.32, 22, 1),
        "seller": (-2.08, -4.15, 1.25, 4.04, 55, 1),
        "stack": (-1.52, -3.92, .10, -2.40, 0, 1),
    }[name]
    c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
    rotation = np.array([[c, s], [-s, c]])
    # Remove the old road profile, including the DC017 wheel on the kerb.
    p[:, 2] -= .04 * p[:, 0]
    if name == "team":
        p[:, 2] += .045 * np.clip((p[:, 1]+3.14)/.24, 0, 1)
    p[:, :2] = (p[:, :2] - [old_x, old_y]) @ rotation * scale + [x, y]
    bank = 0 if name == "seller" else -np.sign(y)*.015
    p[:, 2] = p[:, 2]*scale + .04*p[:, 0] + bank*p[:, 1]
    if name in ("team", "stack"):
        n[:, 0] += .04*n[:, 2]
    n[:, :2] = n[:, :2] @ rotation
    if name in ("team", "stack"):
        n[:, :2] -= n[:, 2:3]*[.04, bank]
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    return p, n


def project(points):
    x, y, z = (points - [-4.65, .85, 1.13]).T
    pitch = np.radians(-1.5)
    depth = x*np.cos(pitch) + z*np.sin(pitch)
    factor = 540 / np.tan(np.radians(27)) / depth
    return np.column_stack((960+y*factor, 540-(z*np.cos(pitch)-x*np.sin(pitch))*factor))


def report(placed):
    for name, pieces in placed.items():
        points = np.vstack(pieces)
        if name == "shutters":
            continue  # Retained behind or outside the hero frustum.
        xy = project(points)
        print(name, "UE cm", np.round(points.min(0)*100), np.round(points.max(0)*100),
              "pixels", xy.min(0).round(), xy.max(0).round())
        if name == "goods":
            continue
        x, y, z = points.T
        gap = z - .04*x
        if name != "seller":
            gap += .015*np.abs(y)
            if np.abs(y).max() >= 3:
                raise ValueError(f"{name} crosses kerb")
        if abs(gap.min()) > .01 or xy.min() < 0 or xy[:, 0].max() >= 1920:
            raise ValueError(f"{name} contact or framing failure")


def build():
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Unexpected DC017 source")
    source = Workshop(SOURCE)
    doc = source.doc
    source.blob = memoryview(bytearray(source.blob))
    placed = {}
    for i, part in enumerate(doc["meshes"][0]["primitives"]):
        attrs = part["attributes"]
        pos = source.array(attrs["POSITION"], 3)
        normal = source.array(attrs["NORMAL"], 3)
        p = pos[:, [2, 0, 1]] * [-1., 1., 1.]
        n = normal[:, [2, 0, 1]] * [-1., 1., 1.]
        names = groups(i, p)
        faces = source.array(part["indices"], 1).reshape(-1, 3)
        if (names[faces] != names[faces[:, :1]]).any():
            raise ValueError("Placement splits a triangle")
        for name in np.unique(names):
            mask = names == name
            p[mask], n[mask] = arrange(name, p[mask], n[mask])
            placed.setdefault(name, []).append(p[mask])
        pos[:] = p[:, [1, 2, 0]] * [1, 1, -1]
        normal[:] = n[:, [1, 2, 0]] * [1, 1, -1]
        doc["accessors"][attrs["POSITION"]].update(min=pos.min(0).tolist(), max=pos.max(0).tolist())
    report(placed)
    doc["nodes"][0]["name"] = doc["meshes"][0]["name"] = "WatchMarket"
    doc["asset"]["generator"] = "DC020 Life from DC017 Delivery"
    header = json.dumps(doc, separators=(",", ":"), allow_nan=False).encode()
    header += b" " * (-len(header) % 4)
    size = 28 + len(header) + len(source.blob)
    data = struct.pack("<4sIII4s", b"glTF", 2, size, len(header), b"JSON") + header
    data += struct.pack("<I4s", len(source.blob), b"BIN\0") + source.blob
    with (HERE / "WatchMarket.glb").open("xb") as file:
        file.write(data)
    print(hashlib.sha256(data).hexdigest())


if __name__ == "__main__":
    build()
