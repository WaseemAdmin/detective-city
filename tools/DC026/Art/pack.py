"""Blender correction pass in centimetres. Preserve the supported crown heights."""
import sys
import json
from pathlib import Path
import numpy as np

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from private_stage import TOOLS,ROOT,BASE,sha
sys.path.extend(str(TOOLS/k) for k in ("DC015/Scene","DC022/Street","DC025/Art"))
from courses import POOLS,protected,grade
from portable import StaticGLB,Workshop
from remodel import rebuild

DEST=ROOT/"Models/Packed"
stats={}


def pack(name,p,tri):
    n=len(p)-(89*len(POOLS) if name=="Road_Water" else 0)
    # Omit the old water triangles. Both old and newer pools occupied the same hollows.
    tri=tri[(tri<n).all(axis=1)]
    stones=p[:n].reshape(-1,31,3)
    x,y=stones[:,0,0],stones[:,0,1]
    near=(x>-485)&(x<965)&(np.abs(y)<286)
    keep=protected(p[:n]).reshape(-1,31).any(1)
    before=stones[keep].copy()
    selected=near & ~keep
    pieces=stones[selected]
    rings=pieces[:,1:].reshape(-1,3,10,3)
    shift=(rings[...,:2]-pieces[:,:1,None,:2])*np.array([.055,.084,.093])[None,:,None,None]
    old=grade(rings[...,0],rings[...,1])
    rings[...,:2]+=shift
    rings[...,2]+=grade(rings[...,0],rings[...,1])-old
    stones[selected]=pieces
    assert np.array_equal(stones[keep],before)
    stats[name]=dict(wider=int(selected.sum()),protected=int(keep.sum()))
    return tri


def gutter(name,p,tri):
    if name.startswith("Iron"):
        x,y,z=p.T
        mask=(abs(abs(y)-288)<11)&(z-.04*x<1.5)
        ids=mask & (name=="Iron_Oxide")
        # Bed the iron tray beneath the visible ribs and slope the ribs with the road.
        for center in (-209,-42,181,351):
            group=mask & (abs(x-center)<17)
            z[group]+=.04*(x[group]-center)-.67
        z[ids]-=1.28
        stats[name]=int(mask.sum())
    return tri


def trim(name,p,tri):
    if name=="Stone_Ochre":
        x,y,z=p.T
        cap=(y>299)&(y<319)&(x>-440)&(x<390)&(z-.04*x<5)
        stats["legacy_cap_faces"]=int(cap[tri].any(1).sum())
        return tri[~cap[tri].any(1)]
    return tri


def bedding(path):
    out=StaticGLB(None,lambda name,t:None)
    # StaticGLB expects Blender right/uphill/up. The survey is uphill/right/up.
    axes=[1,0,2] if "--align" in sys.argv else [0,1,2]
    out.doc["meshes"][0]["name"]=out.doc["nodes"][0]["name"]=path.stem
    out.material("PackedJoint",(.087,.079,.068),.63)
    out.material("Runnel",(.022,.032,.045),.092)
    # The bedding follows the sloped crown down to both side channels.
    x,y=np.meshgrid(np.linspace(-500,1000,151),np.linspace(-300,300,61))
    z=grade(x,y)-1.12-.13*np.sin(x*.48)*np.sin(y*.34)
    for a,b,w,h in POOLS:
        z-=np.maximum(0,1-((x-a)/w)**2-((y-b)/h)**2)*.82
    ids=np.arange(x.size).reshape(x.shape)[:-1,:-1].ravel()
    t=np.vstack([ids[:,None]+v for v in ([0,1,152],[0,152,151])])
    p=np.column_stack([v.ravel() for v in (x,y,z)])
    norm=np.column_stack((-np.full(x.size,.04),.015*np.sign(y.ravel()),np.ones(x.size)))
    norm/=np.linalg.norm(norm,axis=1)[:,None]
    out.add("PackedJoint",p[:,axes]*.01,norm[:,axes],p[:,[1,0]]*[1/240,-1/240],t)
    pts,faces=[],[]
    for k,(a,b,w,h) in enumerate(POOLS):
        level=grade(a,b)-.38
        n=len(pts)
        pts.append((a,b,level))
        for band in (.68,.94):
            for i in range(52):
                angle=2*np.pi*i/52
                r=band*(1+.07*np.cos(5*angle+k)+.065*np.sin(7*angle))
                u=a+w*r*np.cos(angle)
                v=b+h*r*np.sin(angle)
                pts.append((u,v,level if band<.8 else grade(u,v)-2.15))
        for i in range(52):
            u,v=n+1+i,n+1+(i+1)%52
            faces.extend(((n,v,u),(u,v,u+52),(v,v+52,u+52)))
    p=np.array(pts)
    out.add("Runnel",p[:,axes]*.01,np.tile((0.,0.,1.),(len(pts),1)),p[:,[1,0]]*[1/240,-1/240],faces)
    out.write(path)


def alignment():
    old=DEST/"StoneBed.glb"
    if not sha(old).startswith("9932b23094a9"):
        raise ValueError("Wrong input")
    path=DEST/"AlignedBed.glb"
    bedding(path)
    prior,current=Workshop(old),Workshop(path)
    bounds={}
    for i,part in current.parts.items():
        def values(data,key,width=3):
            entry=data.parts[i]
            index=entry["indices"] if key=="faces" else entry["attributes"][key]
            return data.array(index,width)
        for key in ("POSITION","NORMAL"):
            expected=values(prior,key)[:,[2,1,0]]*[-1.,1.,-1.]
            assert np.array_equal(expected,values(current,key))
        assert np.array_equal(values(prior,"TEXCOORD_0",2),values(current,"TEXCOORD_0",2))
        assert np.array_equal(values(prior,"faces",1).reshape(-1,3)[:,[0,2,1]],values(current,"faces",1).reshape(-1,3))
        p=values(current,"POSITION")[:,[2,0,1]]*[-100.,100.,100.]
        assert abs(p[:,1]).max()<=300 and p[:,0].min()>=-500 and p[:,0].max()<=1000
        if i==0:
            assert p[:,1].min()==-300 and p[:,1].max()==300
            assert np.all(p[:,2]-grade(*p[:,:2].T)<-.98)
        bounds[current.doc["materials"][i]["name"]]=[p.min(axis=0).tolist(),p.max(axis=0).tolist()]
    result=dict(source=sha(old),aligned=sha(path),bounds_cm=bounds)
    print(result)
    (DEST/"alignment.json").write_text(json.dumps(result,indent=2))


if "--align" in sys.argv:
    alignment()
else:
    DEST.mkdir()
    for name,source,change in (("TightSetts",ROOT/"Models/ScoredSetts.glb",pack),
                           ("FittedDrain",ROOT/"Models/CloseSteps.glb",gutter),
                           ("ClearVerge",BASE.parent/"Fitted/PassageVerge.glb",trim)):
        rebuild(source,DEST/(name+".glb"),change)
    bedding(DEST/"StoneBed.glb")
    stats["assets"]={p.stem:sha(p) for p in DEST.glob("*.glb")}
    (DEST/"result.json").write_text(json.dumps(stats,indent=2))
    print("DC026",stats)
