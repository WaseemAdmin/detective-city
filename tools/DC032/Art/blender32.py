"""Generate one checked workshop shell, board assembly and fixed prop set."""
from pathlib import Path
import sys
import bpy
import numpy as np

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
TOOLS=HERE.parents[1]
sys.path[:0]=[str(HERE)]+[str(TOOLS/p) for p in ("DC015/Scene","DC024/Art","DC021/Shop","DC018/Bridge")]
from boards32 import floors
from inventory32 import fittings
from paths32 import GEOMETRY,digest,write
from trim32 import make


def export(name,q):
    obj=bpy.data.objects.new(name,q.mesh_for(name))
    bpy.context.collection.objects.link(obj)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active=obj
    bpy.context.view_layer.update()
    p=GEOMETRY/(name+".glb")
    if p.exists():
        raise FileExistsError(p)
    bpy.ops.export_scene.gltf(filepath=str(p),use_selection=True,export_format="GLB",
                              export_yup=True,export_animations=False,export_texcoords=True,
                              export_normals=True,export_materials="EXPORT")
    corners=[[220+100*b,1040+100*a,2+100*c] for a,b,c in obj.bound_box]
    bounds=[[f(axis) for axis in zip(*corners)] for f in (min,max)]
    obj.data.calc_loop_triangles()
    report=dict(sha=digest(p),bounds=bounds,slots=[m.name for m in obj.data.materials],
                triangles=len(obj.data.loop_triangles))
    xyz=np.array([v.co[:] for v in obj.data.vertices])*100
    if name=="WorkshopBoards" and (abs(xyz[:,2].max())>1e-4 or bounds[0][1]<539.99):
        raise ValueError(f"Incorrect flush floor {bounds}")
    if name=="WorkshopFittings":
        # Through the player's approach and guarded F cone, test all new vertices.
        x,y,z=xyz[:,1]+220,xyz[:,0]+1040,xyz[:,2]+2
        valid_shelf=(abs(x-220)>359)&(y>735)
        valid_bench=(x>470)&(x<530)&(y>599)&(y<641.5)&(z>=94.39)&(z<105)
        if not (valid_shelf|valid_bench).all():
            raise ValueError(f"Fittings escaped seated work zones at {np.sum(~(valid_shelf|valid_bench))} vertices")
    return report


def main():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    GEOMETRY.mkdir(parents=True)
    shell=make()
    q,boards=floors()
    floor=export("WorkshopBoards",q)
    floor["board_count"]=len(boards)
    fittings_report=export("WorkshopFittings",fittings())
    write("Geometry.json",dict(WorkshopShell=shell,WorkshopBoards=floor,WorkshopFittings=fittings_report))
    print("DC032 geometry verified",len(boards),shell["removed"],floor["bounds"],flush=True)

if __name__=="__main__":
    main()
