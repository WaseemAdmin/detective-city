"""Fit the delivery and pedestrians to the uneven tops of the inherited setts."""
from hashlib import sha256
from pathlib import Path

import numpy as np
from mathutils.bvhtree import BVHTree

from portable import Workshop


ROOT = Path("C:/Hackathon/DC015")
GROUND = ROOT/"RainyCloseFrames/Courses.glb"
GRADE = np.array([.04,-.015])


def load(path,digest):
    if sha256(path.read_bytes()).hexdigest()!=digest:
        raise ValueError(f"Unverified input {path}")
    return Workshop(path)


def read(w,part):
    def vector(key):
        return w.array(part["attributes"][key],3)[:,[2,0,1]]*[-1.,1.,1.]
    return (vector("POSITION"),vector("NORMAL"),w.array(part["attributes"]["TEXCOORD_0"],2),
            w.array(part["indices"],1).reshape(-1,3))


def rotation(angle):
    c,s = np.cos(np.radians(angle)),np.sin(np.radians(angle))
    return np.array([[c,s],[-s,c]])


def horse(p):
    return np.column_stack(((p[:,:2]-[3.95,2.34]) @ rotation(15),p[:,2]-p[:,:2]@GRADE))


def lead(p):
    return np.column_stack(((p[:,:2]+[1.65,.47]) @ rotation(-7),p[:,2]+.07305))


def tree(points,tri):
    return BVHTree.FromPolygons(points.tolist(),tri.tolist(),all_triangles=True)


def road(path=GROUND,digest="1b18545813a08882995d88dd8ccd064f9b41182cedd80993801eaeaa24e19a9f"):
    w = load(path,digest)
    triangles = []
    for part in w.parts.values():
        p,_,_,f = read(w,part)
        mask = (p[:,0]>-2.2)&(p[:,0]<8.1)
        triangles.append(p[f[mask[f].any(1)]])
    t = np.concatenate(triangles)
    return tree(t.reshape(-1,3),np.arange(len(t)*3).reshape(-1,3))


def contacts(name,p):
    if name in ("Rivet","Clyde"):
        x,y,h = horse(p).T
        split = 2.5 if name=="Rivet" else 0
        for end in (-1,1):
            for side in (-1,1):
                yield f"{name}_{end}_{side}",(end*(x-split)>0)&(side*y>0),h
    elif name=="Hero_Coat":
        x,y,z = p.T
        for side in (-1,1):
            yield f"Daniel_{side}",side*(y+.47+.22*(x+1.65))>0,z-.04*x-.015*y
    elif name=="Tailored":
        # Split heels using the local axis of each of the three residents.
        x,y,z = p.T
        for label,region,centre,angle in (
                ("Resident",x<3,[1.28,4.075],20),
                ("Clerk",(x>3)&(x<6.75),[6.47,-1.483],31),
                ("Courier",x>6.75,[7.04,-1.171],31)):
            lateral = ((p[:,:2]-centre) @ rotation(-angle))[:,1]
            for side in (-1,1):
                yield f"{label}_{side}",region&(side*lateral>0),z-.04*x+np.where(y<0,-.015*y,0)


def clearance(name,p,surface):
    for key,region,h in contacts(name,p):
        # The resident is on the raised footway, the other feet are on stone.
        ids = np.where(region & (h<.035))[0]
        hits = []
        for i in ids:
            x,y,z = p[i]
            if y>3:
                hits.append(h[i])
            else:
                hit = surface.ray_cast((x,y,z+.08),(0,0,-1),.16)[0]
                if hit is not None:
                    hits.append(z-hit.z)
        if not hits:
            raise ValueError(f"No support under {key}")
        yield key,region,h,min(hits),len(hits)


def fit(name,p,n,surface,offsets):
    # Transfer the hoof and tyre corrections into the feathering and wooden
    # rims respectively. Keep the hub, knees and all horizontal anchors fixed.
    main = {"Oak":"Rivet","Mane":"Clyde"}.get(name,name)
    if main==name:
        for key,_,_,gap,_ in clearance(name,p,surface):
            offsets[key] = -.0008-gap
    for key,region,h in contacts(main,p):
        if abs(offsets[key])>.017:
            raise ValueError(f"{key} needs a new stance")
        t = np.clip((h-.035)/.19,0,1)
        amount = offsets[key]*region
        p[:,2] += amount*(1-t*t*(3-2*t))
        slope = -6*t*(1-t)*amount/.19
        n[:,2] /= 1+slope
        n[:,0] += .04*slope*n[:,2]
        n[:,1] -= .015*np.sign(p[:,1])*(p[:,1]<3)*slope*n[:,2]
