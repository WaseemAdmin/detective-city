"""Art calls stage_hero once on the new WatchClose level, then owns save and capture."""
from hashlib import sha256
import math
from pathlib import Path

import unreal as ue


LEVEL = "/Game/WatchClose.WatchClose:PersistentLevel"
ROOT = "/Game/WatchCloseAssets/Hero"
MODEL = Path(__file__).with_name("WatchDetective.glb")
DIGEST = "0e4b274b1d5be089192ddf7fcb2145d1bffa2d6b29d59f4d09bff74398c9ca14"
LIB = ue.EditorAssetLibrary
TOOLS = ue.AssetToolsHelpers.get_asset_tools()
VIEW = (-465., 85., 113.)
PITCH = -1.5
FOV = math.degrees(2 * math.atan(math.tan(math.radians(27)) * 16/9))


def _preflight(actors):
    level = ue.get_editor_subsystem(ue.LevelEditorSubsystem).get_current_level()
    if not level or level.get_path_name() != LEVEL:
        raise RuntimeError("Only WatchClose can receive the hero")
    world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
    settings = world.get_world_settings()
    if not settings.get_path_name().startswith(LEVEL + "."):
        raise RuntimeError("World settings must belong to WatchClose")
    if LIB.does_directory_exist(ROOT) or sha256(MODEL.read_bytes()).hexdigest() != DIGEST:
        raise RuntimeError("Expected a fresh Hero folder and verified WatchDetective.glb")
    local = [a for a in actors.get_all_level_actors() if a.get_path_name().startswith(LEVEL + ".")]
    for actor in local:
        if isinstance(actor, ue.CameraActor) and actor.get_auto_activate_player_index() >= 0:
            raise RuntimeError("Another camera is already active")
    return settings, local


def _street(local):
    # Resolve by imported slot AND effective instance material. The downhill
    # OpenStreet repeat already has its stand-in masked in the historic level.
    found = {}
    for actor in local:
        part = actor.get_component_by_class(ue.StaticMeshComponent)
        if not part:
            continue
        mesh = part.get_editor_property("static_mesh")
        if not mesh or mesh.get_name() not in ("StairStreet", "OpenStreet"):
            continue
        for i in range(part.get_num_materials()):
            key = mesh.get_material(i).get_name().removeprefix("Slot_")
            if key not in ("Daniel_Coat", "Daniel_Skin"):
                continue
            mat = part.get_material(i)
            if mesh.get_name() == "OpenStreet":
                if mat.get_name() != "RemoveStandIn":
                    raise RuntimeError("Unexpected visible downhill duplicate")
                continue
            if key in found or mat.get_name() != key:
                raise RuntimeError("Unexpected foreground Daniel override")
            found[key] = (part, i, mat)
    if len(found) != 2:
        raise RuntimeError("Expected both original Daniel slots on StairStreet")
    return found


def _save(asset):
    if not asset.get_path_name().startswith(ROOT + "/") or not LIB.save_loaded_asset(asset, False):
        raise RuntimeError("Could not save an isolated Hero asset")


def _import():
    folder = ROOT + "/Mesh"
    task = ue.AssetImportTask()
    for key, value in dict(filename=str(MODEL), destination_path=folder, automated=True,
                           replace_existing=False, save=True).items():
        task.set_editor_property(key, value)
    TOOLS.import_asset_tasks([task])
    assets = [LIB.load_asset(p) for p in LIB.list_assets(folder, recursive=True, include_folder=False)]
    mesh, = [a for a in assets if isinstance(a, ue.StaticMesh)]
    if not mesh.get_path_name().startswith(folder + "/"):
        raise RuntimeError("WatchDetective escaped the Hero folder")
    editor = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    settings = editor.get_nanite_settings(mesh)
    if settings.enabled:
        settings.enabled = False
        editor.set_nanite_settings(mesh, settings, True)
        _save(mesh)
    return mesh


def _contact():
    """Fade on stone faces directly below each boot, with no plane over joints."""
    mat = TOOLS.create_asset("BootShade", ROOT, ue.Material, ue.MaterialFactoryNew())
    mat.set_editor_property("blend_mode", ue.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_UNLIT)
    graph = ue.MaterialEditingLibrary
    uv = graph.create_material_expression(mat, ue.MaterialExpressionTextureCoordinate, -650, 0)
    shade = graph.create_material_expression(mat, ue.MaterialExpressionCustom, -400, 0)
    shade.set_editor_property("output_type", ue.CustomMaterialOutputType.CMOT_FLOAT1)
    shade.set_editor_property("code", """
        float2 p = (DcBootUV - 0.5) * 100.0;
        float2 l = float2(p.x-3.0, p.y+12.0+0.20*p.x) / float2(23.0, 12.0);
        float2 r = float2(p.x-6.0, p.y-9.0+0.19*p.x) / float2(23.0, 12.0);
        float fade = saturate(1.0-min(dot(l,l), dot(r,r)));
        return 0.64*fade*fade;
    """)
    graph.add_custom_input(shade, "DcBootUV")
    if not (graph.connect_material_expressions(uv, "", shade, "DcBootUV") and
            graph.connect_material_property(shade, "", ue.MaterialProperty.MP_OPACITY)):
        raise RuntimeError("Boot contact shader wiring failed")
    graph.recompile_material(mat)
    _save(mat)
    return mat


