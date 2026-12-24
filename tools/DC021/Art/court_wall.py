"""Read three approved data textures only. No raw Quixel data is kept in source."""
import hashlib
from pathlib import Path
from zipfile import ZipFile

from court_basis import FRAMES, digest

ARCHIVE = Path.home()/"Downloads/stone_wall_vmiibjkn_4k_ue_high.zip"
ZIP_HASH = "55f4dd9ad885307e36dffc3715868753f6ce9876fb41013f4303d2023315f863"
PNG = {
    "B": "0de263f22b33206c209300b9c97c27a03a9dcd0b371fbd06366fffa8b3b15748",
    "N": "aabfe6656a28fba05a9d55bdbd8863003729c7565ac9759e979a8ca6cbb70f65",
    "ORM": "298aa732d7e9ac1c4e3b53d91162d67a93a8c35c6ba26adb55b56c4f97b7170b",
}
PRIVATE = FRAMES.parent/"Unreal"/"Saved"/"ClockmakerCourtSource"/"vmiibjkn"


def file_for(channel):
    return PRIVATE/f"T_vmiibjkn_4K_{channel}.png"


def private_inputs():
    if digest(ARCHIVE) != ZIP_HASH:
        raise ValueError("Unexpected wall archive")
    PRIVATE.mkdir(parents=True)
    with ZipFile(ARCHIVE) as package:
        for key, sha in PNG.items():
            dest = file_for(key)
            data = package.read("Textures/"+dest.name)
            if hashlib.sha256(data).hexdigest() != sha:
                raise ValueError(f"Unverified texture {dest.name}")
            with dest.open("xb") as f:
                f.write(data)


def masonry(part, slot):
    import unreal as ue
    from court_basis import ROOT
    from court_finishes import Finish, SAMPLER, save
    from finishes import GRAPH, LIB, import_one

    class Wall(Finish):
        def __init__(self, base):
            self.index = 0
            self.material = LIB.duplicate_asset(base.get_path_name().split(".")[0], ROOT+"/Finishes/CourtAshlar")
            if not self.material or not self.material.get_path_name().startswith(ROOT+"/"):
                raise RuntimeError("Could not isolate the ashlar finish")

        def layer(self, prop, size, source, blend, expr):
            before = GRAPH.get_material_property_input_node(self.material, prop)
            if not before:
                raise RuntimeError(f"No inherited {prop}")
            if prop == ue.MaterialProperty.MP_AMBIENT_OCCLUSION:
                before = self.axis(before, 0)
            node = self.formula("Court only", size, expr, Existing=before, Quarry=source, Amount=blend)
            self.output(node, prop)

    base = part.get_material(slot)
    if base.get_name() != "WeatheredWall":
        raise RuntimeError(f"Unexpected stone {base.get_path_name()}")
    wall = Wall(base)
    # StairStreet UV0 is (X,-Z)/150 on the shop side, including joint offsets.
    uv = wall.expr("TextureCoordinate", u_tiling=.6, v_tiling=.6)
    tc = ue.TextureCompressionSettings
    samples, paths = {}, {}
    for key, setting, sampler in (("B", tc.TC_DEFAULT, SAMPLER.SAMPLERTYPE_COLOR),
                                  ("N", tc.TC_NORMALMAP, SAMPLER.SAMPLERTYPE_NORMAL),
                                  ("ORM", tc.TC_MASKS, SAMPLER.SAMPLERTYPE_MASKS)):
        path = file_for(key)
        if digest(path) != PNG[key]:
            raise RuntimeError("Wall texture changed")
        tex = import_one(path, ROOT+"/Masonry/"+key, ue.Texture2D)
        tex.set_editor_property("compression_settings", setting)
        tex.set_editor_property("srgb", key == "B")
        if key == "N":
            # G correlates positively with down-image height derivative in the raw PNG.
            tex.set_editor_property("flip_green_channel", True)
        save(tex)
        paths[key] = tex.get_path_name()
        samples[key] = wall.expr("TextureSample", texture=tex, sampler_type=sampler)
        wall.connect(uv, samples[key], "UVs")

    # Retain modeled courses. Suppress scanned cavities that would double their joints.
    amount = wall.formula("Right elevation", 1, """
        float edge = min(P.x+500,1000-P.x);
        float side = smoothstep(478,496,P.y)*(1-smoothstep(520,575,P.y));
        float patch = smoothstep(0,37,edge)*side*(1-smoothstep(985,1045,P.z));
        return patch*(.16+.68*smoothstep(.57,.91,Occlusion.r)*smoothstep(.62,.95,Relief.z));
    """, P=wall.expr("WorldPosition"), Occlusion=samples["ORM"], Relief=samples["N"])
    mp = ue.MaterialProperty
    wall.layer(mp.MP_BASE_COLOR, 3, samples["B"], amount,
               "return lerp(Existing,Quarry*float3(.84,.80,.74),Amount);")
    wall.layer(mp.MP_NORMAL, 3, samples["N"], amount,
               "return lerp(Existing,Quarry,Amount);")
    wall.layer(mp.MP_ROUGHNESS, 1, samples["ORM"], amount,
               "return lerp(Existing,.14+.67*Quarry.g,Amount);")
    wall.layer(mp.MP_AMBIENT_OCCLUSION, 1, samples["ORM"], amount,
               "return lerp(Existing,Quarry.r,Amount);")
    mat = wall.finish()
    part.set_material(slot, mat)
    if part.get_material(slot) != mat:
        raise RuntimeError("Wall finish missing")
    return dict(id="vmiibjkn", tile_m=[2.5, 2.5], textures=paths, flip_green=True,
                actor="StairStreet", slot=slot, material=mat.get_path_name(), region="right facade")
