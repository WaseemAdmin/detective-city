"""Called once by the RainCourt integrator. Only the integrator saves the map."""
from pathlib import Path
import runpy


HERE = Path(__file__).resolve().parent
LEVEL = "/Game/RainCourt.RainCourt:PersistentLevel"
DEST = "/Game/RainCourtAssets/Rain"
TEMPLATE = "/Niagara/DefaultAssets/Templates/Systems/FountainLightweight"
SYSTEM = DEST + "/NS_CourtRain"
LEGACY = "/Game/RainyCloseAssets/Rain/M_UpperCloseRain.M_UpperCloseRain"
EMITTER = runpy.run_path(str(HERE / "emitter.py"))


def _preflight(ue, actors):
    level = ue.get_editor_subsystem(ue.LevelEditorSubsystem).get_current_level()
    if not level or level.get_path_name() != LEVEL:
        raise RuntimeError("Only the RainCourt persistent level may stage Niagara")
    lib = ue.EditorAssetLibrary
    if lib.does_directory_exist(DEST):
        raise FileExistsError("RainCourt needs a fresh Rain asset destination")
    source = lib.load_asset(TEMPLATE)
    if not isinstance(source, ue.NiagaraSystem):
        raise RuntimeError("Missing native UE 5.9 FountainLightweight system")
    expected = {f"UpperClose_Rain_{i:03d}" for i in range(577)}
    legacy = []
    for actor in actors.get_all_level_actors():
        if not actor.get_path_name().startswith(LEVEL + "."):
            continue
        label = actor.get_actor_label()
        if not label.startswith("UpperClose_Rain_"):
            continue
        component = actor.get_component_by_class(ue.StaticMeshComponent)
        if label not in expected or not component or component.get_material(0).get_path_name() != LEGACY:
            raise RuntimeError(f"Unrecognized inherited rain actor {label}")
        expected.remove(label)
        legacy.append((actor, component))
    if expected:
        raise RuntimeError(f"Missing {len(expected)} inherited rain paths")
    return legacy


def _save(ue, asset):
    lib = ue.EditorAssetLibrary
    if not asset.get_path_name().startswith(DEST + "/") or not lib.save_loaded_asset(asset, False):
        raise RuntimeError(f"Could not persist local rain asset {asset}")


def _build(ue):
    tools = ue.AssetToolsHelpers.get_asset_tools()
    system = ue.EditorAssetLibrary.duplicate_asset(TEMPLATE, SYSTEM)
    if not isinstance(system, ue.NiagaraSystem) or system.get_path_name() != SYSTEM + ".NS_CourtRain":
        raise RuntimeError("Failed to duplicate the lightweight system locally")
    mat = tools.create_asset("M_RainStreak", DEST, ue.Material, ue.MaterialFactoryNew())
    if not mat or mat.get_path_name() != DEST + "/M_RainStreak.M_RainStreak":
        raise RuntimeError("Expected new RainCourt sprite material")
    graph = runpy.run_path(str(HERE.parents[1] / "DC019/Road/road.py"))["_WetGraph"]
    runpy.run_path(str(HERE / "streaks.py"))["build"](ue, mat, graph(ue, mat))
    _save(ue, mat)
    bounds, report = EMITTER["configure"](system, mat)
    # UE also has a bFixedBounds flag. Address the box by native name.
    system.set_editor_property("FixedBounds", bounds)
    _save(ue, system)
    report.update(system=system.get_path_name(), template=TEMPLATE, material=mat.get_path_name())
    return system, bounds, report


def _place(ue, actors, system, bounds):
    actor = actors.spawn_actor_from_class(ue.NiagaraActor, ue.Vector(*EMITTER["ORIGIN"]), ue.Rotator())
    if not actor or not actor.get_path_name().startswith(LEVEL + "."):
        raise RuntimeError("RainCourt Niagara actor placement failed")
    actor.set_actor_label("RainCourt falling rain")
    actor.set_destroy_on_system_finish(False)
    component = actor.get_component_by_class(ue.NiagaraComponent)
    component.set_asset(system, True)
    component.set_auto_activate(True)
    component.set_system_fixed_bounds(bounds)
    component.set_visibility(True)
    if (component.get_asset() != system or not component.get_editor_property("auto_activate")
            or not component.is_visible() or actor.get_destroy_on_system_finish()):
        raise RuntimeError("Unusable Niagara component, keeping inherited rain")
    return component


def stage_rain(actors):
    """Return saved asset and binding evidence. Runtime particle counts require -game."""
    import unreal as ue

    legacy = _preflight(ue, actors)
    system, bounds, report = _build(ue)
    component = _place(ue, actors, system, bounds)
    # Leave existing paths intact through asset creation, save and binding.
    for actor, part in legacy:
        actor.set_actor_hidden_in_game(True)
        part.set_visibility(False)
    if any(part.is_visible() for _, part in legacy):
        raise RuntimeError("RainCourt still has visible legacy tracks")
    report.update(component=component.get_path_name(), legacy_hidden=len(legacy),
                  runtime_check="fx.Niagara.DumpComponents filter=NS_CourtRain")
    return report
