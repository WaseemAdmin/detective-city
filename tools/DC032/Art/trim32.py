"""Preserve original shell facets and remove only the authored floor and repetitive tins."""
import numpy as np
from portable import Workshop,StaticGLB
from paths32 import ROOM,ROOM_SHA,GEOMETRY,digest


def whole(points,mask,faces):
    """Select closed geometric islands even across duplicated UV and normal seams."""
    _,index=np.unique(np.rint(points*1_000_000).astype(np.int32),axis=0,return_inverse=True)
    roots=list(range(int(index.max())+1))

    def find(k):
        while roots[k]!=k:
            roots[k]=roots[roots[k]]
            k=roots[k]
        return k

    for a,b,c in index[faces]:
        r=find(a)
        roots[find(b)]=r
        roots[find(c)]=r
    labels=np.array([find(k) for k in index])
    selected=np.ones(len(roots),dtype=bool)
    selected[labels[~mask]]=False
    return selected[labels[faces[:,0]]]


def regions(name,points,faces):
    # Source is Blender (room depth from centre, lateral, height) in metres.
    x,y,z=points[:,1]*100,(points[:,0]+5)*100,points[:,2]*100
    floor=(y>=-.005)&(y<1000.005)&(z<.005)&(z>=-5.01)
    if name=="Wood_Oak":
        drop=whole(points,floor,faces)
        loft=whole(points,(z>=316.98)&(abs(x)<400.01)&(y>-10.01)&(y<1010.01),faces)
        return {name:faces[~drop & ~loft],"RoughJoist":faces[loft]},int(drop.sum())
    if name=="Iron_Forged":
        nails=(y>3)&(y<997)&(z<.005)&(z>-.15)
        drop=whole(points,nails,faces)
        return {name:faces[~drop]},int(drop.sum())
    if name in ("Baize","Brass_Worn","Porcelain"):
        doors=(abs(x)>=366.)&(abs(x)<=394.)
        tins=np.zeros(len(points),dtype=bool)
        for h in (151,211,274):
            tins |= (z>=h+2.499)&(z<=h+33.501)
        tins &= doors & (y>=229.) & (y<=816.)
        cut=whole(points,tins,faces)
        return {name:faces[~cut]},int(cut.sum())
    return {name:faces},0


def make():
    if digest(ROOM)!=ROOM_SHA:
        raise ValueError("Measured source shell changed")
    old=Workshop(ROOM)
    model=StaticGLB(old,lambda *_:None)
    model.doc["nodes"][0]["name"]=model.doc["meshes"][0]["name"]="WorkshopShell"
    removed={}
    retained=0
    for part in old.parts.values():
        key=old.doc["materials"][part["material"]]["name"]
        p,n,t=[old.array(part["attributes"][k],s) for k,s in (("POSITION",3),("NORMAL",3),("TEXCOORD_0",2))]
        faces=old.array(part["indices"],1).reshape(-1,3)
        cuts,count=regions(key,p[:,[0,2,1]]*[1,-1,1],faces)
        if count:
            removed[key]=count
        for name,f in cuts.items():
            if not len(f):
                continue
            idx=len(model.doc["materials"])
            model.material(name,(.32,.24,.18),.67)
            ids,compact=np.unique(f,return_inverse=True)
            model.parts.append(dict(attributes=dict(POSITION=model.accessor(p[ids],"VEC3",True),
                                                    NORMAL=model.accessor(n[ids],"VEC3"),
                                                    TEXCOORD_0=model.accessor(t[ids],"VEC2")),
                                    indices=model.accessor(compact.ravel().astype("<u4"),"SCALAR"),material=idx))
            retained+=len(f)
    if removed.get("Wood_Oak",0)<500 or removed.get("Baize",0)<100:
        raise ValueError(f"Shell trim incomplete {removed}")
    out=GEOMETRY/"WorkshopShell.glb"
    if out.exists():
        raise FileExistsError(out)
    model.write(out)
    return dict(sha=digest(out),removed=removed,retained_triangles=retained,source=ROOM_SHA)
