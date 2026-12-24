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
sys.path[:0]=[str(HERE),str(TOOLS/"DC021/Shop"),str(TOOLS/"DC018/Bridge")]
from craft import Room,clock,v
from shop import shop
from workbench import work
from isolate import ROOT,sha

DEST=ROOT/"Models"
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
    print("DC024",name,parts[name])


def stock(key,name,placements,flat=False,scale=1.):
    path=LIB/key/(key+"_2k.gltf")
    bpy.ops.object.select_all(action="DESELECT")
    bpy.ops.import_scene.gltf(filepath=str(path))
    meshes=[o for o in bpy.context.selected_objects if o.type=="MESH"]
    for o in meshes:
        o.data.transform(o.matrix_world)
        o.matrix_world=Matrix.Identity(4)
    bpy.context.view_layer.objects.active=meshes[0]
    bpy.ops.object.join()
    obj=meshes[0]
    placed=[]
    for x,y,z,yaw in placements:
        copy=obj.copy()
        copy.data=obj.data.copy()
        bpy.context.scene.collection.objects.link(copy)
        rot=Matrix.Rotation((90+yaw)*pi/180,4,"Z")
        if flat:
            rot @= Matrix.Rotation(-pi/2,4,"X")
        copy.data.transform(Matrix.Translation(v(x,y,z)) @ rot @ Matrix.Scale(scale,4))
        placed.append(copy)
    bpy.ops.object.select_all(action="DESELECT")
    for item in placed:
        item.select_set(True)
    bpy.context.view_layer.objects.active=placed[0]
    if len(placed)>1:
        bpy.ops.object.join()
    bpy.context.view_layer.update()
    export(name,placed[0])


def far(q):
    for x,r in ((-320,39),(62,32),(271,36)):
        clock(q,x,0,241,r,47,11)
    q.vertices=[(5-a,b,c) for a,b,c in q.vertices]
    q.faces=[tuple(reversed(f)) for f in q.faces]


def build():
    DEST.mkdir()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for name,builder in (("Shop",shop),("Repair",work),("Regulators",far)):
        room=Room()
        builder(room)
        obj=bpy.data.objects.new(name,room.mesh_for(name))
        bpy.context.scene.collection.objects.link(obj)
        bpy.context.view_layer.update()
        export(name,obj)
    stock("pocket_watch","MuirWatch",[(185,80,93.49,0),(265,70,93.19,40)],True)
    stock("magnifying_glass_01","Lens",[(191,86,93.23,13)],True,.40)
    stock("wooden_stool_01","Stools",[(126,151,0,6),(252,155,0,-12)])
    stock("mantel_clock_01","Mantel",[(94,29,142.4,0),(279,49,92.4,-9),(37,913,100,180)])
    (DEST/"sources.json").write_text(json.dumps(parts,indent=2))


build()
