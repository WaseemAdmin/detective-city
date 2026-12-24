"""Rework the existing DC017 course rings in place on an offline copy, in cm."""
from hashlib import sha256
from pathlib import Path

import numpy as np

from portable import Workshop


SOURCE = Path("C:/Hackathon/DC015/RainyCloseFrames/Courses.glb")
EXPECTED = "1b18545813a08882995d88dd8ccd064f9b41182cedd80993801eaeaa24e19a9f"
# Horizontal water lines in short hollows. Long runs of standing water would
# be implausible on a 4% hill. The axes below are radii, not diameters.
POOLS = ((-201, 168, 19, 26), (-151, 196, 16, 20), (-120, 214, 12, 27),
         (-77, 222, 20, 33), (-31, 246, 14, 25), (37, 264, 21, 21),
         (-140, -185, 15, 25), (147, -225, 21, 33), (305, -71, 16, 25),
         (475, -259, 18, 30), (854, 215, 22, 38))


def grade(x, y):
    return .04*x - .015*np.abs(y)


def protected(p):
    x, y = p[..., :2].T
    return ((x < -500) | (x > 1000) | (np.abs(y) > 299.8) |
            ((abs(x+165) < 70) & (abs(y+47) < 70)) |  # Hero contact patch
            ((x > 92) & (x < 813) & (y > 8)) |       # Hooves and wheels
            ((x > 523) & (x < 831) & (y < -30)) |    # Letter carriers
            ((abs(x-10) < 105) & (y < -165)))        # Freight


def wear(points, normals, rng):
    stones = points.reshape(-1, 31, 3)
    keep = protected(points).reshape(-1, 31).any(1)
    original = stones[keep].copy()
    p = stones[~keep]
    c = p[:, :1]
    v = p[:, 1:].reshape(-1, 3, 10, 3)
    # Vary individual lips and joint openings without sliding neighbouring
    # stones into one another. Keep the three rings in radial order.
    d = v[:, :, :, :2] - c[:, None, :, :2]
    chip = rng.random((len(p), 1, 10))**7
    inward = rng.uniform(.002, .035, (len(p), 1, 1)) + .087*chip
    v[..., :2] -= d * inward[..., None]
    v[:, 0, :, 2] -= rng.uniform(.1, 1.25, (len(p), 10))
    v[:, 1, :, 2] -= .80*chip[:, 0]
    v[:, 2, :, 2] -= .52*chip[:, 0]
    x, y, z = p.transpose(2, 0, 1)
    rut = np.exp(-((np.abs(y-6*np.sin(x*.036))-89)/19)**2)
    z += rng.uniform(-.42, .17, (len(p), 1)) - .38*rut
    z += .13*np.sin(x*.31+y*.15) + .11*np.sin(y*.34-x*.13)
    for a, b, rx, ry in POOLS:
        radius = ((x-a)/rx)**2 + ((y-b)/ry)**2
        z -= np.maximum(0, 1-radius/1.52)**2 * 1.26
    stones[~keep] = p
    # Blend top normals with each newly cut face. Keep the steep joint normals.
    n = normals.reshape(-1, 31, 3)
    edge = p[:, 21:] - c
    face = np.cross(edge, np.roll(edge, -1, axis=1))
    face *= np.sign(face[..., 2:])
    face /= np.linalg.norm(face, axis=2, keepdims=True)
    top = n[~keep, 21:]
    top += .65*(face + np.roll(face, 1, axis=1))
    n[~keep, 21:] = top / np.linalg.norm(top, axis=2, keepdims=True)
    assert np.array_equal(stones[keep], original)
    return int((~keep).sum())


def water():
    # The outer ring sinks into the bedding. The stone crowns cut through the
    # horizontal interior, fragmenting the reflected light around real edges.
    pts, faces, uv = [], [], []
    count = 44
    for k, (a, b, rx, ry) in enumerate(POOLS):
        i = len(pts)
        level = grade(a, b) - .13
        pts.append((a, b, level))
        uv.append((.5, .5))
        for radius in (.81, 1):
            for j in range(count):
                t = 2*np.pi*j/count
                r = radius*(1 + .08*np.sin(5*t+k) + .11*np.cos(3*t-k) + .06*np.sin(9*t))
                x, y = a + rx*r*np.cos(t), b + ry*r*np.sin(t)
                pts.append((x, y, level if radius < 1 else grade(x, y)-2.65))
                uv.append((.5+(y-b)/240, .5-(x-a)/240))
        for j in range(count):
            u, v = i+1+j, i+1+(j+1)%count
            faces.extend(((i,v,u), (u,v,u+count), (v,v+count,u+count)))
    p = np.array(pts)
    if protected(p).any():
        raise ValueError("Pool overlaps protected pavement")
    return p, np.tile((0., 0., 1.), (len(p), 1)), np.array(uv), np.array(faces)


def build(out):
    if sha256(SOURCE.read_bytes()).hexdigest() != EXPECTED:
        raise ValueError("Unexpected DC017 paving revision")
    road = Workshop(SOURCE)
    rng = np.random.default_rng(18901110)
    changed = 0
    for idx, part in road.parts.items():
        attrs = part["attributes"]
        name = road.doc["materials"][idx]["name"]
        p = road.array(attrs["POSITION"], 3)[:, [2,0,1]] * [-100.,100.,100.]
        n = road.array(attrs["NORMAL"], 3)[:, [2,0,1]] * [-1.,1.,1.]
        uv = road.array(attrs["TEXCOORD_0"], 2)
        tri = road.array(part["indices"], 1).reshape(-1,3)
        changed += wear(p, n, rng)
        if name == "Road_Water":
            q, normals, coords, faces = water()
            tri = np.vstack((tri, faces + len(p)))
            p, n, uv = np.vstack((p, q)), np.vstack((n, normals)), np.vstack((uv, coords))
        out.add(name, p, n, uv, tri)
    return dict(changed=changed, pools=len(POOLS), source_sha256=EXPECTED)
