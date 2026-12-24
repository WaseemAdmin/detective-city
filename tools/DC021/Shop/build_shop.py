"""blender -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/DC021/Shop/build_shop.py"""
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[1]
sys.path[:0] = [str(HERE),str(TOOLS/"DC018/Bridge"),str(TOOLS/"DC019/Frontage")]

from bench import Bench, COLOURS, PALETTE
from joinery import joinery
from display import display
from lantern import lantern, R, S, Z
from check_shop import verify


def export(name,generate,path):
    q = Bench()
    generate(q)
    mesh = q.mesh_for(name)
    obj = bpy.data.objects.new(name,mesh)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_format="GLB",
                              export_yup=True,export_animations=False,export_texcoords=True,
                              export_normals=True,export_materials="EXPORT")
    obj.select_set(False)
    print(name,q.blocks,"closed solids")


def build():
    parts = {"Joinery":joinery,"Display":display,"Lantern":lantern}
    files = [name+".glb" for name in parts]+["shop.json"]
    if any((HERE/file).exists() for file in files):
        raise FileExistsError("Use a fresh shop destination")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    PALETTE.update(COLOURS)
    with TemporaryDirectory(dir=HERE) as temp:
        stage = Path(temp)
        for name,generate in parts.items():
            export(name,generate,stage/(name+".glb"))
        spec = {"lantern_cm":[round(x*100,2) for x in (S,R,Z)],"display_cm":[277,520.1,144.4]}
        (stage/"shop.json").write_text(json.dumps(spec,indent=2)+"\n",encoding="utf-8")
        verify(stage)
        for file in files:
            (stage/file).rename(HERE/file)


if __name__ == "__main__":
    build()
