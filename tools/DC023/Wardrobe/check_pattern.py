"""Blender background test. Garment-only grading fixtures, never a body or fit."""
import json
from pathlib import Path
import sys

import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from cloth import Workroom
from finishes import finishes, SURFACES
from jackets import Jacket
from outfit import trousers, boots, bowler, satchel
from pattern import Measures


def construct(m):
    room = Workroom(finishes())
    for layer in ("Shirt","Waistcoat","Greatcoat"):
        Jacket(room,m,layer).make()
    trousers(room,m)
    boots(room,m)
    bowler(room,m)
    satchel(room,m)
    return room.parts


def inspect_part(obj):
    mesh = obj.data
    assert obj.matrix_world.is_identity
    p = np.array([tuple(v.co) for v in mesh.vertices])
    assert np.isfinite(p).all()
    assert mesh.uv_layers.active and all(np.isfinite(tuple(v.vector)).all() for v in mesh.uv_layers.active.uv)
    tri = np.array([tuple(t.vertices) for t in mesh.loop_triangles])
    a,b,c = p[tri].transpose(1,0,2)
    area = np.linalg.norm(np.cross(b-a,c-a),axis=1)
    if area.min()<1e-12:
        raise ValueError(f"{obj.name} has collapsed faces")
    if "skin_vertices" in obj:
        k = obj["skin_vertices"]
        thickness = np.linalg.norm(p[k:]-p[:k],axis=1)*1000
        assert np.allclose(thickness,obj["thickness_mm"],atol=.001),obj.name
    bvh = BVHTree.FromPolygons(p.tolist(),tri.tolist(),all_triangles=True)
    cuts = [(i,j) for i,j in bvh.overlap(bvh) if i<j and set(tri[i]).isdisjoint(tri[j])]
    if cuts:
        print("Self crossings",obj.name,len(cuts),p[tri[cuts[0][0]]].mean(0).round(4))
    return len(tri),len(cuts)


def centreline(name):
    part = bpy.data.objects[name]
    points = np.array([v.co[:] for v in part.data.vertices])*100
    k = part["skin_vertices"]
    return (points[:k]+points[k:])/2


def verify_pattern(m):
    # Compare independently generated sleeve and panel seam points after offset.
    for garment in ("Greatcoat","Shirt"):
        for suffix in ("",".001"):
            sleeve = centreline(garment+" sleeve"+suffix)
            panel = centreline(garment+" panel"+suffix)
            distances = np.linalg.norm(sleeve[:44,None]-panel,axis=2)
            assert distances.min(axis=1).max()<.001
    back = centreline("Greatcoat panel")
    other = centreline("Greatcoat panel.001")
    vent = other[0,0]-back[0,0]
    assert vent>4 and back[0,2]<m.inseam*.63
    assert centreline("High waistband")[:,2].max()>m.belt
    assert centreline("Waistcoat panel")[:,2].min()<m.belt-5
    band = centreline("Steam shaped crown")[:64]
    circumference = np.linalg.norm(np.roll(band,1,axis=0)-band,axis=1).sum()
    assert abs(circumference-m.head-1.6)<.05
    print("Vent cm",round(vent,3),"crown band cm",round(circumference,3))


def test(m):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    objects = construct(m)
    bpy.context.view_layer.update()
    assert {ob.data.materials[0].name for ob in objects}==set(SURFACES)
    counts = [inspect_part(ob) for ob in objects]
    strap = bpy.data.objects["Right shoulder sling"]
    p = np.array([tuple(a.co) for a in strap.data.vertices])
    top = p[p[:,2]>p[:,2].max()-.012]
    assert top[:,0].min()>0 and p[0,0]<0 and p[strap["skin_vertices"]-1,0]<0
    assert len([ob for ob in objects if "armscye" in ob.name])==6
    assert len([ob for ob in objects if ob.name.startswith("Stacked sole")])==2
    verify_pattern(m)
    stats = dict(parts=len(objects),thick_shells=sum("skin_vertices" in ob for ob in objects),
                 triangles=sum(x for x,_ in counts),crossings=sum(y for _,y in counts))
    print(json.dumps(stats))
    return stats


if __name__=="__main__":
    # Deliberately different drafting inputs exercise grading, with no person.
    def fixture(series):
        return Measures.take(dict(zip(Measures.__annotations__,series),units="cm"))
    checks = [test(fixture(series)) for series in
              ((168,92,76,94,42,37,59,76,55,25),(187,108,95,111,49,43,66,88,61,29))]
    assert not any(c["crossings"] for c in checks)
    print("PASS construction only. Body, rig, fit and UE untested.")
