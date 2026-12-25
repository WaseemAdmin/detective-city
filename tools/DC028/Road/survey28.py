"""Blender fitting of scanned stone to the inherited camber and four inlets."""
import json
import sys
from pathlib import Path

import bpy
import numpy as np

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "DC015/Scene"))
from portable import StaticGLB
from stock28 import ROOT, sources, digest

DRAINS = [(-115, 288), (261, 288), (483, -288), (-309, -288)]


def read_height(path):
    img = bpy.data.images.load(str(path))
    img.colorspace_settings.name = 'Non-Color'
    w, h = img.size
    pixels = np.empty(h * w * 4, dtype=np.float32)
    img.pixels.foreach_get(pixels)
    red = pixels.reshape(h, w, 4)[::-1, :, 0].copy()
    bpy.data.images.remove(img)
    low, high = np.percentile(red, [4, 95])
    if not 0 <= low < high <= 1:
        raise ValueError(path)
    print(path.name, w, h, "percentiles", low, high)
    return red, float(low), float(high)


def relief(scan, u, v):
    red, low, high = scan
    h, w = red.shape
    sample = red[(v * h).astype(int) % h, (u * w).astype(int) % w]
    return np.clip((sample - low) / (high - low), -.45, 1.15)


def fit_road(x, y, height):
    z = x * .04 - np.abs(y) * .015 + (height - .82) * .77
    # Lower the scan under the surveyed ironwork without cutting its frame.
    for a, b in DRAINS:
        dx = np.clip((19 - abs(x-a)) / 3, 0, 1)
        dy = np.clip((12 - abs(y-b)) / 2, 0, 1)
        z -= dx * dy * 1.75
    return z


def panel(x, y, scan, size, side):
    # The +90 degree actor yaw maps Blender's local X across the street.
    u = (y + 400 + 1.35*np.sin(x*.019) + .42*np.sin(.043*y)) / size
    v = (1100 - x + 1.8*np.sin(y*.018 + x*.006)) / size
    height = relief(scan, u, v)
    if side:
        z = x * .04 + .28 + .24 * height
    else:
        z = fit_road(x, y, height)
    dz_y, dz_x = np.gradient(z, y[:, 0], x[0, :])
    pos = np.stack([y, x, z], axis=-1).reshape(-1, 3) / 100
    n = np.stack([-dz_y, -dz_x, np.ones_like(x)], axis=-1).reshape(-1, 3)
    n /= np.linalg.norm(n, axis=1)[:, None]
    uv = np.stack([u, v], axis=-1).reshape(-1, 2)
    ids = np.arange(x.size).reshape(x.shape)[:-1, :-1].ravel()
    w = x.shape[1]
    faces = np.vstack([ids[:, None] + t for t in ([0,w,w+1], [0,w+1,1])])
    return pos, n, uv, faces


def bake(name, spec, side):
    scan = read_height(spec["disp"])
    blocks = []
    count = 0
    for start, end in ([(-438, -318), (318, 438)] if side else [(-300, 300)]):
        x = np.arange(-402, 425, 2) if side else np.linspace(-500, 1000, 1001)
        y = np.linspace(start, end, 81 if side else 401)
        pos, normal, uv, tri = panel(*np.meshgrid(x, y), scan, spec["cm"], side)
        blocks.append((pos, normal, uv, tri + count))
        count += len(pos)
    pos, normal, uv, tri = [np.vstack(group) for group in zip(*blocks)]
    # Preserve the survey UVs exactly through the project's static mesh exporter.
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(pos.tolist(), [], tri.tolist())
    if mesh.validate() or len(mesh.polygons) != len(tri):
        raise ValueError(name)
    mesh.update()
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    uv_layer = mesh.uv_layers.new(name="Survey")
    uv_layer.data.foreach_set("uv", (uv[tri.ravel()] * (1, -1) + (0, 1)).astype('f').ravel())
    out = StaticGLB(None, lambda *_: None)
    out.doc["meshes"][0]["name"] = out.doc["nodes"][0]["name"] = name
    out.material(name, (.22, .21, .19), .38)
    out.add(name, pos, normal, uv, tri)
    path = ROOT / (name + ".glb")
    out.write(path)
    return dict(height=scan[1:], triangles=len(tri), sha=digest(path))


if __name__ == "__main__":
    ROOT.mkdir(exist_ok=True, parents=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    record = {k: bake(k, v, k == "Flags28") for k, v in sources().items()}
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT / "Survey28.blend"))
    (ROOT / "Survey.json").write_text(json.dumps(record, indent=2))
    print("DC028 survey", record)
