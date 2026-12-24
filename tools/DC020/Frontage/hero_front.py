"""Blender 5.3 background entry point for the DC020 close-up additions."""
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"DC019/Frontage")]
from frontage import Front, quarry
from hero_shop import shop
from hero_verge import stair_return, curb, cooperage
from check_hero import verify


class StreetQuarry(quarry.Quarry):
    def stone(self, damp=False):
        shades = ["Stone_Smoke", "Stone_Silver", "Stone_Ochre"]
        if damp:
            shades.extend(["Stone_Damp"]*3)
        return self.rng.choice(shades)


def assemble():
    q = StreetQuarry()
    shop(Front(q,1))
    stair_return(q)
    curb(q)
    cooperage(q)
    data = q.mesh()
    data.name = "WatchCloseHeroFront"
    for mat in data.materials:
        if mat.name.startswith("Brass"):
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            bsdf.inputs["Metallic"].default_value = .73
            bsdf.inputs["Roughness"].default_value = .29
    obj = bpy.data.objects.new(data.name, data)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    print(q.blocks, "closed solids")


def build():
    path = HERE/"HeroFront.glb"
    temp = HERE/"HeroFront.build.glb"
    if path.exists() or temp.exists():
        raise FileExistsError("Use a fresh destination")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    assemble()
    try:
        bpy.ops.export_scene.gltf(filepath=str(temp), use_selection=True, export_format="GLB",
                                  export_yup=True, export_animations=False, export_texcoords=True,
                                  export_normals=True, export_materials="EXPORT")
        verify(temp)
        temp.rename(path)
    finally:
        temp.unlink(missing_ok=True)


if __name__ == "__main__":
    build()
