"""Rehouse the lamp and shorten the awning in a private GLB."""
import hashlib
import json
import struct
from pathlib import Path


SOURCE = Path("C:/Hackathon/DC015/OldTownFrames/OpenStreet.glb")
EXPECTED = "372c81795f982a1c5d5d0cff398ca1e50f3c83f1a014e77a169cbfc80474cd36"
LAMP_X = 1815
# Vertex runs of complete solids from street.lamps and sutherland.bookseller.
# The backing wall, signs, drains in the street and both shop doors stay put.
POST = {"Iron": (14664, 15420), "Brass": (336, 504), "Warm_Lamp": (168, 252)}
AWNING = {"Ivory": (3564, 4140), "Red": (3924, 4428)}


def reshape(name, points):
    a, b = POST.get(name, (0, 0))
    for i in range(a, b):
        y, z, back = points[i]
        if abs(back + 6.9) > .276 or abs(y + 3.43) > .276:
            raise ValueError(f"Unexpected lamp boundary {name} {i}")
        distance = (LAMP_X - 690) / 100
        points[i] = y, z + .04 * distance, back - distance
    # Keep the five shelves: the first five treads clear their fronts by 8.95 cm.
    # Overhead, however, the sloping canvas interferes with stair headroom.
    for i in range(*AWNING.get(name, (0, 0))):
        y, z, back = points[i]
        if not (-5.02 < y < -3.85 and -6.5 <= back <= 1 and 2.49 < z < 3.06):
            raise ValueError(f"Unexpected awning boundary {name} {i}")
        points[i] = y, z, 1 + .88 * (back - 1)


def derive():
    data = SOURCE.read_bytes()
    if hashlib.sha256(data).hexdigest() != EXPECTED:
        raise ValueError("Unexpected street revision")
    length = struct.unpack_from("<I", data, 12)[0]
    doc = json.loads(data[20:20+length])
    binary = bytearray(data[28+length:])
    editable = {*POST, *AWNING}
    for part in doc["meshes"][0]["primitives"]:
        name = doc["materials"][part["material"]]["name"].removeprefix("Slot_")
        if name not in editable:
            continue
        editable.remove(name)
        acc = doc["accessors"][part["attributes"]["POSITION"]]
        view = doc["bufferViews"][acc["bufferView"]]
        pos = view["byteOffset"]
        end = pos + view["byteLength"]
        points = list(struct.iter_unpack("<fff", binary[pos:end]))
        reshape(name, points)
        axes = tuple(zip(*points))
        acc.update(min=list(map(min, axes)), max=list(map(max, axes)))
        for i, point in enumerate(points):
            struct.pack_into("<fff", binary, pos + i*12, *point)
    if editable:
        raise ValueError(f"Missing slots: {editable}")
    header = json.dumps(doc, separators=(",", ":"), allow_nan=False).encode()
    header += b" " * (-len(header) % 4)
    return (struct.pack("<4sIII4s", b"glTF", 2, 28+len(header)+len(binary), len(header), b"JSON")
            + header + struct.pack("<I4s", len(binary), b"BIN\0") + binary)
