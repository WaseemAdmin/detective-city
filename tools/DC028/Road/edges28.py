"""Restore only the unplayable visual spans of WornCourses in candidate B."""
from pathlib import Path
import unreal as ue
from stock28 import ROOT, HOME, digest
from street28 import IMPORT, LIB

LEVEL = "/Game/BenchmarkBSutherlandPassage"
DEST = "/Game/DC028Edges"
PARTS = {
    "West28": (-1000, "5f99aa6977961df881c6ad418b9c06fc1744a16e5c1115fb41b86217e906d02c"),
    "Rise28": (1900, "5a9140d0588df057a80b5db37cd95db3469bd9afd64fedcb0e4d596f5e9fb6e1"),
    "Far28": (3700, "897ad328431cdce03d146a5e7147f1062ed675aee49f62220af837ba3e498028")
}


def restore():
    current = ue.get_editor_subsystem(ue.LevelEditorSubsystem).get_current_level().get_path_name()
    if Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve() != HOME / "Stage":
        raise RuntimeError("Unexpected project")
    if not current.startswith(LEVEL + ".") or LIB.does_directory_exist(DEST):
        raise RuntimeError("Expected new B and fresh edge packages")
    mat = LIB.load_asset("/Game/DC028Road/Setts28/M_Setts28")
    if not isinstance(mat, ue.Material):
        raise ValueError("Missing surface")
    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    result = {}
    for name, (origin, expected) in PARTS.items():
        path = ROOT / (name + ".glb")
        if digest(path) != expected:
            raise ValueError(name)
        mesh = IMPORT(path, DEST + "/" + name, ue.StaticMesh)
        actor = actors.spawn_actor_from_object(mesh, ue.Vector(origin, 0, 0), ue.Rotator(yaw=90))
        actor.set_actor_label("Benchmark visual continuation " + name)
        component = actor.get_component_by_class(ue.StaticMeshComponent)
        component.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
        component.set_material(0, mat)
        p, e = actor.get_actor_bounds(False)
        if abs(p.y) > 1 or abs(e.y-300) > 1 or component.get_material(0) != mat:
            raise ValueError(name)
        result[name] = dict(mesh=mesh.get_path_name(), material=mat.get_path_name(),
                            span=[p.x-e.x, p.x+e.x], sha=expected)
    west, rise, far = [result[k]["span"] for k in PARTS]
    if max(abs(west[0]+1500), abs(west[1]+500), abs(rise[0]-1000),
           abs(rise[1]-far[0]), abs(far[1]-4600)) > .1:
        raise ValueError(result)
    return result
