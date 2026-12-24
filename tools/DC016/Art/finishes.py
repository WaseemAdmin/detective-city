"""Old Town surface library. Only newly imported scans and materials are editable."""
import hashlib
import json
from pathlib import Path

import unreal as ue


LIB = ue.EditorAssetLibrary
GRAPH = ue.MaterialEditingLibrary
TOOLS = ue.AssetToolsHelpers.get_asset_tools()
DEST = "/Game/OldTownAssets"
PAVED = "/Game/PavedBlock/Paved/Materials/"
REPO = Path(__file__).resolve().parents[3]


def original(name):
    material = LIB.load_asset(PAVED + name)
    if not isinstance(material, ue.MaterialInterface):
        raise RuntimeError(f"Missing original {name}")
    return material


def import_one(path, folder, kind):
    task = ue.AssetImportTask()
    for key, value in dict(filename=str(path), destination_path=folder,
                           automated=True, replace_existing=False, save=True).items():
        task.set_editor_property(key, value)
    TOOLS.import_asset_tasks([task])
    found = [LIB.load_asset(p) for p in LIB.list_assets(folder, recursive=True, include_folder=False)]
    matches = [asset for asset in found if isinstance(asset, kind)]
    if len(matches) != 1 or not matches[0].get_path_name().startswith(folder + "/"):
        raise RuntimeError(f"Expected one fresh {kind.__name__} in {folder}")
    return matches[0]


def save(asset):
    if not asset.get_path_name().startswith(DEST + "/") or not LIB.save_loaded_asset(asset, False):
        raise RuntimeError(f"Could not persist new asset {asset}")


def scans():
    specs = json.loads((REPO / "tools/DC016/Materials/materials.json").read_text(encoding="utf-8-sig"))
    textures = {}
    for name in ("stone", "cobble"):
        spec = specs[name]
        if spec["license"] != "CC0" or spec["arm_channels"]["G"] != "roughness":
            raise RuntimeError(f"Unexpected licence or channels in {name}")
        maps = {}
        for channel in ("color", "normal", "arm"):
            path = (REPO / spec[channel]).resolve()
            if not path.is_relative_to(REPO) or hashlib.sha256(path.read_bytes()).hexdigest() != (
                    spec["sha256"][channel].lower()):
                raise RuntimeError(f"Unverified scan {path}")
            tex = import_one(path, f"{DEST}/Scans/{name}_{channel}", ue.Texture2D)
            if channel == "normal":
                tex.set_editor_property("compression_settings", ue.TextureCompressionSettings.TC_NORMALMAP)
                tex.set_editor_property("flip_green_channel", spec["ue_flip_green_channel"])
            elif channel == "arm":
                tex.set_editor_property("compression_settings", ue.TextureCompressionSettings.TC_MASKS)
            tex.set_editor_property("srgb", spec["srgb"][channel])
            save(tex)
            maps[channel] = tex
        textures[name] = (maps, spec["width_m"])
    return textures


