"""Build four new wet finishes on the copied GaslightClose road actor only."""

import json
from math import isfinite
from pathlib import Path
import runpy


_HERE = Path(__file__).resolve().parent
_LEVEL = "/Game/GaslightClose.GaslightClose:PersistentLevel"
_DEST = "/Game/GaslightCloseAssets/Road"
_SOURCE = "/Game/RainyCloseAssets/Street"
_COURSES = _SOURCE + "/Mesh/Courses/StaticMeshes/Courses.Courses"
_SCANS = "/Game/OldTownAssets/Scans/cobble_"

# Absorbed moisture, stone tint, dielectric specular response.
_FINISHES = {
    "Damp": (.20, (.77, .73, .70), .36),
    "Basalt": (.39, (.54, .58, .63), .41),
    "Rain": (.65, (.66, .64, .62), .45),
    "Water": (.93, (.60, .62, .68), .48),
}


def _lamps():
    street = [(-580, 343), (-300, -343), (1815, -343), (970, 343)]
    lights = [(x, y, 305 + .04*x, 1.0) for x, y in street]
    bridge = _HERE.parents[1] / "DC018/Bridge/lights.json"
    points = json.loads(bridge.read_text(encoding="utf-8"))
    if len(points) != 2 or not all(len(p) == 3 and all(map(isfinite, p)) for p in points):
        raise ValueError("Expected the two surveyed BellClose lantern positions")
    return lights + [(x, y, z, .57 if y < 0 else .44) for x, y, z in points]


def _road_slots(ue, actors):
    level = ue.get_editor_subsystem(ue.LevelEditorSubsystem).get_current_level()
    if not level or level.get_path_name() != _LEVEL:
        raise RuntimeError("Only the active GaslightClose map may receive wet materials")
    candidates = [a for a in actors.get_all_level_actors()
                  if a.get_path_name().startswith(_LEVEL + ".")
                  and a.get_actor_label() == "Worn granite courses"]
    if len(candidates) != 1:
        raise RuntimeError("Expected one copy of Worn granite courses")
    part = candidates[0].get_component_by_class(ue.StaticMeshComponent)
    if not part or part.get_editor_property("static_mesh").get_path_name() != _COURSES:
        raise RuntimeError("Unexpected granite course mesh")
    slots = {}
    for i in range(part.get_num_materials()):
        previous = part.get_material(i)
        name = previous.get_name()
        key = name.removeprefix("Glaze_")
        if (key not in _FINISHES or key in slots or name != "Glaze_" + key or
                previous.get_path_name() != f"{_SOURCE}/Materials/{name}.{name}"):
            raise RuntimeError(f"Unexpected inherited road material {name}")
        slots[key] = i
    if slots.keys() != _FINISHES.keys():
        raise RuntimeError("Incomplete granite material slots")
    return part, slots


def _scans(ue):
    library = ue.EditorAssetLibrary
    maps = {}
    for channel in ("color", "normal", "arm"):
        folder = _SCANS + channel
        path, = library.list_assets(folder, recursive=True, include_folder=False)
        tex = library.load_asset(path)
        if not isinstance(tex, ue.Texture2D) or not tex.get_path_name().startswith(folder + "/"):
            raise RuntimeError(f"Missing licensed cobblestone scan {channel}")
        maps[channel] = tex
    return maps


