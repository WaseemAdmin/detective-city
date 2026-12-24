"""CityStudy UE 5.9 editor entry. All changes are confined to the new map and library."""
from pathlib import Path
import sys

import unreal as ue

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "Details")]

from block import GEOMETRY, ROOT
from finishes import DEST, LIB, import_one, original, palette, save
import oldtown_details
from terrace import refine


MAP = "/Game/OldTown"
TEMPLATE = "/Game/MorningLightPaved"
ACTORS = ue.get_editor_subsystem(ue.EditorActorSubsystem)
LEVELS = ue.get_editor_subsystem(ue.LevelEditorSubsystem)


def isolate():
    actual = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    if actual != ROOT / "Unreal" or not (actual / "CityStudy.uproject").is_file():
        raise RuntimeError("Only the isolated CityStudy project may be staged")
    if LIB.does_asset_exist(MAP) or LIB.does_directory_exist(DEST):
        raise FileExistsError("OldTown destination is occupied")
    if not LEVELS.new_level_from_template(MAP, TEMPLATE):
        raise RuntimeError("Could not instantiate MorningLightPaved")
    if LEVELS.get_current_level().get_path_name() != MAP + ".OldTown:PersistentLevel":
        raise RuntimeError("Unexpected active level")


def open_block():
    mesh = import_one(GEOMETRY, DEST + "/Block", ue.StaticMesh)
    editor = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    settings = editor.get_nanite_settings(mesh)
    if settings.enabled:
        settings.enabled = False
        editor.set_nanite_settings(mesh, settings, True)
        save(mesh)
    return mesh


def apply_overrides(mesh, library):
    instances = []
    for actor in ACTORS.get_all_level_actors():
        part = actor.get_component_by_class(ue.StaticMeshComponent)
        if not part:
            continue
        source = part.get_editor_property("static_mesh")
        if source and source.get_path_name() == "/Game/PavedBlock/Paved/StaticMeshes/Paved.Paved":
            instances.append(part)
    if len(instances) != 2:
        raise RuntimeError("Expected the two MorningLightPaved street actors")
    for part in instances:
        part.set_static_mesh(mesh)
        assigned = set()
        for i in range(part.get_num_materials()):
            slot = mesh.get_material(i).get_name()
            name = slot.split("Slot_")[-1]
            mat = library.get(name) or original(name)
            part.set_material(i, mat)
            assigned.add(name)
        if len(assigned) != 21 or not set(library).issubset(assigned):
            raise RuntimeError(f"Incomplete overrides: {assigned}")
    ue.log("OldTown assigned all 21 slots on both street actors")


def soften_practicals():
    # Keep light on the seal, attenuating only the reflection of its source.
    for actor in ACTORS.get_all_level_actors():
        if isinstance(actor, ue.PointLight):
            light = actor.get_component_by_class(ue.PointLightComponent)
            loc = actor.get_actor_location()
            if abs(loc.x - 28) < 1 and abs(loc.y - 492) < 1:
                light.set_editor_property("specular_scale", .08)
            elif abs(loc.x - 300) < 1:
                light.set_editor_property("specular_scale", .38)


def downhill(materials):
    """Stagger a far terrace beyond the second block, in the portrait background."""
    cube = LIB.load_asset("/Engine/BasicShapes/Cube")

    def slab(mat, x, y, z, length, width, height, pitch=0):
        actor = ACTORS.spawn_actor_from_object(cube, ue.Vector(x, y, z), ue.Rotator(pitch=pitch))
        actor.set_actor_scale3d(ue.Vector(length/100, width/100, height/100))
        actor.get_component_by_class(ue.StaticMeshComponent).set_material(0, materials[mat])
        actor.set_actor_label("LowerClose_" + mat)

    slab("cobble", -4880, 0, -190, 800, 3600, 20)
    for x, y, floors in ((-4750, -1170, 4), (-5010, -390, 3), (-4590, 390, 5), (-4970, 1170, 3)):
        top = -180 + floors * 293
        slab("stone", x-281, y, (top-235)/2, 562, 780, top+235)
        for i in range(floors):
            z = -36 + i * 293
            for u in (-240, 0, 240):
                slab("glass", x+4, y+u, z, 12, 118, 171)
                slab("timber", x+11, y+u, z, 9, 118, 11)
                slab("stone", x+14, y+u, z-91, 39, 154, 15)
        slab("roof", x-135, y, top+88, 354, 785, 20, -32)
        slab("stone", x-229, y-259, top+145, 90, 142, 310)
        for u in (-303, -251, -199):
            slab("timber", x-229, y+u, top+333, 30, 30, 72)


def stage():
    isolate()
    mesh = open_block()
    overrides, materials = palette()
    apply_overrides(mesh, overrides)
    soften_practicals()
    materials["cobble"] = overrides["Wet_Stone"]
    downhill(materials)
    oldtown_details.dress(ACTORS, materials)
    refine()
    if not LEVELS.save_current_level():
        raise RuntimeError("OldTown did not save")
    ue.log("DC016 saved OldTown")


stage()
