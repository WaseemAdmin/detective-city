"""Run inside the private DanielStage editor only. Never edit a stock preset."""
from hashlib import sha256
from pathlib import Path

import unreal as ue

STAGE = Path("C:/Hackathon/DC023/Stage")
SOURCE = "/MetaHumanCharacter/Optional/Presets/Bruce"
TARGET = "/Game/Characters/Daniel"
FILE = STAGE / "Content/Characters/Daniel.uasset"


def save(character, milestone):
    if character.get_path_name() != TARGET + ".Daniel":
        raise RuntimeError("Unexpected character path")
    if not ue.EditorAssetLibrary.save_loaded_asset(character, False) or not FILE.is_file():
        raise RuntimeError("Could not save private Daniel")
    ue.log(f"DC023 {milestone} {TARGET} SHA256 {sha256(FILE.read_bytes()).hexdigest()}")


def make_editable():
    if FILE.exists() or ue.EditorAssetLibrary.does_asset_exist(TARGET):
        raise RuntimeError("Daniel already exists")
    preset = ue.load_asset(SOURCE)
    if not isinstance(preset, ue.MetaHumanCharacter):
        raise RuntimeError("Missing stock Creator character")
    character = ue.AssetToolsHelpers.get_asset_tools().duplicate_asset("Daniel", "/Game/Characters", preset)
    if not isinstance(character, ue.MetaHumanCharacter):
        raise RuntimeError("Failed to duplicate Creator character")
    save(character, "saved editable Bruce copy")
    return character


def request_once(name):
    # A failed or interrupted submission requires inspection before further action.
    with (STAGE / (name + ".started")).open("x", encoding="utf-8") as file:
        file.write(TARGET)
    ue.log("DC023 requesting " + name)


def prepare(subsystem, character):
    rig = ue.MetaHumanCharacterAutoRiggingRequestParams()
    rig.blocking = True
    rig.report_progress = False
    rig.rig_type = next(getattr(ue.MetaHumanRigType, key) for key in dir(ue.MetaHumanRigType)
                        if key.replace("_", "") == "JOINTSANDBLENDSHAPES")
    character.get_editor_property("bHasFaceDNABlendshapes")
    request_once("AutoRig")
    subsystem.request_auto_rigging(character, rig)
    if not character.get_editor_property("bHasFaceDNABlendshapes"):
        raise RuntimeError("DC023 rig unconfirmed. Stop before texture request")
    save(character, "face rigged")

    textures = ue.MetaHumanCharacterTextureRequestParams()
    textures.blocking = True
    textures.report_progress = False
    request_once("TextureSources")
    subsystem.request_texture_sources(character, textures)
    if not character.has_high_resolution_textures:
        raise RuntimeError("DC023 texture sources unavailable")
    save(character, "texture sources ready")


def assemble(subsystem, character):
    if not subsystem.can_build_meta_human(character, True):
        raise RuntimeError("DC023 Creator assembly requirements unmet")
    params = ue.MetaHumanCharacterEditorBuildParameters()
    params.pipeline_type = ue.MetaHumanDefaultPipelineType.OPTIMIZED
    params.pipeline_quality = ue.MetaHumanQualityLevel.HIGH
    params.absolute_build_path = "/Game/MetaHumans"
    params.common_folder_path = "/Game/MetaHumans/Common"
    subsystem.build_meta_human(character, params)
    if not ue.EditorAssetLibrary.does_asset_exist("/Game/MetaHumans/Daniel/BP_Daniel"):
        raise RuntimeError("DC023 optimized blueprint unconfirmed")
    save(character, "optimized build ready")


def run():
    project = Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir()))
    if project.resolve() != STAGE.resolve() or not (project / "DanielStage.uproject").is_file():
        raise RuntimeError("Wrong project")
    character = make_editable()
    subsystem = ue.get_editor_subsystem(ue.MetaHumanCharacterEditorSubsystem)
    if not subsystem.try_add_object_to_edit(character):
        raise RuntimeError("Unable to edit the saved copy")
    try:
        prepare(subsystem, character)
        assemble(subsystem, character)
    finally:
        if subsystem.is_object_added_for_editing(character):
            subsystem.remove_object_to_edit(character)


run()