class _WetGraph:
    def __init__(self, ue, material):
        self.ue = ue
        self.mat = material
        self.edit = ue.MaterialEditingLibrary

    def _node(self, kind, x, y, **attrs):
        cls = getattr(self.ue, "MaterialExpression" + kind)
        node = self.edit.create_material_expression(self.mat, cls, x, y)
        if not node:
            raise RuntimeError("Missing road expression " + kind)
        for key, value in attrs.items():
            node.set_editor_property(key, value)
        return node

    def _wire(self, source, node, pin):
        if not self.edit.connect_material_expressions(source[0], source[1], node, pin):
            raise RuntimeError("Road expression connection failed at " + pin)

    def _shader(self, label, code, channels, x, y, **sources):
        kind = getattr(self.ue.CustomMaterialOutputType, f"CMOT_FLOAT{channels}")
        node = self._node("Custom", x, y, code=code, output_type=kind, description=label)
        # UE 5.9's Custom expression has an unnamed input at construction.
        # Add named pins with the editing library, leaving that default untouched.
        for pin, source in sources.items():
            self.edit.add_custom_input(node, pin)
            self._wire(source, node, pin)
        return node, ""

    def _sample(self, texture, kind, uv, x, y):
        node = self._node("TextureSample", x, y, texture=texture, sampler_type=kind)
        self._wire(uv, node, "UVs")
        return node, "RGB"

    def build(self, scans, shader, wetness, tint, specular):
        sampler = self.ue.MaterialSamplerType
        uv = self._node("TextureCoordinate", -2400, -690), ""
        world = self._node("WorldPosition", -2400, 170), ""
        broad = self._shader("Drainage scale", shader["WEAR_UV"], 2, -2080, 280, DcWorld=world)
        colour = self._sample(scans["color"], sampler.SAMPLERTYPE_COLOR, uv, -1650, -1110)
        normal = self._sample(scans["normal"], sampler.SAMPLERTYPE_NORMAL, uv, -1640, -770)
        stone = self._sample(scans["arm"], sampler.SAMPLERTYPE_MASKS, uv, -1660, -420)
        wear = self._sample(scans["arm"], sampler.SAMPLERTYPE_MASKS, broad, -1660, 90)
        wet = self._node("Constant", -1640, 470, r=wetness), ""
        dye = self._node("Constant3Vector", -1060, -1150, constant=self.ue.LinearColor(*tint, 1)), "RGB"
        clock = self._node("Time", -1640, 640), ""
        depth = self._node("PixelDepth", -1640, 800), ""
        film = self._shader("Runoff and rain rings", shader["FILM"], 4, -1140, 0,
                            DcWorld=world, DcClock=clock, DcDepth=depth, DcStone=stone,
                            DcWear=wear, DcWet=wet)
        base = self._shader("Darkened granite", shader["STONE"], 3, -480, -870,
                            DcFilm=film, DcAlbedo=colour, DcWet=wet, DcWear=wear, DcTint=dye)
        rough = self._shader("Surface finish", shader["ROUGHNESS"], 1, -480, -500,
                             DcFilm=film, DcWet=wet, DcStone=stone, DcWear=wear)
        relief = self._shader("Tangent ripples", shader["NORMAL"], 3, -480, -190,
                              DcNormal=normal, DcFilm=film)
        # PixelNormalWS reads the final normal. Only the emissive branch uses it.
        surface = self._node("PixelNormalWS", -1100, 570), ""
        view = self._node("CameraVectorWS", -1100, 760), ""
        shine = self._shader("Sky and six gas lamps", shader["LIGHT"], 3, -480, 300,
                             DcFilm=film, DcWorld=world, DcView=view, DcSurface=surface,
                             DcWet=wet, DcStone=stone, DcWear=wear)
        spec = self._node("Constant", -450, 870, r=specular), ""
        mp = self.ue.MaterialProperty
        for (src, channel), prop in ((base, mp.MP_BASE_COLOR), (rough, mp.MP_ROUGHNESS),
                                     (relief, mp.MP_NORMAL), (shine, mp.MP_EMISSIVE_COLOR),
                                     (spec, mp.MP_SPECULAR), ((stone[0], "R"), mp.MP_AMBIENT_OCCLUSION)):
            if not self.edit.connect_material_property(src, channel, prop):
                raise RuntimeError(f"Missing road output {prop}")
        self.edit.recompile_material(self.mat)


def wet(actors):
    """Run once after copying BellClose. Art saves the persistent level."""
    import unreal as ue

    part, slots = _road_slots(ue, actors)
    scans = _scans(ue)
    shader = runpy.run_path(str(_HERE / "sett_optics.py"))
    lamps = _lamps()
    shader["LIGHT"] = shader["reflected_light"](lamps)
    library = ue.EditorAssetLibrary
    if any(library.does_asset_exist(f"{_DEST}/Film_{name}") for name in slots):
        raise FileExistsError("GaslightClose road assets must be fresh")
    tools = ue.AssetToolsHelpers.get_asset_tools()
    replacements = {}
    for key, i in slots.items():
        name = "Film_" + key
        material = tools.create_asset(name, _DEST, ue.Material, ue.MaterialFactoryNew())
        if not material or material.get_path_name() != f"{_DEST}/{name}.{name}":
            raise RuntimeError("Could not isolate new road material " + name)
        _WetGraph(ue, material).build(scans, shader, *_FINISHES[key])
        if not library.save_loaded_asset(material, False):
            raise RuntimeError("Failed to save " + name)
        replacements[i] = material
    for i, material in replacements.items():
        part.set_material(i, material)
    ue.log(f"GaslightClose installed {len(replacements)} granite finishes with lamps {lamps}")
    return len(replacements)
