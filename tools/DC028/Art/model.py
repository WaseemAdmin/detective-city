"""Private Blender build from surveyed dimensions and CC0 object copies."""
import sys
import json
from pathlib import Path
from math import atan,pi
import bpy
from mathutils import Matrix

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/"DC018/Bridge")]
from private28 import ART,LAMP,CASK,REPORT,check,sha,write,BASE
from masonry import Close,bridge,facade,PALETTE
from casement import shop

PALETTE.update(GlassCase=(.2,.15,.1),Mantle=(1.,.62,.28))
FIXTURES=[(-4.968,1.598,2.273,1.),(-3.29,11.632,3.239,.84),(3.36,11.63,2.906,.84)]


def fittings(q):
    # The stair's existing cage receives its own clear chimney and gas mantle.
    q.rod("GlassCase",(-4.06,2.64,2.395),(-4.06,2.64,2.685),.09,.125,6)
    for r,s,z,k in FIXTURES+[(-4.06,3.253,1.882,1.)]:
        x=s-.6136*k
        q.rod("Brass",(r,x,z+.551*k),(r,x,z+.628*k),.019*k,.029*k,12)
        q.rod("Mantle",(r,x,z+.625*k),(r,x,z+.711*k),.026*k,.021*k,16)
        q.rod("Mantle",(r,x,z+.711*k),(r+.008*k,x,z+.751*k),.021*k,.003*k,16)


def geometry(name,fn):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    q=Close()
    fn(q)
    obj=bpy.data.objects.new(name,q.mesh())
    bpy.context.scene.collection.objects.link(obj)
    return export(name,[obj])


def export(name,objects):
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0]
    if len(objects)>1:
        bpy.ops.object.join()
    obj=objects[0]
    bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    obj.name=obj.data.name=name
    assert obj.data.uv_layers and obj.matrix_world==Matrix.Identity(4)
    path=ART/(name+".glb")
    bpy.ops.export_scene.gltf(filepath=str(path),use_selection=True,export_format="GLB",
                              export_yup=True,export_animations=False,export_texcoords=True,
                              export_normals=True,export_materials="EXPORT")
    corners=list(zip(*obj.bound_box))
    bounds=[[round(op(corners[i])*100,3) for i in (1,0,2)] for op in (min,max)]
    if name=="Cabinet":
        assert bounds[0][1]>450 and bounds[0][2]>1.
    if name=="Coopers":
        assert bounds[1][1]<-318 and bounds[1][0]<128
    return dict(sha=sha(path),bounds=bounds,triangles=len(obj.data.loop_triangles))


def kit(name,src,object_name,placements,slots):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(src))
    proto=bpy.data.objects[object_name]
    for m in proto.data.materials:
        m.use_nodes=False
        m.name=slots[m.name]
    bpy.ops.object.select_all(action="DESELECT")
    items=[]
    for r,s,z,size,yaw,tilt in placements:
        o=proto.copy()
        bpy.context.scene.collection.objects.link(o)
        o.data=proto.data.copy()
        o.matrix_world=(Matrix.Translation((r,s,z)) @ Matrix.Rotation(tilt,4,"X")
                        @ Matrix.Rotation(yaw,4,"Z") @ Matrix.Scale(size,4))
        items.append(o)
    bpy.context.view_layer.update()
    return export(name,items)


def main():
    check()
    if (ART/"Source.json").exists():
        raise FileExistsError("Already published")
    ART.mkdir(parents=True,exist_ok=True)
    REPORT.mkdir(parents=True,exist_ok=True)
    outputs={k:geometry(k,f) for k,f in (("Voussoirs",bridge),("CloseFront",facade),
                                        ("Cabinet",shop),("Chimneys",fittings))}
    outputs["Gaslight"]=kit("Gaslight",LAMP/"street_lamp_02_2k.gltf","street_lamp_02",
                            [(*v,0.,0.) for v in FIXTURES],
                            {"street_lamp_02":"LampIron","street_lamp_02_glass":"GlassCase",
                             "street_lamp_02_bulb":"Mantle"})
    barrels=[(-3.733,.291,.04*.291,1.,.42,atan(.04)),(-4.172,.934,.04*.934,.867,2.7,atan(.04))]
    outputs["Coopers"]=kit("Coopers",CASK/"wooden_barrels_01_2k.gltf","wooden_barrels_01_barrel01",
                           barrels,{"wooden_barrels_01_barrel01":"Cask"})
    paths=[p for root in (CASK,LAMP) for p in root.rglob("*") if p.is_file()]
    write(ART/"Source.json",dict(models=outputs,inputs={p.as_posix():sha(p) for p in paths},
                                 lights_cm=[[round(100*(s-.6136*k),2),r*100,round(100*(z+.675*k),2)]
                                            for r,s,z,k in FIXTURES]))
    print("DC028",outputs)


if __name__=="__main__":
    main()
