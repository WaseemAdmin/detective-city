"""Narrow GLB bridge for the baked DC014 input and DC015 static comparison."""

import json
import struct

import numpy as np


def to_gltf(points):
    # Proper rotation around X. The handedness change happens in Unity only.
    return (points[:, [0, 2, 1]] * [1, 1, -1]).astype("<f4")


class Workshop:
    def __init__(self, path):
        data = path.read_bytes()
        magic, version, length, size, kind = struct.unpack_from("<4sIII4s", data)
        if (magic, version, length, kind) != (b"glTF", 2, len(data), b"JSON"):
            raise ValueError("Expected a complete Workshop GLB v2")
        self.doc = json.loads(data[20:20 + size])
        self.blob = memoryview(data)[28 + size:]
        if data[24 + size:28 + size] != b"BIN\0" or len(self.doc["meshes"]) != 1:
            raise ValueError("Expected one baked Workshop mesh with embedded data")
        self.parts = {p["material"]: p for p in self.doc["meshes"][0]["primitives"]}

    def view(self, index):
        view = self.doc["bufferViews"][index]
        start = view.get("byteOffset", 0)
        if view.get("buffer", 0) != 0 or "byteStride" in view:
            raise ValueError("Expected tightly packed Workshop attributes")
        return self.blob[start:start + view["byteLength"]]

    def array(self, index, width):
        a = self.doc["accessors"][index]
        dtype = {5126: "<f4", 5125: "<u4", 5123: "<u2"}[a["componentType"]]
        values = np.frombuffer(self.view(a["bufferView"]), dtype, a["count"] * width,
                               a.get("byteOffset", 0))
        return values.reshape(-1, width)

    def texture(self, slot):
        mat = self.doc["materials"][slot]
        if mat["name"] != f"DC_{slot:03}":
            raise ValueError(f"Unexpected Workshop material at slot {slot}")
        tex = mat["pbrMetallicRoughness"]["baseColorTexture"]["index"]
        image = self.doc["images"][self.doc["textures"][tex]["source"]]
        data = self.view(image["bufferView"])
        if data[:8] != b"\x89PNG\r\n\x1a\n":
            raise ValueError(f"Expected embedded Workshop PNG for {slot}")
        return data

    def actor_part(self, slot, expected):
        part = self.parts[slot]
        attrs = part["attributes"]
        xyz = self.array(attrs["POSITION"], 3)[:, [0, 2, 1]] * [1, -1, 1]
        normals = self.array(attrs["NORMAL"], 3)[:, [0, 2, 1]] * [1, -1, 1]
        uv = self.array(attrs["TEXCOORD_0"], 2)
        faces = self.array(part["indices"], 1).reshape(-1, 3)
        # DC014 batches several residents under one outfit atlas. Never cut a face.
        keep = (np.abs(xyz - [3.66, 2.05, 1.05]) < [.7, .6, 1.1]).all(axis=1)
        inside = keep[faces]
        if keep.sum() != expected or (inside.any(axis=1) != inside.all(axis=1)).any():
            raise ValueError(f"Workshop actor changed at {slot}. Recheck bounds and landmarks.")
        return xyz[keep], normals[keep], uv[keep], (keep.cumsum() - 1)[faces[inside.all(axis=1)]]


