"""Place the DC017 parked delivery and neighbours. Art owns map creation and saving.

Delivery.glb is a static derivative of the project's DC014 Workshop.glb.
docs/StreetAssets.md records the Mint Clydesdale and Grab3D Casual Man as CC0.
docs/ARCHITECTURE.md describes the project's tailored outfits, residents, cart,
hair, tack and cargo. build_delivery.py keeps all eleven freight slots and only
the bookseller, clerk and courier from the resident atlases. It adds shutters,
crates and parcels. No Daniel, motion clips, new downloads or live animation.
"""
import hashlib
from pathlib import Path


_LIBRARY = "/Game/RainyCloseAssets/Life"
_LEVEL = "/Game/RainyClose.RainyClose:PersistentLevel"
_FILE = Path(__file__).resolve().with_name("Delivery.glb")
_DIGEST = "deeb8f44195f6b1d0bd9e4e66e9ed785791d856aca603b5a8e4be65bf0f5f313"


def _import_delivery(ue):
    assets = ue.EditorAssetLibrary
    if assets.does_directory_exist(_LIBRARY):
        raise FileExistsError(_LIBRARY)
    if hashlib.sha256(_FILE.read_bytes()).hexdigest() != _DIGEST:
        raise ValueError("Unverified DC017 Delivery.glb")

    task = ue.AssetImportTask()
    for key, value in dict(filename=str(_FILE), destination_path=_LIBRARY,
                           automated=True, replace_existing=False, save=True).items():
        task.set_editor_property(key, value)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    paths = assets.list_assets(_LIBRARY, recursive=True, include_folder=False)
    meshes = [item for item in map(assets.load_asset, paths) if isinstance(item, ue.StaticMesh)]
    if len(meshes) != 1 or not meshes[0].get_path_name().startswith(_LIBRARY + "/"):
        raise RuntimeError("Expected one new baked delivery mesh under Life")
    mesh = meshes[0]
    editor = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    settings = editor.get_nanite_settings(mesh)
    if settings.enabled:
        settings.enabled = False
        editor.set_nanite_settings(mesh, settings, True)
        if not assets.save_loaded_asset(mesh, False):
            raise RuntimeError("Could not save delivery mesh settings")
    return mesh


def dress(actors):
    """Call once in the new RainyClose level. Return the single placed actor."""
    import unreal as ue

    level = ue.get_editor_subsystem(ue.LevelEditorSubsystem).get_current_level()
    project = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    if project != Path("C:/Hackathon/DC015/Unreal") or not (project / "CityStudy.uproject").is_file():
        raise RuntimeError("Expected the isolated CityStudy project")
    if not level or level.get_path_name() != _LEVEL:
        raise RuntimeError("Only RainyClose may be dressed")

    mesh = _import_delivery(ue)
    # All geometry is already in street space, including the 4% grade.
    actor = actors.spawn_actor_from_object(mesh, ue.Vector(0, 0, 0), ue.Rotator())
    if not actor:
        raise RuntimeError("Could not place DC017 delivery")
    actor.set_actor_label("RainyClose_Delivery")
    ue.log("DC017 Life placed 1 carriage team, 3 residents, 6 crates and 2 shutters in 1 actor")
    return actor