def _detective(actors, original):
    mesh = _import()
    palette = {key.replace("Daniel_", "Hero_"): mat for key, (_, _, mat) in original.items()}
    palette["Hero_Contact"] = _contact()
    actor = actors.spawn_actor_from_object(mesh, ue.Vector(), ue.Rotator())
    actor.set_actor_label("WatchClose Daniel")
    centre, extent = actor.get_actor_bounds(False)
    if abs(centre.x + 48) < 3 and abs(centre.y - 168) < 3:
        actor.set_actor_rotation(ue.Rotator(yaw=90), False)
        centre, extent = actor.get_actor_bounds(False)
    if (abs(centre.x + 168) > 3 or abs(centre.y + 48) > 3 or
            abs(centre.z + extent.z - 174) > 2 or abs(centre.z - extent.z + 12) > 2):
        raise RuntimeError(f"Unexpected Daniel bounds {centre} +/- {extent}")
    part = actor.get_component_by_class(ue.StaticMeshComponent)
    part.set_cast_shadow(True)
    part.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
    for i in range(part.get_num_materials()):
        part.set_material(i, palette.pop(mesh.get_material(i).get_name()))
    if palette:
        raise RuntimeError(f"Missing hero slots {list(palette)}")
    ue.log(f"WatchClose Daniel bounds including contact {centre} +/- {extent}")
    return actor


def _camera(actors, settings, local):
    # GameModeBase may spawn a default sphere. Keep it behind the locked lens.
    if not any(isinstance(a, ue.PlayerStart) for a in local):
        start = actors.spawn_actor_from_class(ue.PlayerStart, ue.Vector(-930, 85, 100), ue.Rotator())
        start.set_actor_label("WatchClose rear start")
    camera = actors.spawn_actor_from_class(ue.CameraActor, ue.Vector(*VIEW), ue.Rotator(pitch=PITCH))
    camera.set_actor_label("WatchClose Hero")
    lens = camera.get_component_by_class(ue.CameraComponent)
    lens.set_field_of_view(FOV)
    lens.set_editor_property("aspect_ratio", 16/9)
    lens.set_editor_property("constrain_aspect_ratio", True)
    post = lens.get_editor_property("post_process_settings")
    for name, value in dict(auto_exposure_method=ue.AutoExposureMethod.AEM_MANUAL,
                            auto_exposure_apply_physical_camera_exposure=False,
                            auto_exposure_bias=-10.).items():
        post.set_editor_property("override_" + name, True)
        post.set_editor_property(name, value)
    lens.set_editor_property("post_process_settings", post)
    lens.set_editor_property("post_process_blend_weight", 1.)
    player = getattr(ue.AutoReceiveInput, "PLAYER0", None)
    if player is None:
        player = ue.AutoReceiveInput.PLAYER_0
    camera.set_editor_property("auto_activate_for_player", player)
    settings.modify()
    settings.set_editor_property("default_game_mode", ue.GameModeBase.static_class())
    if (settings.get_editor_property("default_game_mode") != ue.GameModeBase.static_class() or
            camera.get_auto_activate_player_index() != 0):
        raise RuntimeError("WatchClose camera activation failed")
    return camera


def stage_hero(actors):
    settings, local = _preflight(actors)
    slots = _street(local)
    hidden = LIB.load_asset("/Game/OldTownAssets/Finishes/RemoveStandIn")
    if not isinstance(hidden, ue.MaterialInterface):
        raise RuntimeError("Expected the existing masked stand-in material")
    detective = _detective(actors, slots)
    camera = _camera(actors, settings, local)
    for part, index, _ in slots.values():
        part.set_material(index, hidden)
        if part.get_material(index) != hidden:
            raise RuntimeError("Original Daniel is still visible")
    ue.log(f"DC020 hero ready, Player0 at {VIEW}, pitch {PITCH}, horizontal FOV {FOV:.5f}")
    return camera, detective