class StaticGLB:
    def __init__(self, workshop, sightlines):
        self.source = workshop
        self.sightlines = sightlines
        self.binary = bytearray()
        self.images = {}
        self.parts = []
        self.doc = dict(asset={"version": "2.0", "generator": "DC015 Clockmaker Street"},
                        scene=0, scenes=[dict(nodes=[0])], nodes=[dict(name="Clockmaker", mesh=0)],
                        meshes=[dict(name="Street", primitives=self.parts)], materials=[],
                        accessors=[], bufferViews=[], textures=[], images=[])

    def view(self, data):
        views = self.doc["bufferViews"]
        views.append(dict(buffer=0, byteOffset=len(self.binary), byteLength=len(data)))
        self.binary.extend(data)
        self.binary.extend(b"\0" * (-len(self.binary) % 4))
        return len(views) - 1

    def material(self, name, rgb, rough, metal=0, texture=None, alpha=1, glow=None):
        pbr = dict(baseColorFactor=[*rgb, alpha], roughnessFactor=rough, metallicFactor=metal)
        if texture is not None:
            if texture not in self.images:
                self.images[texture] = len(self.doc["images"])
                view = self.view(self.source.texture(texture))
                self.doc["images"].append(dict(bufferView=view, mimeType="image/png"))
                self.doc["textures"].append(dict(source=self.images[texture]))
            pbr["baseColorTexture"] = dict(index=self.images[texture])
        mat = dict(name=name, pbrMetallicRoughness=pbr)
        if alpha < 1:
            mat.update(alphaMode="BLEND", doubleSided=True)
        if glow is not None:
            mat.update(emissiveFactor=glow)
        self.doc["materials"].append(mat)

    def accessor(self, data, kind, bounds=False):
        view = self.view(data.tobytes())
        acc = dict(bufferView=view, componentType=5125 if kind == "SCALAR" else 5126,
                   type=kind, count=len(data))
        if bounds:
            acc.update(min=data.min(axis=0).tolist(), max=data.max(axis=0).tolist())
        self.doc["accessors"].append(acc)
        return len(self.doc["accessors"]) - 1

    def add(self, name, points, normals, uv, faces):
        pos = to_gltf(points)
        nor = to_gltf(normals)
        uv = np.asarray(uv, dtype="<f4")
        tri = np.asarray(faces, dtype="<u4").reshape(-1, 3).copy()
        if len(nor) != len(pos) or uv.shape != (len(pos), 2) or tri.max() >= len(pos):
            raise ValueError(f"Bad vertex or index count in {name}")
        if not all(np.isfinite(a).all() for a in (pos, nor, uv)):
            raise ValueError(f"Nonfinite attribute in {name}")
        if np.max(np.abs(pos[:, [0, 2]])) > 15.0001:
            raise ValueError(f"{name} exceeds the 30 m plot")
        if not np.allclose(np.linalg.norm(nor, axis=1), 1, atol=.001):
            raise ValueError(f"Invalid surface normals in {name}")
        self.sightlines(name, points[tri])
        # Check winding on the actual serialized float32 positions, including scanned faces.
        a, b, c = pos[tri].transpose(1, 0, 2)
        facing = (np.cross(b - a, c - a) * nor[tri].sum(axis=1)).sum(axis=1)
        if (facing == 0).any():
            raise ValueError(f"Degenerate or ambiguous winding in {name}")
        flip = facing < 0
        tri[flip] = tri[flip][:, [0, 2, 1]]
        mat = next(i for i, m in enumerate(self.doc["materials"]) if m["name"] == name)
        attrs = dict(POSITION=self.accessor(pos, "VEC3", True),
                     NORMAL=self.accessor(nor, "VEC3"), TEXCOORD_0=self.accessor(uv, "VEC2"))
        self.parts.append(dict(attributes=attrs, indices=self.accessor(tri.ravel(), "SCALAR"),
                               material=mat, mode=4))
        print(f"{name}: {len(tri)} triangles, {flip.sum()} winding corrections")

    def write(self, path):
        self.doc["buffers"] = [dict(byteLength=len(self.binary))]
        header = json.dumps(self.doc, separators=(",", ":"), allow_nan=False).encode()
        header += b" " * (-len(header) % 4)
        total = 28 + len(header) + len(self.binary)
        with path.open("xb") as file:
            file.write(struct.pack("<4sIII4s", b"glTF", 2, total, len(header), b"JSON"))
            file.write(header)
            file.write(struct.pack("<I4s", len(self.binary), b"BIN\0"))
            file.write(self.binary)
