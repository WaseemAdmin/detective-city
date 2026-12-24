"""Clockmaker Court shop finishes. Imported textures stay in the local CityStudy project."""
from pathlib import Path

import unreal as ue

from court_basis import ROOT
from finishes import GRAPH, LIB, TOOLS, import_one
from vapour import Treatment, MP

DYES = {"Wood_Oak": (1.50, .79, .43), "Wood_Claret": (1.28, .34, .23),
        "Wood_Faded": (2.31, 1.55, .81)}
SAMPLER = ue.MaterialSamplerType


def save(asset):
    if not asset.get_path_name().startswith(ROOT+"/") or not LIB.save_loaded_asset(asset, False):
        raise RuntimeError(f"Unable to save ClockmakerCourt asset {asset}")


def timber_maps(spec):
    if spec["id"] != "weathered_planks" or spec["tile_m"] != [2, 2]:
        raise ValueError("Grain direction and seam intervals require the surveyed two-metre planks")
    textures = {}
    tc = ue.TextureCompressionSettings
    for channel, setting in (("color", tc.TC_DEFAULT), ("normal", tc.TC_NORMALMAP),
                             ("roughness", tc.TC_MASKS)):
        texture = import_one(Path(spec[channel]), ROOT+"/Timber/"+channel, ue.Texture2D)
        texture.set_editor_property("compression_settings", setting)
        texture.set_editor_property("srgb", channel == "color")
        if channel == "normal":
            texture.set_editor_property("flip_green_channel", spec["normal_y"] == "GL")
        save(texture)
        textures[channel] = texture
    return textures


class Finish(Treatment):
    def __init__(self, slot):
        self.material = TOOLS.create_asset(slot, ROOT+"/Finishes", ue.Material, ue.MaterialFactoryNew())
        if not self.material:
            raise RuntimeError(f"Could not create {slot}")
        self.index = 0

    def finish(self):
        GRAPH.recompile_material(self.material)
        save(self.material)
        return self.material

    def formula(self, label, channels, code, **inputs):
        out = getattr(ue.CustomMaterialOutputType, "CMOT_FLOAT"+str(channels))
        node = self.expr("Custom", code=code, description=label, output_type=out)
        for pin, source in inputs.items():
            GRAPH.add_custom_input(node, pin)
            self.connect(source, node, pin)
        return node

    def wood(self, maps, dye):
        # UV0 U follows the timber length in metres. Scan grain runs down V.
        uv = self.expr("TextureCoordinate", u_tiling=.5, v_tiling=.5)
        grain = self.formula("Vertical grain", 2, "return float2(-Board.y,Board.x);", Board=uv)
        # Nine joints across the scan. Use a second intact strip around each
        # joint so a turned bead never appears to split into separate boards.
        other = self.formula("Intact strip", 2, "return WoodUV+float2(.05556,.18);", WoodUV=grain)
        seam = self.formula("Plank seams", 1,
                            "return 1-smoothstep(.103,.201,abs(frac(9*WoodUV.x-.02)-.5));", WoodUV=grain)

        def sample(key, kind):
            pair = []
            for coords in (grain, other):
                node = self.expr("TextureSample", texture=maps[key], sampler_type=kind)
                self.connect(coords, node, "UVs")
                pair.append(node)
            return self.formula("Board "+key, 3, "return lerp(StripA,StripB,Gap);",
                                StripA=pair[0], StripB=pair[1], Gap=seam)

        colour = sample("color", SAMPLER.SAMPLERTYPE_COLOR)
        relief = sample("normal", SAMPLER.SAMPLERTYPE_NORMAL)
        mask = sample("roughness", SAMPLER.SAMPLERTYPE_MASKS)
        # Rotate both tangent components back into the original board basis.
        normal = self.formula("Planed relief", 3,
                              "return normalize(float3(.67*Grain.y,-.67*Grain.x,max(.4,Grain.z)));",
                              Grain=relief)
        rough = self.add(self.mul(self.axis(mask, 0), .46), .135)
        self.output(self.mul(colour, self.rgb(*dye)), MP.MP_BASE_COLOR)
        self.output(rough, MP.MP_ROUGHNESS)
        self.output(normal, MP.MP_NORMAL)
        self.constant(.39, MP.MP_SPECULAR, 164)
        return self.finish()

    def metal(self, name):
        tint, polish, glow = {
            "Brass_Bright": ((.92, .61, .22), .18, (28, 14, 3)),
            "Brass_Worn": ((.59, .315, .093), .31, (7, 3, .7)),
            "Iron_Forged": ((.073, .059, .046), .46, (0, 0, 0)),
        }[name]
        patina = self.noise(self.expr("WorldPosition"), 2.7, 2)
        self.output(self.mul(self.add(self.mul(patina, .23), .95), self.rgb(*tint)), MP.MP_BASE_COLOR)
        self.output(self.add(self.mul(patina, .117), polish), MP.MP_ROUGHNESS)
        self.output(self.rgb(*glow), MP.MP_EMISSIVE_COLOR)
        self.constant(.78, MP.MP_METALLIC, 190)
        return self.finish()

    def glazing(self, outer):
        self.material.set_editor_property("blend_mode", ue.BlendMode.BLEND_TRANSLUCENT)
        self.material.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_UNLIT)
        self.material.set_editor_property("two_sided", outer)
        world, eye = self.expr("WorldPosition"), self.expr("CameraVectorWS")
        normal = self.expr("PixelNormalWS")
        # Thin plate approximation. Use true facet normals on the lantern and
        # movement case. Front and rear surfaces each contribute a small amount.
        grazing = self.formula("Oblique reflection", 1,
                               "return pow(1-saturate(abs(dot(Nrm,Sight))),3);", Nrm=normal, Sight=eye)
        streak = self.noise(self.mul(world, self.rgb(1, 1, .079)), 4.5, 2)
        opacity = self.add(self.mul(grazing, .33 if outer else .15), .077 if outer else .041)
        opacity = self.add(opacity, self.mul(streak, .044 if outer else .012))
        image = self.formula("Street lantern glint", 1, """
            float3 r = reflect(-Sight,Nrm);
            float a = dot(r,normalize(float3(-300,-343,293)-Pos));
            float b = dot(r,normalize(float3(970,343,343.8)-Pos));
            return smoothstep(.994,1,max(a,b));
        """, Nrm=normal, Sight=eye, Pos=world)
        opacity = self.add(opacity, self.mul(image, .24))
        return self.translucent(opacity, self.add(self.rgb(79,106,160), self.mul(image, self.rgb(790,370,103))))


class Palette:
    def __init__(self, timber):
        self.textures = timber_maps(timber)
        self.materials = {}

    def fetch(self, name):
        if name not in self.materials:
            finish = Finish(name)
            if name in DYES:
                material = finish.wood(self.textures, DYES[name])
            elif name.startswith("Glass_"):
                material = finish.glazing(name == "Glass_Window")
            elif name == "Glow_Mantle":
                material = finish.lit((.97, .68, .28), (8200, 4120, 1060))
            else:
                material = finish.metal(name)
            self.materials[name] = material
        return self.materials[name]