class Finish:
    def __init__(self, name):
        self.material = TOOLS.create_asset(name, DEST + "/Finishes", ue.Material, ue.MaterialFactoryNew())
        if not self.material:
            raise RuntimeError(f"Could not create {name}")

    def node(self, kind, x, y, **values):
        node = GRAPH.create_material_expression(self.material, kind, x, y)
        for key, value in values.items():
            node.set_editor_property(key, value)
        return node

    @staticmethod
    def connect(source, target, pin, output=""):
        if not GRAPH.connect_material_expressions(source, output, target, pin):
            raise RuntimeError(f"Failed connection {output} to {pin}")

    @staticmethod
    def output(source, prop, channel=""):
        if not GRAPH.connect_material_property(source, channel, prop):
            raise RuntimeError(f"Failed material output {prop}")

    def constant(self, value, prop, y):
        self.output(self.node(ue.MaterialExpressionConstant, -225, y, r=value), prop)

    def finish(self):
        GRAPH.recompile_material(self.material)
        save(self.material)
        return self.material

    def surface(self, scan, uv_width, tint, minimum, spread, specular):
        maps, width = scan
        if uv_width is None:
            # The extension uses scaled cubes. Project in world centimetres
            # to keep the stone size independent of each section's length.
            world = self.node(ue.MaterialExpressionWorldPosition, -1720, 0)
            xy = self.node(ue.MaterialExpressionComponentMask, -1490, 0, r=True, g=True, b=False, a=False)
            self.connect(world, xy, "")
            uv = self.node(ue.MaterialExpressionMultiply, -1270, 0, const_b=1/(100*width))
            self.connect(xy, uv, "A")
        else:
            uv = self.node(ue.MaterialExpressionTextureCoordinate, -1300, 0,
                           u_tiling=uv_width/width, v_tiling=uv_width/width)
        samples = {}
        samplers = ue.MaterialSamplerType
        for i, (name, kind) in enumerate((("color", samplers.SAMPLERTYPE_COLOR),
                                         ("arm", samplers.SAMPLERTYPE_MASKS),
                                         ("normal", samplers.SAMPLERTYPE_NORMAL))):
            sample = self.node(ue.MaterialExpressionTextureSample, -1020, i*350 - 450,
                               texture=maps[name], sampler_type=kind)
            self.connect(uv, sample, "UVs")
            samples[name] = sample
        color = self.node(ue.MaterialExpressionConstant3Vector, -690, -560,
                          constant=ue.LinearColor(*tint, 1))
        multiply = self.node(ue.MaterialExpressionMultiply, -380, -370)
        self.connect(samples["color"], multiply, "A", "RGB")
        self.connect(color, multiply, "B")
        mp = ue.MaterialProperty
        self.output(multiply, mp.MP_BASE_COLOR)
        # Bound the wet response, preserving the scanned variation in the mask.
        scale = self.node(ue.MaterialExpressionMultiply, -655, 0, const_b=spread)
        bias = self.node(ue.MaterialExpressionAdd, -405, 0, const_b=minimum)
        self.connect(samples["arm"], scale, "A", "G")
        self.connect(scale, bias, "A")
        self.output(bias, mp.MP_ROUGHNESS)
        self.output(samples["arm"], mp.MP_AMBIENT_OCCLUSION, "R")
        self.output(samples["normal"], mp.MP_NORMAL, "RGB")
        self.constant(specular, mp.MP_SPECULAR, -155)
        self.constant(0., mp.MP_METALLIC, -250)
        return self.finish()

    def solid(self, tint, roughness, specular):
        color = self.node(ue.MaterialExpressionConstant3Vector, -440, -200,
                          constant=ue.LinearColor(*tint, 1))
        self.output(color, ue.MaterialProperty.MP_BASE_COLOR)
        self.constant(roughness, ue.MaterialProperty.MP_ROUGHNESS, 0)
        self.constant(specular, ue.MaterialProperty.MP_SPECULAR, 160)
        return self.finish()

    def hidden(self):
        self.material.set_editor_property("blend_mode", ue.BlendMode.BLEND_MASKED)
        self.constant(0., ue.MaterialProperty.MP_OPACITY_MASK, 0)
        return self.finish()


def palette():
    maps = scans()
    stone = maps["stone"]
    cobble = maps["cobble"]
    # The source mesh has planar UVs in metres divided by the original scan widths.
    overrides = {
        "Wet_Stone": Finish("RainSetts").surface(cobble, 2.4, (.58, .60, .63), .17, .36, .34),
        "Wet_Pool": Finish("Gutter").surface(cobble, 2.4, (.42, .45, .49), .11, .26, .38),
        "Ashlar": Finish("WeatheredWall").surface(stone, 1.5, (.83, .77, .70), .18, .64, .29),
        "Lintel": Finish("DressStone").surface(stone, 1.5, (1., .94, .83), .20, .52, .32),
        "Flag": Finish("WornFlags").surface(stone, 2.85, (.64, .63, .60), .13, .52, .32),
    }
    dressing = dict(stone=overrides["Ashlar"], timber=original("Walnut"), iron=original("Iron"),
                    glass=Finish("Sash").solid((.052, .088, .119), .24, .45),
                    roof=Finish("RoofSlate").solid((.041, .055, .074), .59, .31),
                    brass=original("Brass"))
    return overrides, dressing
