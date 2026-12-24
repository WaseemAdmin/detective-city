"""Private Blender build for DC026 only. Coordinates are Blender right/uphill/up."""
import json
from pathlib import Path
import sys
import bpy
from mathutils import Matrix

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
TOOLS=HERE.parents[1]
sys.path[:0]=[str(HERE)]+[str(TOOLS/p) for p in ("DC018/Bridge","DC015/Scene","DC022/Street","DC025/Art")]
from private_stage import ROOT, BASE, sha
from architecture import stair, distance
from drainage import curb, masonry, water, market, paving, irregular
from quarry import Quarry, PALETTE
from remodel import rebuild
from portable import Workshop

DEST=ROOT/"Models"
PALETTE.update(Puddle=(.04,.06,.085))
report={}


def export(name,obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    obj.name=obj.data.name=name
    path=DEST/(name+".glb")
    bpy.context.view_layer.update()
    bpy.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_format="GLB",
                              export_yup=True,export_animations=False,export_texcoords=True,
                              export_normals=True,export_materials="EXPORT")
    report[name]=dict(sha=sha(path),triangles=len(obj.data.loop_triangles))
    print("DC026",name,report[name])


def build_stone(name,builders):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    q=Quarry()
    for builder in builders:
        builder(q)
    obj=bpy.data.objects.new(name,q.mesh())
    bpy.context.scene.collection.objects.link(obj)
    export(name,obj)


def pipe():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    path=ROOT/"Scout/modular_metal_gutter/modular_metal_gutter_2k.gltf"
    bpy.ops.import_scene.gltf(filepath=str(path))
    template={o.name.removeprefix("modular_metal_gutter_"):o for o in bpy.context.scene.objects if o.type=="MESH"}
    copies=[]
    iron=bpy.data.materials.new("RainIron")
    def add(key,r,s,h):
        obj=template[key].copy()
        obj.data=template[key].data.copy()
        bpy.context.scene.collection.objects.link(obj)
        obj.matrix_world=Matrix.Identity(4)
        obj.data.transform(Matrix.Translation((r,s,h)) @ Matrix.Scale(.70,4))
        obj.data.materials.clear()
        obj.data.materials.append(iron)
        copies.append(obj)
    for r,s in ((4.73,6.91),(-3.92,2.38),(4.709,-1.34)):
        base=.04*s+.196
        for i in range(13):
            add("section",r,s,base+.697*i)
            if i%2==0:
                add("coupler",r,s,base+.697*i-.024)
        add("outlet",r,s,base-.027)
    bpy.ops.object.select_all(action="DESELECT")
    for item in copies:
        item.select_set(True)
    bpy.context.view_layer.objects.active=copies[0]
    bpy.ops.object.join()
    export("Leader",copies[0])


def main():
    DEST.mkdir(exist_ok=True)
    for name,file,edit in (("ScoredSetts",TOOLS/"DC022/Street/RainSetts.glb",irregular),
                           ("Market",BASE.parent/"Fitted/PassageMarket.glb",market),
                           ("Landing",BASE.parent/"Fitted/PassageStreet.glb",paving)):
        path=DEST/(name+".glb")
        if not path.exists():
            rebuild(file,path,edit)
        data=Workshop(path)
        count=sum(data.doc["accessors"][p["indices"]]["count"]//3 for p in data.doc["meshes"][0]["primitives"])
        report[name]=dict(sha=sha(path),source=sha(file),triangles=count)
    build_stone("LanternLane",[distance])
    build_stone("CloseSteps",[stair,masonry,curb])
    build_stone("Runoff",[water])
    pipe()
    with (DEST/"sources.json").open("x") as f:
        json.dump(report,f,indent=2)


main()
