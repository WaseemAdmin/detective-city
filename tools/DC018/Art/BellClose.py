"""CityStudy UE 5.9 entry point. Mutate only the new BellClose persistent level."""
import hashlib
import json
from pathlib import Path
import runpy
import sys

import unreal as ue

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"DC017/Art"), str(HERE.parents[1]/"DC016/Art")]
from arch_stone import ROOT, LIB, attach, install_arch, mesh_for
from gaslight import lantern
from stair_clearance import LAMP_X


PROJECT = Path("C:/Hackathon/DC015/Unreal")
LEVEL = "/Game/BellClose"
ACTORS = ue.get_editor_subsystem(ue.EditorActorSubsystem)
EDITOR = ue.get_editor_subsystem(ue.LevelEditorSubsystem)


def isolate():
    actual = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    if actual != PROJECT or not (actual/"CityStudy.uproject").is_file():
        raise RuntimeError("Only the CityStudy copy may be staged")
    if hashlib.sha256((actual/"Content/RainyClose.umap").read_bytes()).hexdigest() != (
            "44bc4162d352be5a297a54f353f90af5db1b23b81ed70186670d875e4a9572e0"):
        raise RuntimeError("Unexpected RainyClose revision")
    if LIB.does_asset_exist(LEVEL) or LIB.does_directory_exist(ROOT):
        raise FileExistsError("BellClose already exists")
    if not EDITOR.new_level_from_template(LEVEL, "/Game/RainyClose"):
        raise RuntimeError("Could not instantiate RainyClose")
    if EDITOR.get_current_level().get_path_name() != LEVEL + ".BellClose:PersistentLevel":
        raise RuntimeError("Unexpected active map")


def street():
    mesh = mesh_for(PROJECT.parent / "BellCloseFrames/StairStreet.glb")
    changed = dict(street=0, road=0, lamp=0, minor=0)
    for actor in ACTORS.get_all_level_actors():
        p = actor.get_actor_location()
        if isinstance(actor, ue.PointLight):
            light = actor.get_component_by_class(ue.PointLightComponent)
            if abs(p.x-690) < .1 and abs(p.y+343) < .1:
                actor.set_actor_location(ue.Vector(LAMP_X, -343, 305+.04*LAMP_X), False, True)
                if abs(actor.get_actor_location().x - LAMP_X) > .1:
                    raise RuntimeError("Lamp could not move")
                changed["lamp"] += 1
            elif abs(p.x-875) < .1 and abs(p.y+450) < .1:
                # The inherited fill would now be inside the stair mass.
                actor.set_actor_location(ue.Vector(882, -438, 341), False, True)
                light.set_intensity(385.)
                light.set_editor_property("attenuation_radius", 275.)
            continue
        part = actor.get_component_by_class(ue.StaticMeshComponent)
        if not part:
            continue
        label = actor.get_actor_label()
        old = part.get_editor_property("static_mesh")
        if old and old.get_name() == "OpenStreet" and abs(p.x) < .1:
            palette = {old.get_material(i).get_name(): part.get_material(i)
                       for i in range(part.get_num_materials())}
            if len(palette) != 21 or abs(actor.get_actor_rotation().yaw-90) > .1:
                raise RuntimeError("Unexpected foreground street")
            part.set_static_mesh(mesh)
            attach(part, mesh, palette)
            changed["street"] += 1
        elif label == "Worn granite courses":
            # Keep incident shadows, avoid projecting 373,400 low-relief
            # triangles across the non-Nanite virtual shadow marking queue.
            part.set_cast_shadow(False)
            changed["road"] += 1
        elif label.startswith("Close_") or (
                label.startswith("UpperClose_") and label.endswith(("_glass", "_timber", "_iron"))):
            part.set_cast_shadow(False)
            changed["minor"] += 1
    if any(changed[key] != 1 for key in ("street", "road", "lamp")):
        raise RuntimeError(f"Street mismatch {changed}")
    ue.log(f"BellClose street changes {changed}, post and light at {LAMP_X},-343")


def gas():
    lights = json.loads((HERE.parent/"Bridge/lights.json").read_text(encoding="utf-8"))
    for xyz in lights:
        stairs = xyz[1] < 0
        lamp = lantern(ACTORS, xyz, 2260 if stairs else 1740, 463 if stairs else 401, 2440, .48)
        lamp.set_use_inverse_squared_falloff(True)
        lamp.set_source_radius(13.)
        lamp.set_soft_source_radius(16.)
        lamp.set_volumetric_scattering_intensity(2.15 if stairs else 1.65)
        ue.log(f"BellClose shadowless gas {xyz} scatter {lamp.get_editor_property('volumetric_scattering_intensity')}")
    # Preserve the cool opening between the two warm piers. Keep the existing
    # shop, eye and seal lights and the 11-second camera path untouched.
    lantern(ACTORS, (1450, 22, 291), 960, 421, 8800, .07)


def shelter(counts):
    seen = 0
    for actor in ACTORS.get_all_level_actors():
        if not actor.get_actor_label().startswith("UpperClose_Rain_"):
            continue
        seen += 1
        component = actor.get_component_by_class(ue.StaticMeshComponent)
        if not component.is_visible():
            continue
        p, e = actor.get_actor_bounds(False)
        if p.x+e.x >= 1167 and p.x-e.x <= 1500 and abs(p.y) < 467+e.y and p.z-e.z < 645:
            raise RuntimeError(f"Rain enters vault {actor.get_actor_label()}")
    if seen != 577 or counts["unchanged"] >= seen:
        raise RuntimeError("Unexpected rain coverage")
    ue.log(f"BellClose clear below arch, checked {seen} tracks")


def stage():
    isolate()
    street()
    install_arch(ACTORS, HERE.parent/"Bridge/Bridge.glb")
    gas()
    counts = runpy.run_path(str(HERE.parent/"Details/details.py"))["dress"](ACTORS)
    shelter(counts)
    if not EDITOR.save_current_level():
        raise RuntimeError("BellClose save failed")
    ue.log("DC018 saved BellClose")


stage()
