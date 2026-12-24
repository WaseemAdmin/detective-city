"""Place the DC020 derivative once. The integrating script owns map saving."""
import hashlib
from pathlib import Path


LIBRARY = "/Game/WatchCloseAssets/Life"
LEVEL = "/Game/WatchClose.WatchClose:PersistentLevel"
FILE = Path(__file__).with_name("WatchMarket.glb").resolve()
DIGEST = "ca63defecf94b8ead89b9e187fdc7b9e29b94fc8fe895fd3c744dc7d02195cd5"


def _import_market(ue):
    assets = ue.EditorAssetLibrary
    if assets.does_directory_exist(LIBRARY):
        raise FileExistsError(LIBRARY)
    if hashlib.sha256(FILE.read_bytes()).hexdigest() != DIGEST:
        raise ValueError("Unexpected WatchMarket.glb revision")
    task = ue.AssetImportTask()
    for key, value in dict(filename=str(FILE), destination_path=LIBRARY,
                           automated=True, replace_existing=False, save=True).items():
        task.set_editor_property(key, value)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    paths = assets.list_assets(LIBRARY, recursive=True, include_folder=False)
    meshes = [a for a in map(assets.load_asset, paths) if isinstance(a, ue.StaticMesh)]
    if len(meshes) != 1 or not meshes[0].get_path_name().startswith(LIBRARY + "/"):
        raise RuntimeError("Expected one new WatchMarket static mesh")
    mesh = meshes[0]
    editor = ue.get_editor_subsystem(ue.StaticMeshEditorSubsystem)
    settings = editor.get_nanite_settings(mesh)
    if settings.enabled:
        settings.enabled = False
        editor.set_nanite_settings(mesh, settings, True)
        if editor.get_nanite_settings(mesh).enabled or not assets.save_loaded_asset(mesh, False):
            raise RuntimeError("Could not disable Nanite on WatchMarket")
    return mesh


def _place(ue, actors, mesh):
    # DC017 Interchange returns (right, -uphill, height) in cm.
    actor = actors.spawn_actor_from_object(mesh, ue.Vector(), ue.Rotator(yaw=90))
    if not actor:
        raise RuntimeError("Could not place WatchMarket")
    centre, extent = actor.get_actor_bounds(False)
    if extent.y > extent.x:
        actor.set_actor_rotation(ue.Rotator(), False)
        centre, extent = actor.get_actor_bounds(False)
    if not (abs(centre.x-152) < 3 and abs(centre.y+30) < 3 and abs(centre.z-158) < 3
            and abs(extent.x-620) < 3 and abs(extent.y-463) < 3):
        raise RuntimeError(f"Unexpected WatchMarket orientation or scale {centre} +/- {extent}")
    actor.set_actor_label("WatchClose_Market")
    ue.log(f"WatchClose Life bounds {centre} +/- {extent}")
    return actor


def stage_life(actors):
    """Replace the visible delivery only on the saved WatchClose copy."""
    import unreal as ue

    project = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()
    if project != Path("C:/Hackathon/DC015/Unreal") or not (project / "CityStudy.uproject").is_file():
        raise RuntimeError("Expected the isolated CityStudy project")
    level = ue.get_editor_subsystem(ue.LevelEditorSubsystem).get_current_level()
    if not level or level.get_path_name() != LEVEL:
        raise RuntimeError("WatchClose must be the current saved level")
    old = [a for a in actors.get_all_level_actors()
           if a.get_actor_label() == "RainyClose_Delivery" and a.get_path_name().startswith(LEVEL + ".")]
    if len(old) != 1:
        raise RuntimeError("Expected one inherited delivery on the new level")
    component = old[0].get_component_by_class(ue.StaticMeshComponent)
    if not component:
        raise RuntimeError("Missing inherited delivery mesh component")
    actor = _place(ue, actors, _import_market(ue))
    # Persist visibility on this map's instance only. Its shared mesh stays intact.
    old[0].set_actor_hidden_in_game(True)
    component.set_visibility(False, True)
    return actor
