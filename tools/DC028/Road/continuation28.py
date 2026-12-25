"""Blender fit to the nonplayable end spans measured on DC027 WornCourses."""
import sys
from pathlib import Path
import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
from survey28 import panel, read_height, sources, ROOT, StaticGLB
from portable import Workshop


def main():
    source = ROOT.parents[1] / "DC027/Stage/Saved/Validated/WornCourses.glb"
    original = Workshop(source)
    lengths = np.concatenate([-100 * original.array(p["attributes"]["POSITION"], 3)[:, 2]
                              for p in original.parts.values()])
    if not (-1504 < lengths.min() < -1500 and 4600 < lengths.max() < 4604):
        raise ValueError("Unexpected existing extent")
    spec = sources()["Setts28"]
    scan = read_height(spec["disp"])
    # Match the entire boundary ring vertex for vertex, then lower distant density.
    for seam, end in [(-500, -1500), (1000, 4600)]:
        steps = np.linspace(0, 1, 202 if seam < 0 else 421)
        x = seam + (end-seam) * (.36*steps + .64*steps**2)
        y = np.linspace(-300, 300, 401)
        p, n, uv, faces = panel(*np.meshgrid(np.sort(x), y), scan, spec["cm"], False)
        for label, lo, hi, centre in ([("West28", 0, 201, -1000)] if seam < 0 else
                                      [("Rise28", 0, 270, 1900), ("Far28", 270, 420, 3700)]):
            ids = np.arange(p.shape[0]).reshape(401, -1)[:, lo:hi+1].ravel()
            local = p[ids].copy()
            local[:, 1] -= centre / 100
            indices = np.full(len(p), -1)
            indices[ids] = np.arange(len(ids))
            tri = indices[faces]
            save(label, local, n[ids], uv[ids], tri[(tri >= 0).all(axis=1)])


def save(label, pos, normals, uv, tri):
    mesh = bpy.data.meshes.new(label)
    mesh.from_pydata(pos.tolist(), [], tri.tolist())
    if mesh.validate():
        raise ValueError("Invalid end spans")
    out = StaticGLB(None, lambda *_: None)
    out.doc["meshes"][0]["name"] = out.doc["nodes"][0]["name"] = label
    out.material("Setts28", (.22, .21, .19), .38)
    out.add("Setts28", pos, normals, uv, tri)
    out.write(ROOT / (label + ".glb"))


if __name__ == "__main__":
    main()
