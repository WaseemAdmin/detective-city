"""Import the existing credited CC0 rain loop into the isolated living street."""
import hashlib
from pathlib import Path

import unreal as ue

ROOT = Path(__file__).resolve().parents[2]
SOURCE = ROOT / "game/Assets/StationStreet/Resources/BellRainField.wav"
DESTINATION = "/Game/DC031/Audio"
RAIN_HASH = "6d8c4d32766d7ec43e03d442a502ff15c96ba2e2a17bb1accc2f4d412e17cbaa"


def install_rain(center=(155.0, 115.0, 155.0)):
    world = ue.get_editor_subsystem(ue.UnrealEditorSubsystem).get_editor_world()
    if world.get_name() != "LivingSutherlandPassage":
        raise ValueError("Rain must be added to the isolated DC031 map")
    if hashlib.sha256(SOURCE.read_bytes()).hexdigest() != RAIN_HASH:
        raise ValueError("The credited rain loop changed")
    path = DESTINATION + "/BellRainField"
    lib = ue.EditorAssetLibrary
    if lib.does_asset_exist(path):
        raise FileExistsError(path)
    asset_task = ue.AssetImportTask()
    asset_task.set_editor_property("filename", str(SOURCE))
    asset_task.set_editor_property("destination_path", DESTINATION)
    asset_task.set_editor_property("automated", True)
    asset_task.set_editor_property("save", False)
    ue.AssetToolsHelpers.get_asset_tools().import_asset_tasks([asset_task])
    wave = lib.load_asset(path)
    if not isinstance(wave, ue.SoundWave):
        raise RuntimeError("Rain import did not produce a SoundWave")
    wave.set_editor_property("looping", True)
    if not lib.save_loaded_asset(wave, False):
        raise RuntimeError("Rain wave was not saved")

    actors = ue.get_editor_subsystem(ue.EditorActorSubsystem)
    rain = actors.spawn_actor_from_class(ue.AmbientSound, ue.Vector(*center), ue.Rotator())
    rain.set_actor_label("DC031 exterior rain")
    audio = rain.get_component_by_class(ue.AudioComponent)
    audio.set_sound(wave)
    audio.set_editor_property("auto_activate", True)
    audio.set_volume_multiplier(.18)
    override = ue.SoundAttenuationSettings()
    override.set_editor_property("attenuation_shape_extents", ue.Vector(165, 165, 165))
    override.set_editor_property("falloff_distance", 900.)
    override.set_editor_property("spatialize", True)
    override.set_editor_property("attenuate", True)
    audio.set_editor_property("override_attenuation", True)
    audio.set_editor_property("attenuation_overrides", override)
    return rain.get_path_name()
