"""Private Blender build. Retain the checked Poly Haven maps on fitted copies."""
import json
from pathlib import Path
import sys
import bpy
from mathutils import Matrix, Vector
from math import pi

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
TOOLS=HERE.parents[1]
sys.path[:0]=[str(HERE),str(TOOLS/"DC015/Scene"),str(TOOLS/"DC024/Art"),str(TOOLS/"DC021/Shop"),str(TOOLS/"DC018/Bridge")]
from craft import Room,clock,v
from shell import shop
from remodel import SOURCES, rebuild

from isolate import ROOT,sha

DEST=ROOT/"Fitted"
LIB=Path("D:/Hackathon/Assets/DC024")
parts={}


def export(name,obj):
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    obj.name=obj.data.name=name
    path=DEST/(name+".glb")
    bpy.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_format="GLB",
                              export_yup=True,export_animations=False,export_texcoords=True,
                              export_normals=True,export_materials="EXPORT")
    corners=[Vector(p) for p in obj.bound_box]
    points=[(100*p.y,100*p.x,100*p.z) for p in corners]
    parts[name]=dict(bounds=[f(axis) for f in (min,max) for axis in zip(*points)],
                     sha=sha(path),triangles=len(obj.data.loop_triangles))
    print("DC025",name,parts[name])



def build():
    if DEST.exists():
        raise FileExistsError(DEST)
    DEST.mkdir()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name,(src,edit) in SOURCES.items():
        path=DEST/(name+".glb")
        count=rebuild(src,path,edit)
        parts[name]=dict(sha=sha(path),source=sha(src),triangles=count)
        print("DC025",name,count)
    room=Room()
    shop(room)
    obj=bpy.data.objects.new("JoinedRoom",room.mesh_for("JoinedRoom"))
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.update()
    export("JoinedRoom",obj)
    (DEST/"sources.json").write_text(json.dumps(parts,indent=2))


build()
