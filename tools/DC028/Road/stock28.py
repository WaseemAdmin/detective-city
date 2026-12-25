"""Source identity for the two CC0 Poly Haven surveys verified by Design."""
import hashlib
import json
from pathlib import Path

HOME = Path("C:/Hackathon/DC028")
ROOT = HOME / "Road"
STOCK = {
    "Setts28": ("cobblestone_pavement", 250, (
        "4e90ddeb2d2a80499917f0833fd6e293127aa051b2223a1f77aafd99032bd175",
        "b02567da3247f70750d7516bde0d605c4c08b6fcd62cdbe89dee48361a43b293",
        "1d0013429d4b2bcce454d63131b10ddf3f4c5d802ecb140f516819cc6f8f14b1",
        "0e0fd053f81ca9e9c11d95c47b3e0c6766614ca648e2a0775596b92d501161e2")),
    "Flags28": ("rectangular_paving", 200, (
        "5bd2e089aadbb9b57448f55af0085a416aa93b7a111d11aa251aa3450d14e2b1",
        "96fd15fa1437b3de54133d3f32eb25a37cfd7669520674e0b097b94f1f5127e2",
        "73fd4f47384f4ecdb67e015db2c4aaebe3527462f48714cb49ebfd71aa77a11e",
        "06883c46d6a7a2c3a279b8c6cc6068cfcc4f8d6f8d10fbcc8966e261cb39c6ca")),
}


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verified_meshes():
    """Check both serialized triangle lists before the first Unreal asset write."""
    records = json.loads((ROOT / "Survey.json").read_bytes())
    if records.keys() != STOCK.keys():
        raise ValueError("Incomplete or unexpected survey records")
    for name, record in records.items():
        path = ROOT / (name + ".glb")
        if digest(path) != record["sha"]:
            raise RuntimeError(name)
        with path.open("rb") as f:
            f.seek(12)
            size = int.from_bytes(f.read(4), "little")
            if f.read(4) != b"JSON":
                raise ValueError(path)
            doc = json.loads(f.read(size))
        primitive, = doc["meshes"][0]["primitives"]
        low, high = record["height"]
        if (doc["accessors"][primitive["indices"]]["count"] != 3 * record["triangles"]
                or not 0 <= low < high <= 1):
            raise ValueError(name)
    return records


def sources():
    records = {}
    for name, (identifier, size, hashes) in STOCK.items():
        spec = {"cm": size}
        for channel, expected in zip(("diff", "nor_dx", "rough", "disp"), hashes):
            folder = HOME / "Scout" / identifier
            if name == "Setts28" and channel != "disp":
                folder = Path("D:/Hackathon/Assets/DC021")
            ext = "png" if channel == "disp" else "jpg"
            path = folder / f"{identifier}_{channel}_4k.{ext}"
            if digest(path) != expected:
                raise ValueError(path)
            spec[channel] = path
        records[name] = spec
    return records


def verify_handoff():
    """Audit the saved integration record independently of the movement verdict."""
    stage = HOME / "Stage"
    scene = json.loads((stage / "Saved/Evidence/Map.json").read_bytes())
    if scene["level"] != "/Game/BenchmarkSutherlandPassage" or scene["road"].keys() != STOCK.keys():
        raise ValueError("Wrong level or road components")
    models = verified_meshes()
    for name, spec in sources().items():
        rec = scene["road"][name]
        base = f"/Game/DC028Road/{name}"
        assets = {"mesh": f"{base}/Geometry/{name}/StaticMeshes/{name}.{name}",
                  "material": f"{base}/M_{name}.M_{name}"}
        for field, asset in assets.items():
            path = stage / "Content" / (asset.split(".")[0].removeprefix("/Game/") + ".uasset")
            if rec[field] != asset or not path.is_file():
                raise ValueError(asset)
        bounds = [250, 750, 300] if name == "Setts28" else [11, 413, 438]
        if (rec["triangles"] != models[name]["triangles"] or rec["tile_cm"] != spec["cm"]
                or rec["scans"] != {k: digest(v) for k, v in spec.items() if k != "cm"}
                or not all(abs(x-y) <= 1 for x, y in zip(bounds, rec["bounds"], strict=True))):
            raise ValueError(name)
        print(name, "verified", rec["triangles"], rec["bounds"])


if __name__ == "__main__":
    verify_handoff()
