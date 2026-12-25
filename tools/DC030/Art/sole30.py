"""Return points from the fitted tread in bone-local UE centimetres."""
import numpy as np


def measure(parts,basis,info,baseline):
    body=np.asarray(baseline["body_to_actor"])
    result={}
    for part in parts:
        if part.name!="Stacked sole":
            continue
        side="r" if part.rest[:,0].mean()>0 else "l"
        foot,ball=(f"{n}_{side}" for n in ("foot","ball"))
        ring=np.c_[part.rest[:64],np.ones(64)]@basis.T
        front=np.asarray(info["rest"][ball])[:3,3]-np.asarray(info["rest"][foot])[:3,3]
        f=front[:2]/np.linalg.norm(front[:2])
        along=ring[:,:2]@f
        points={}
        for label,bone in (("rear_heel",foot),("forefoot",ball)):
            rank=np.argsort(along if label=="rear_heel" else -along)
            ids=[int(i) for i in rank if part.weights[i]=={bone:1.}][:7]
            if len(ids)<3:
                raise ValueError(f"Unstable {bone} contact")
            comp=np.asarray(info["rest"][bone])
            local=ring[ids]@np.linalg.inv(comp).T
            points[label]=dict(bone=bone,component_from_bone=comp.tolist(),
                               actor_from_bone=(body@comp).tolist(),
                               bone_local_cm=local[:,:3].tolist(),tread_width_samples=len(ids))
        result[side]=points
    if set(result)!={"l","r"}:
        raise ValueError("Both soles required")
    return dict(units="Unreal centimetres",space="column vectors, matrices stored in rows",
                pose="reference; samples selected against frame-zero flat tread",
                asset="/Game/DC030/Wardrobe/DanielWardrobe.DanielWardrobe",
                body_to_actor=body.tolist(),sides=result)
