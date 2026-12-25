"""Use Blender background to measure the inherited FBX and prepare private A/B profiles."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np

sys.dont_write_bytecode = True
TOOLS = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(TOOLS/"DC023/Character"))
from measure_rest import load_reference


ROOT = Path("C:/Hackathon")
SOURCE = ROOT/"DC023/Wardrobe/Correction"
CHARACTER = ROOT/"DC023/Stage"
STAGE = ROOT/"DC030/Stage"
ART = STAGE/"Saved/Art030"
OUT = STAGE/"Saved/Motion"
A = "/Game/DC023WearFit/DanielWardrobe.DanielWardrobe"
B = "/Game/DC030/Wardrobe/DanielWardrobe.DanielWardrobe"


def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def representative(vertices):
    centre = np.mean(vertices, axis=0)
    return min(vertices, key=lambda p: np.linalg.norm(p - centre))


def tread_rows(mesh, transform, rest, posed):
    slot = next(i for i, material in enumerate(mesh.data.materials) if material.name == "Sole")
    vertices = {i for face in mesh.data.polygons if face.material_index == slot for i in face.vertices}
    groups = {g.index: g.name for g in mesh.vertex_groups}
    sides = {}
    for side in "lr":
        name = f"foot_{side}"
        world = [tuple(mesh.matrix_world @ mesh.data.vertices[i].co) for i in sorted(vertices)
                 if [(groups[g.group], round(g.weight, 5)) for g in mesh.data.vertices[i].groups if g.weight > 0] == [(name, 1.)]]
        component = np.c_[np.asarray(world), np.ones(len(world))] @ transform.T
        local = component @ np.linalg.inv(rest[name]).T
        height = (local @ posed[name].T)[:, 2]
        bottom = height < height.min() + .06
        forward = rest[f"ball_{side}"][:2, 3] - rest[name][:2, 3]
        along = component[bottom, :2] @ (forward / np.linalg.norm(forward))
        ordered = local[bottom][np.argsort(along), :3]
        if len(ordered) < 14:
            raise ValueError(f"Insufficient flat, rigid tread vertices on {name}")
        sides[side] = {
            "rear_heel": {"bone": name, "bone_local_cm": ordered[:7].tolist()},
            "forefoot": {"bone": name, "bone_local_cm": ordered[-7:].tolist()},
        }
        print("A", side, "flat vertices", len(ordered), "idle minimum cm", round(float(height.min()), 4))
    return sides


def prepare():
    fbx = SOURCE/"DanielWardrobe.fbx"
    fit = json.loads((SOURCE/"fit.json").read_bytes())
    if sha(fbx) != fit["sha256"]:
        raise ValueError("Wrong DC023 fitted FBX")
    idle_file = CHARACTER/"Views/CorrectionInput/idle.json"
    if sha(idle_file) != fit["pose_sha256"]:
        raise ValueError("Wrong neutral idle")
    idle = json.loads(idle_file.read_bytes())
    body = json.loads((CHARACTER/"Handoff/measurements.json").read_bytes())
    if idle["body"] != body["body"] or body["rest_sha256"] != fit["source"]:
        raise ValueError("Body measurements do not match the fitted FBX")
    audited = json.loads((ART/"Baseline.json").read_bytes())
    if audited["parts"]["SkeletalMesh"] != A or audited["skeleton"] != body["body"]["skeleton"]:
        raise ValueError("Wrong inherited wardrobe or skeleton")
    rest = {k: np.asarray(v) for k, v in idle["rest"].items()}
    posed = {k: np.asarray(v) for k, v in idle["idle"].items()}
    # The DC023 export preserves world axes in Blender metres. Unreal's Y axis has the opposite sign.
    transform = np.diag([100., -100., 100., 1.])
    rig, (mesh,) = load_reference(fbx)
    for bone in ("foot_l", "foot_r", "ball_l", "ball_r"):
        point = np.r_[tuple(rig.matrix_world @ rig.data.bones[bone].head_local), 1.]
        if np.linalg.norm((transform @ point)[:3] - rest[bone][:3, 3]) > .05:
            raise ValueError(f"Incorrect component axes at {bone}")
    a = {"units": "Unreal centimetres", "asset": A, "source_sha256": sha(fbx),
         "sides": tread_rows(mesh, transform, rest, posed)}
    b = json.loads((ART/"ShoeContact.json").read_bytes())
    fit_b = json.loads((ART/"Fit.json").read_bytes())
    if b["asset"] != B or b["units"] != a["units"] or sha(ART/"DanielWardrobe.fbx") != fit_b["fbx_sha"]:
        raise ValueError("Wrong DC030 sole handoff")
    b["source_sha256"] = fit_b["fbx_sha"]
    idle_z = []
    for side in "lr":
        for region, expected in (("rear_heel", f"foot_{side}"), ("forefoot", f"ball_{side}")):
            entry = b["sides"][side][region]
            if entry["bone"] != expected or not np.allclose(rest[expected], entry["component_from_bone"], atol=.001):
                raise ValueError(f"DC030 bone basis drift at {expected}")
            point = representative(np.asarray(entry["bone_local_cm"]))
            idle_z.append(float((np.asarray(b["body_to_actor"]) @ posed[expected] @ np.r_[point, 1.])[2]))
    b["lift_cm"] = -min(idle_z)
    if not np.isfinite(b["lift_cm"]) or not 0 <= b["lift_cm"] <= 10:
        raise ValueError("DC030 lift outside the verified interval")
    print("B", "idle contact heights cm", idle_z, "static lift", b["lift_cm"])
    return {"SolesA.json": a, "SolesB.json": b}


if __name__ == "__main__":
    profiles = prepare()
    if "--write" in sys.argv:
        if STAGE.resolve(strict=True) != STAGE or OUT.resolve() != OUT:
            raise ValueError("Unexpected Stage destination")
        if any((OUT/name).exists() for name in profiles):
            raise FileExistsError("Preserve the existing private calibration files")
        OUT.mkdir(exist_ok=True)
        for name, profile in profiles.items():
            path = OUT/name
            with path.open("x", encoding="utf-8") as file:
                json.dump(profile, file, indent=2, allow_nan=False)
            print(path, sha(path))
