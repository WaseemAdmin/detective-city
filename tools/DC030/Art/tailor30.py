"""Author on the verified private MetaHuman reference and export only to the clone."""
import sys
import json
from pathlib import Path
import bpy
import numpy as np

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
TOOLS=HERE.parents[1]
sys.path[:0]=[str(HERE)]+[str(TOOLS/p) for p in ("DC023/Wardrobe/Correction","DC023/Wardrobe","DC023/Character")]
from paths30 import OUT,digest,write
from fit_daniel import verify_inputs,export,reimport,skeleton,INPUT
from bind import Reference,world
from measure_rest import load_reference
from correct import frame,body_surface,inspect
from front import draft,cut
from tailor import combine,soles
from seams import dress_armholes
from sling import fit_strap
from cloth import Workroom
from finishes import finishes,SURFACES
from pattern30 import cut_panels,ball_skin
from sew30 import weld
from sole30 import measure


def main():
    data=verify_inputs()
    baseline=json.loads((OUT/"Baseline.json").read_bytes())
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rig,(mesh,)=load_reference(INPUT/data["mesh"])
    ref=Reference(data,rig,mesh)
    info,pose,basis=frame(ref,data)
    if baseline["skeleton"]!=data["body"]["skeleton"] or baseline["bone_count"]!=len(info["rest"]):
        raise ValueError("Body rig mismatch")
    for bone,t in baseline["rest"].items():
        if np.max(np.abs(np.asarray(t)-np.asarray(info["rest"][bone])))>.001:
            raise ValueError("Foot reference drift")
    shop=Workroom(finishes())
    parts=cut_panels(ref,pose,shop,draft(ref,cut(data),shop))
    body=body_surface(ref,pose)
    seam_error=dress_armholes(parts,body)
    ball_skin(parts,pose,basis,info)
    floor=info["studio_floor_z"]-(info["studio_world"]@basis)[2,3]
    sole_errors=soles(parts,floor)
    strap=fit_strap(ref,shop,parts,pose)
    contacts=measure(parts,basis,info,baseline)
    quality=inspect(parts,body,"idle")
    sizes={i:part.obj["skin_vertices"] for i,part in enumerate(parts) if part.name=="Greatcoat sleeve"}
    target=combine(ref,parts)
    seam=weld(target.data,parts,sizes)
    target.data.calc_loop_triangles()
    if not target.data.uv_layers or any(t.area<1e-12 for t in target.data.loop_triangles):
        raise ValueError("Invalid exported triangles")
    path=OUT/"DanielWardrobe.fbx"
    if path.exists():
        raise FileExistsError(path)
    export(ref,target,path)
    report=reimport(path,skeleton(rig),world(target))
    if set(report["slots"])!=set(SURFACES):
        raise ValueError("Material slots")
    write("ShoeContact.json",contacts)
    write("Fit.json",dict(body=data["body"],source=data["rest_sha256"],fbx_sha=digest(path),
                          surfaces=SURFACES,sole_plane_cm=sole_errors,armhole_error_cm=seam_error,
                          seam=seam,sling=strap,idle_intersection_candidates=quality,**report))
    print("DC030 garment validated",report["vertices"],report["triangles"],digest(path),flush=True)

if __name__=="__main__":
    main()
