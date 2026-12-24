"""Offline DC020 extraction. Run once with Blender 5.3's bundled Python and -B."""
from hashlib import sha256
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "DC015/Scene"))
from portable import StaticGLB, Workshop

BASE = Path("C:/Hackathon/DC015")
STREET = "56ab90e89b87b3b110e9eedd54d4b57e42d5bb3ac92b7d2f3eacab85f8c3d4be"
ROAD = "1b18545813a08882995d88dd8ccd064f9b41182cedd80993801eaeaa24e19a9f"
ANCHOR = np.array([-165., -47.])
ANGLE = np.radians(7 - 45)
ROTATE = np.array([[np.cos(ANGLE), np.sin(ANGLE)], [-np.sin(ANGLE), np.cos(ANGLE)]])


def source(name, digest):
    path = BASE / name
    if sha256(path.read_bytes()).hexdigest() != digest:
        raise ValueError(f"Check the baked source revision of {name}")
    return Workshop(path)


def geometry(reader, part):
    def vector(key):
        return reader.array(part["attributes"][key], 3)[:, [2, 0, 1]] * [-1., 1., 1.]
    faces = reader.array(part["indices"], 1).reshape(-1, 3)
    return vector("POSITION") * 100, vector("NORMAL"), faces


def paving():
    """Keep actual clipped stone faces under the contact fade, including bevels."""
    road = source("RainyCloseFrames/Courses.glb", ROAD)
    points, normals, triangles = [], [], []
    for part in road.parts.values():
        p, n, f = geometry(road, part)
        near = (np.abs(p[:, :2] - ANCHOR) < [39, 36]).all(axis=1)
        selected = f[near[f].any(axis=1)]
        if selected.size:
            ids, local = np.unique(selected.ravel(), return_inverse=True)
            triangles.append(local.reshape(-1, 3) + sum(map(len, points)))
            points.append(p[ids])
            normals.append(n[ids])
    return tuple(np.concatenate(group) for group in (points, normals, triangles))


def surface_at(samples, stones):
    """Vertical triangle intersections in cm. Open joints have no surface hit."""
    a, b, c = stones.transpose(1, 0, 2)
    u, v = b - a, c - a
    det = u[:, 0]*v[:, 1] - u[:, 1]*v[:, 0]
    dx, dy = (samples[:, None, :] - a[:, :2]).transpose(2, 0, 1)
    with np.errstate(divide="ignore", invalid="ignore"):
        i = (dx*v[:, 1] - dy*v[:, 0]) / det
        j = (dy*u[:, 0] - dx*u[:, 1]) / det
        hit = (i >= 0) & (j >= 0) & (i + j <= 1)
        height = a[:, 2] + i*u[:, 2] + j*v[:, 2]
    return np.where(hit, height, -np.inf).max(axis=1)


def settle(p, normals, stones):
    # Undo the original longitudinal sole tilt before changing the heading.
    # The DC015 anchor and the upper body's original rigid pose are preserved.
    p -= [60., 380., 2.4]
    dx = p[:, 0].copy()
    p[:, :2] = p[:, :2] @ ROTATE
    height = p[:, 2].copy()
    low = height < 24.
    height[low] = (height[low] - .04*dx[low]) / (1 - .04*dx[low]/24.)
    weight = np.clip(1 - height/24., 0, 1)
    normals[:, 0] += .04*weight*normals[:, 2]
    normals[low, 2] *= 1 - .04*dx[low]/24.
    normals[:, :2] = normals[:, :2] @ ROTATE
    x, y = p[:, :2].T.copy()
    p[:, :2] += ANCHOR
    p[:, 2] = height + ANCHOR @ [.04, .015]
    tilt = .04*x + .015*y
    p[:, 2] += tilt*weight
    # Split the splayed boots between their long axes. Fit each independently
    # to the highest supporting stone, easing the adjustment out by mid-shin.
    for side in (-1, 1):
        boot = low & (side*(y + .22*x) > 0)
        sole = boot & (height < .55)
        if not sole.any():
            continue
        gap = p[sole, 2] - surface_at(p[sole, :2], stones)
        gap = gap[np.isfinite(gap)]
        if len(gap) < 10:
            raise ValueError("Insufficient boot support")
        offset = -.08 - gap.min()
        if abs(offset) > 1.5:
            raise ValueError("Boot exceeds the paved surface tolerance")
        p[boot, 2] += offset*weight[boot]
        tilt[boot] += offset
        print(f"Boot {side:+d} hits {len(gap)}, shift {offset:.3f} cm")
    normals[low, 2] /= 1 - tilt[low]/24.
    normals[:, :2] -= (weight*normals[:, 2])[:, None] * [.04, .015]
    normals /= np.linalg.norm(normals, axis=1)[:, None]


def add(glb, name, p, n, uv, faces):
    glb.material(name, (.5, .5, .5), .7)
    glb.add(name, p[:, [1, 0, 2]] / 100, n[:, [1, 0, 2]], uv, faces)


def build():
    street = source("BellCloseFrames/StairStreet.glb", STREET)
    glb = StaticGLB(street, lambda *_: None)
    glb.doc["asset"]["generator"] = "DC020 WatchClose"
    glb.doc["nodes"][0]["name"] = glb.doc["meshes"][0]["name"] = "WatchDetective"
    for key in ("textures", "images"):
        del glb.doc[key]
    ground, normal, indices = paving()
    for slot in (19, 20):
        part = street.parts[slot]
        name = street.doc["materials"][slot]["name"].removeprefix("Slot_Daniel_")
        p, n, faces = geometry(street, part)
        settle(p, n, ground[indices])
        add(glb, "Hero_" + name, p, n, street.array(part["attributes"]["TEXCOORD_0"], 2), faces)
    # UV encodes the local ground plane in metres around the boot pivot.
    ground[:, 2] += .075
    add(glb, "Hero_Contact", ground, normal, .5 + (ground[:, :2]-ANCHOR)/100, indices)
    glb.write(HERE / "WatchDetective.glb")


if __name__ == "__main__":
    build()
