"""Verify the binary, including camera clearance and texel density in exported space."""
from math import radians, tan
from pathlib import Path
import json
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "DC015/Scene"))
from portable import Workshop


def verify(path, sources):
    glb = Workshop(path)
    doc = glb.doc
    assert len(doc["nodes"]) == 1 and doc["nodes"][0]["mesh"] == 0
    assert not ({"matrix","translation","scale","rotation"} & doc["nodes"][0].keys())
    assert all("uri" not in b for b in doc["buffers"]) and not doc.get("images")
    triangles, scales, lamps = [], [], []
    for part in doc["meshes"][0]["primitives"]:
        name = doc["materials"][part["material"]]["name"]
        assert name.startswith(("Stone_", "Coping_", "Iron_", "Glass_"))
        assert part.get("mode", 4) == 4
        indices = glb.array(part["indices"], 1).reshape(-1,3)
        def attrib(key, width):
            return glb.array(part["attributes"][key], width).astype(float)[indices]
        points = attrib("POSITION", 3)
        uv = attrib("TEXCOORD_0", 2)
        normals = attrib("NORMAL", 3)
        assert all(np.isfinite(a).all() for a in (points, uv, normals))
        assert np.allclose(np.linalg.norm(normals, axis=2), 1., atol=.001)
        a,b,c = points.transpose(1,0,2)
        cross = np.cross(b-a,c-a)
        assert ((cross * normals.sum(axis=1)).sum(axis=1) > 0).all(), name
        # glTF (r,h,-s) to street metres (s,r,h).
        xyz = points[:,:,[2,0,1]] * [-1.,1.,1.]
        triangles.append(xyz)
        if name.startswith("Glass_"):
            lamps.append(xyz.reshape(-1,3))
        if name.startswith(("Stone_", "Coping_")):
            length = np.linalg.norm(np.roll(points,1,1)-points, axis=2)
            tile = np.linalg.norm(np.roll(uv,1,1)-uv, axis=2)
            take = length >= .005
            scales.append(2048 * tile[take]/length[take])
    density = np.concatenate(scales)
    assert np.allclose(density, 2048/3.8, rtol=.005), (density.min(),density.max())
    t = np.concatenate(triangles)
    s,r,z = t.transpose(2,0,1)
    clearance = z-.04*s
    road = (r.min(axis=1) <= 3.) & (r.max(axis=1) >= -3.)
    assert clearance[road].min() >= 3.40
    assert clearance.max() <= 6.00 and clearance.min() > -.001
    assert np.abs(r).max() < 5 and s.min() > 5.76 and s.max() <= 15
    crown = clearance[(np.abs(r) < .20) & (s < 12.2)].min()
    assert 4.7 < crown < 5.0
    # Conservative vertical margin even if every high point crossed the sightline.
    margins = []
    for eye in (-12.22,-9.22,-6.22):
        h = 1.62+.04*eye
        slope = (22.595-h)/(63.30-eye)
        margins.append((slope-((z-h)/(s-eye)).max())*540/tan(radians(26)))
    assert min(margins) > 20
    cores = np.concatenate(lamps)
    assert len(sources) == 2
    for source in sources:
        group = cores[np.linalg.norm(cores*100-source,axis=1)<30]
        assert np.allclose((group.min(0)+group.max(0))*50, source, atol=.1)
    print("Bridge PASS", len(t), "triangles", len(glb.parts), "slots")
    print("UE cm bounds", t.min((0,1))*100, t.max((0,1))*100)
    print("Road clearance / near crown m", clearance[road].min(), crown)
    print("Clapper margin px", margins)
    print("2K px/m edges >=5mm", density.size, density.min(),density.max())


if __name__ == "__main__":
    verify(HERE/"Bridge.glb", json.loads((HERE/"lights.json").read_text()))
