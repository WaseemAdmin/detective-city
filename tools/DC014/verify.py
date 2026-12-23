"""Offline validation of the exported glTF subset, camera contract and axis solver."""
import json
import math
from pathlib import Path
import struct
import sys

from Unreal.dc014_basis import basis, infer


def verify(root):
    if not __debug__:
        raise RuntimeError("Use Python with assertions enabled.")
    info = json.loads((root / "match.json").read_text(encoding="utf-8-sig"))
    blob = (root / "Workshop.glb").read_bytes()
    assert struct.unpack_from("<4sII", blob) == (b"glTF", 2, len(blob))
    n, name = struct.unpack_from("<I4s", blob, 12)
    assert name == b"JSON"
    doc = json.loads(blob[20:20+n])
    size, name = struct.unpack_from("<I4s", blob, 20+n)
    data = memoryview(blob)[28+n:]
    assert name == b"BIN\x00" and len(data) == size == doc["buffers"][0]["byteLength"]

    def view(i):
        item = doc["bufferViews"][i]
        start = item["byteOffset"]
        end = start + item["byteLength"]
        assert start % 4 == 0 and start < end <= len(data)
        return data[start:end]

    def array(i, kind):
        item = doc["accessors"][i]
        assert item["type"] == kind
        assert item["componentType"] == (5125 if kind == "SCALAR" else 5126)
        block = view(item["bufferView"])
        count = item["count"]
        dim = {"SCALAR": 1, "VEC3": 3, "VEC2": 2}[kind]
        assert len(block) == 4 * count * dim and count > 0
        if kind == "SCALAR":
            return block.cast("I")
        floats = block.cast("f")
        assert all(map(math.isfinite, floats))
        return floats

    for image in doc["images"]:
        assert bytes(view(image["bufferView"])[:8]) == bytes.fromhex("89504e470d0a1a0a")
    total = 0
    low, high = [math.inf]*3, [-math.inf]*3
    for part in doc["meshes"][0]["primitives"]:
        attr = part["attributes"]
        pos = array(attr["POSITION"], "VEC3")
        count = len(pos)//3
        assert len(array(attr["NORMAL"], "VEC3")) == 3*count
        assert len(array(attr["TEXCOORD_0"], "VEC2")) == 2*count
        indices = array(part["indices"], "SCALAR")
        assert max(indices) < count and len(indices) % 3 == 0
        total += len(indices)//3
        pbr = doc["materials"][part["material"]]["pbrMetallicRoughness"]
        if "baseColorTexture" in pbr:
            image = doc["textures"][pbr["baseColorTexture"]["index"]]["source"]
            assert image < len(doc["images"])
        item = doc["accessors"][attr["POSITION"]]
        for axis in range(3):
            values = pos[axis::3]
            a, b = min(values), max(values)
            assert abs(a-item["min"][axis]) < .0001 and abs(b-item["max"][axis]) < .0001
            if axis == 2:
                a, b = -b, -a
            low[axis] = min(low[axis], a)
            high[axis] = max(high[axis], b)
    assert total == info["triangles"] and len(doc["materials"]) == info["materials"]
    for axis, key in enumerate("xyz"):
        assert abs(low[axis]-info["minimum"][key]) < .001
        assert abs(high[axis]-info["maximum"][key]) < .001
    for quarter in range(4):
        for scale in (1, 100):
            pairs = list(zip(*(basis(info[k], quarter, scale) for k in ("minimum", "maximum"))))
            assert infer(info, list(map(min, pairs)), list(map(max, pairs))) == (quarter, scale)
    try:
        infer(info, [0]*3, [1]*3)
    except ValueError:
        pass
    else:
        raise AssertionError("Unexpected match for invalid bounds")
    assert {s["name"] for s in info["shots"]} == {"Daniel","Street","Shop"}
    for shot in info["shots"]:
        horizontal = 2 * math.degrees(math.atan(math.tan(math.radians(shot["vertical"]/2))*16/9))
        assert abs(horizontal - shot["horizontal"]) < .001
        for group in ("Original","Shared"):
            file = root / (group + shot["name"] + ".png")
            assert struct.unpack_from(">II", file.read_bytes(), 16) == (1920, 1080)
    assert all(light["type"] in ("Directional","Point") for light in info["lights"])
    print("DC014 verified", total, "triangles,", len(doc["images"]), "textures,",
          info["materials"], "materials,", len(info["lights"]), "lights and 3 camera pairs")


if __name__ == "__main__":
    verify(Path(sys.argv[1]))
