"""Offline mesh preparation with the existing DC015 shapes and GLB writer.

Run Blender 5.3 in background mode with --factory-startup --python-exit-code 1
--python tools/DC017/Life/build_delivery.py. Only writes a new Delivery.glb.
"""
import hashlib
from pathlib import Path
import sys

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
sys.path.insert(0, str(REPO / "tools/DC015/Scene"))
from portable import StaticGLB, Workshop
from shapes import Shapes, grade


SOURCE = REPO / "game/Builds/Shadow014/Scene/Workshop.glb"
SOURCE_HASH = "6e57b61937937f6a0b2227a2a890c666e672d59ca1f6a422f33437e1b2f0e778"


def delivery(p, n):
    # One transform for body, wheels, shafts, harness, eyes, hair and cargo.
    # The outer wheel rests on the lower road verge, the other on the footway.
    p *= .86
    p[:, 0] += -3.51 + 2.02 * .86
    p[:, 1] += 1.15
    p[:, 2] += grade(p[:, 1]) - .045 * np.clip((p[:, 0] + 3.14) / .24, 0, 1)
    n[:, 1] -= .04 * n[:, 2]
    return np.ones(len(p), dtype=bool)


def neighbours(p, n):
    # Select complete blocks from the common clothing, face and letter atlases.
    # The bookseller stands at the shutter. The other pair exchange a letter.
    seller = (p[:, 0] < -3) & (np.abs(p[:, 1]) < 1.6)
    pair = (p[:, 0] > 3) & (p[:, 1] > 9)
    p[seller] += [-.10, -1.84, -.12177 + grade(-2.08)]
    p[pair] += [-7.65, -15.75, -.50161 + grade(-5.13)]
    # The old pavement rose six centimetres between the two soles.
    weight = np.clip((p[:, 2] - grade(-4.37)) / .6, 0, 1)
    p[pair & (p[:, 1] > -4.75), 2] -= .030 * (1 - weight[pair & (p[:, 1] > -4.75)])
    return seller | pair


def transfer(glb, slot, name):
    source = glb.source
    mesh = source.parts[slot]
    attrs = mesh["attributes"]
    def vectors(key):
        return source.array(attrs[key], 3)[:, [0, 2, 1]] * [1., -1., 1.]

    p, n = vectors("POSITION"), vectors("NORMAL")
    uv = source.array(attrs["TEXCOORD_0"], 2)
    tri = source.array(mesh["indices"], 1).reshape(-1, 3)
    keep = delivery(p, n) if 32 <= slot <= 42 else neighbours(p, n)
    if not keep.any() or (keep[tri].any(axis=1) != keep[tri].all(axis=1)).any():
        raise ValueError(f"Partial selection in {name}")
    faces = (keep.cumsum() - 1)[tri[keep[tri].all(axis=1)]]
    p, n = p[keep], n[keep]
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    material = source.doc["materials"][slot]["pbrMetallicRoughness"]
    glb.material(name, material["baseColorFactor"][:3], material["roughnessFactor"],
                 material["metallicFactor"], slot if "baseColorTexture" in material else None)
    glb.add(name, p, n, uv[keep], faces)


def crate(mesh, r, s, base):
    def board(mat, x, y, z, size):
        mesh.box(mat, (r+x, s+y, grade(s+y)+base+z), size, .04)

    for sign in (-1, 1):
        for i in range(4):
            wood = "Deal" if i % 2 else "Oak"
            board(wood, sign*.20, 0, .05+.088*i, (.022, .63, .082))
            board(wood, 0, sign*.304, .05+.088*i, (.38, .022, .082))
        for edge in (-1, 1):
            board("Oak", sign*.215, edge*.26, .182, (.028, .06, .364))
            for h in (.06, .30):
                board("Rivet", sign*.232, edge*.26, h, (.008, .015, .015))
        board("Strap", 0, sign*.234, .374, (.44, .022, .009))
    for i in range(5):
        board("Deal", (i-2)*.085, 0, .357, (.082, .62, .022))
    board("Paper", .214, -.06, .221, (.005, .205, .116))
    for i in range(3):
        board("Ink", .218, -.06, .195+.025*i, (.004, .12+.02*i, .009))


def shop(mesh):
    # Weathered, half-open shutters and brass fittings over the downhill sash.
    for s in (-3.54, -2.02):
        mesh.box("Oxide", (-4.65, s, 1.59), (.085, .54, 2.2))
        for i in range(21):
            mesh.box("Faded" if i % 4 else "Oxide", (-4.59, s, .706+.088*i),
                     (.062, .43, .079), tilt=-.42)
        for sign in (-1, 1):
            mesh.box("Oxide", (-4.575, s+.235*sign, 1.59), (.09, .064, 2.15))
            mesh.box("Strap", (-4.515, s, 1.59+.794*sign), (.025, .48, .055))
    for i, size in enumerate(((.21, 3.64, .29), (.31, 3.72, .07), (.40, 3.8, .065))):
        mesh.box("Oxide", (-4.73, -2.78, (2.933, 3.10, 3.17)[i]), size)
    mesh.box("Gilt", (-4.61, -2.78, 2.81), (.042, 3.62, .021))
    for i in range(24):
        mesh.box("Faded", (-4.58, -4.49+i*.148, 3.052), (.125, .087, .079))
    for r, s, z in ((-4.19, -1.46, 0), (-4.19, -1.46, .38), (-3.66, -1.58, 0),
                    (-3.69, 4.12, 0), (-3.69, 4.12, .38), (-3.67, 4.8, 0)):
        crate(mesh, r, s, z)
    for i in range(4):
        mesh.box("Paper", (-3.66, -1.58, grade(-1.58)+.429+i*.102),
                 (.32, .455-.022*i, .10), .04)
    for sign in (-1, 1):
        mesh.box("Strap", (-3.66, -1.58+sign*.116, grade(-1.58+sign*.116)+.789),
                 (.344, .018, .012), .04)


def check_left(name, triangles):
    points = triangles.reshape(-1, 3)
    r, s, h = points.T
    if r.min() < -5 or r.max() > -2.70 or (h-grade(s)).min() < -.055:
        raise ValueError(f"{name} outside the left verge")
    for lamp in (-3., 6.9):
        if np.hypot(s-lamp, r+3.43).min() < .22:
            raise ValueError(f"{name} overlaps the lamp")


def build():
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != SOURCE_HASH:
        raise ValueError("Unexpected Workshop source")
    glb = StaticGLB(Workshop(SOURCE), check_left)
    glb.doc["nodes"][0]["name"] = glb.doc["meshes"][0]["name"] = "Delivery"
    glb.doc["asset"]["generator"] = "DC017 Life"
    names = ("Tailored", "Leather", "Fittings", "Iris", "Eyelid", "Catchlight",
             "Rivet", "Oak", "Mane", "Clyde", "Deal", "Canvas", "Neighbours", "Letter")
    for slot, name in enumerate(names, 31):
        transfer(glb, slot, name)
    glb.material("Oxide", (.22, .038, .024), .46, texture=9)
    glb.material("Faded", (.33, .083, .041), .59, texture=9)
    glb.material("Strap", (.057, .028, .016), .42)
    glb.material("Paper", (.60, .435, .255), .78)
    glb.material("Ink", (.105, .062, .032), .71)
    glb.material("Gilt", (.588, .29, .068), .34, .57)
    mesh = Shapes()
    shop(mesh)
    mesh.export(glb)
    glb.write(HERE / "Delivery.glb")


if __name__ == "__main__":
    build()
