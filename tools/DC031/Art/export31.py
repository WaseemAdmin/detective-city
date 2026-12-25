"""Private Blender production. Verify stationary points through every baked frame."""
from pathlib import Path
import sys
import bpy
import numpy as np

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path[:0]=[str(HERE),str(HERE.parents[1]/"DC015/Scene")]
from paths31 import OUT,digest,write
from split31 import split
from rig31 import rig,animate,blend,LOOP,PIVOTS


def mesh(role,parts,arm):
    source=np.vstack([p for _,p,_,_,_ in parts])
    normals=np.vstack([n for _,_,n,_,_ in parts])
    uvs=np.vstack([t for _,_,_,t,_ in parts])
    faces=[]
    starts=[]
    count=0
    for name,p,n,uv,f in parts:
        faces.append(f+count)
        starts.append(count)
        count+=len(p)
    f=np.vstack(faces)
    data=bpy.data.meshes.new(role)
    data.from_pydata(source.tolist(),[],f.tolist())
    data.update()
    obj=bpy.data.objects.new(role,data)
    bpy.context.collection.objects.link(obj)
    uv=data.uv_layers.new(name="Inherited")
    loops=np.empty(len(data.loops),dtype=np.int32)
    data.loops.foreach_get("vertex_index",loops)
    uv.data.foreach_set("uv",(uvs[loops]*[1,-1]+[0,1]).astype("f").ravel())
    data.normals_split_custom_set_from_vertices(normals.tolist())
    groups={n:obj.vertex_groups.new(name=n) for n in ("Root",*PIVOTS[role])}
    fixed=[]
    i=0
    for begin,(name,p,_,_,tri) in zip(starts,parts,strict=True):
        m=bpy.data.materials.new(name)
        data.materials.append(m)
        for t in range(i,i+len(tri)):
            data.polygons[t].material_index=len(data.materials)-1
            data.polygons[t].use_smooth=True
        i+=len(tri)
        channels=blend(role,name,p)
        sum_w=sum(channels.values())
        if np.max(sum_w)>1.00001:
            raise ValueError(f"{role} overlapping weights")
        for bone,weights in {**channels,"Root":1.-sum_w}.items():
            for j in np.flatnonzero(weights>0):
                groups[bone].add([int(begin+j)],float(weights[j]),"REPLACE")
        fixed.extend(begin+np.flatnonzero(sum_w==0))
    obj.parent=arm
    mod=obj.modifiers.new("Stationary activity","ARMATURE")
    mod.object=arm
    return obj,source,np.asarray(fixed,dtype=int)


def verify_motion(role,obj,ref,fixed):
    scene=bpy.context.scene
    deps=bpy.context.evaluated_depsgraph_get()
    maximum=0.
    fixed_error=0.
    data=np.empty(ref.size,dtype=np.float32)
    for frame in range(scene.frame_start,scene.frame_end+1):
        scene.frame_set(frame)
        obj.evaluated_get(deps).data.vertices.foreach_get("co",data)
        distance=np.linalg.norm(data.reshape(-1,3)-ref,axis=1)*100
        maximum=max(maximum,float(distance.max()))
        fixed_error=max(fixed_error,float(distance[fixed].max()))
        if frame in (1,scene.frame_end) and distance.max()>.005:
            raise ValueError(f"{role} loop endpoints")
    if fixed_error>.005 or not .9<maximum<6.5:
        raise ValueError((role,maximum,fixed_error))
    scene.frame_set(1)
    return dict(max_moved_cm=maximum,max_fixed_cm=fixed_error,stationary_vertices=len(fixed),frames=scene.frame_end)


def run():
    pieces,record=split()
    record["roles"]={}
    for role,parts in pieces.items():
        bpy.ops.wm.read_factory_settings(use_empty=True)
        arm=rig(role)
        obj,points,fixed=mesh(role,parts,arm)
        animate(arm,role)
        check=verify_motion(role,obj,points,fixed)
        bpy.ops.object.select_all(action="DESELECT")
        arm.select_set(True)
        obj.select_set(True)
        bpy.context.view_layer.objects.active=arm
        path=OUT/(role+".fbx")
        if path.exists():
            raise FileExistsError(path)
        # Local Blender coordinates are (right, uphill, up). The UE importer
        # and actor yaw are independently validated against the source bounds.
        bpy.ops.export_scene.fbx(filepath=str(path),use_selection=True,object_types={"ARMATURE","MESH"},
                                 axis_forward="-Y",axis_up="Z",add_leaf_bones=False,bake_anim=True,
                                 bake_anim_use_all_actions=False,bake_anim_use_nla_strips=False,
                                 bake_anim_simplify_factor=0.)
        game=points[:,[1,0,2]]*100
        record["roles"][role]=dict(check,bounds_cm=[game.min(0).tolist(),game.max(0).tolist()],
                                    triangle_count=len(obj.data.polygons),seconds=LOOP[role],sha=digest(path),
                                    bones=list(PIVOTS[role]),slots=[name for name,*_ in parts])
    write("Geometry.json",record)
    print("DC031 offline geometry",record,flush=True)

if __name__=="__main__":
    run()
