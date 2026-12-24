"""Cut the built street at source, keeping material slots, UVs and each untouched triangle."""
from pathlib import Path
import numpy as np
from portable import Workshop, StaticGLB

TOOLS=Path(__file__).resolve().parents[2]


def street(name, xyz, tri):
    x,y,z=xyz.T
    drop=np.zeros(len(tri),bool)
    # Omit the full backing box, display backlight and sealed leaf including its sign.
    if name=="Slot_Walnut":
        back=(y>=579.9)&(x>=-100.1)&(x<=700.1)&(z<376)
        drop |= back[tri].all(1)
    if name=="Slot_Warm_Pane":
        drop |= ((y>565)&(y<580)&(x>160)&(x<650))[tri].all(1)
    if name=="Slot_Flag":
        drop |= ((x>=-16.1)&(x<=116.1)&(y>486))[tri].all(1)
    elif name not in ("Slot_Joint","Slot_Lintel","Slot_Ashlar"):
        # Retain fascia and clock. Trim both jambs back to the wider clear opening.
        door=(x>=-16.1)&(x<=116.1)&(y>=490)&(y<579)&(z<=316)
        drop |= door[tri].all(1)
        near=(x>=-25)&(x<=125)&(y>462)&(y<=581)&(z<350)
        x[near&(x<0)]=-26
        x[near&(x>100)]=126
        if name=="Slot_Pine":
            y[(abs(y-580)<.01)&(x>=-101)&(x<=171)]=540
        if name in ("Slot_Pine","Slot_Walnut"):
            y[(x>=169)&(x<650)&(y>545)&(y<577)&(z<102)]=545
    # Return of the adjoining tenement intersects the lower party wall.
    if name=="Slot_Ashlar":
        cut=(abs(x+100)<.01)&(y>=499.9)&(z<365)
        x[cut]=-196
    if name in ("Slot_Joint","Slot_Flag","Slot_Lintel"):
        k=np.clip((y-438)/42,0,1)*np.clip((165-abs(x-50))/64,0,1)
        z+=k*(2-.04*x)
        if name=="Slot_Lintel":
            curb=(y>=299.95)&(y<319)&(abs(x-50)<255)&(z<20)
            z[curb]-=np.clip(318-y[curb],0,18)*.25
    return tri[~drop]


def verge(name, xyz, tri):
    x,y,z=xyz.T
    x[(x>121)&(x<125.1)&(y>469)&(z<245)]=125.3
    barrel=(x<-60)&(x>-131)&(y>329)&(y<400)&(z<84)
    x[barrel]-=145
    z[barrel]-=5.8
    # The crossing uses the continuous bevel below the decorative curb caps.
    cap=(y>299)&(y<319)&(z<45)&(x<280)&(x>-180)
    return tri[~cap[tri].all(1)]


def market(name, xyz, tri):
    x,y,z=xyz.T
    person=(x<210)&(y>340)
    if (person[tri].any(1)!=person[tri].all(1)).any():
        raise ValueError("Unseparated resident")
    x[person]+=206
    z[person]+=8.24
    return tri


def rebuild(src, dest, edit):
    data=Workshop(src)
    out=StaticGLB(None,None)
    out.doc["materials"]=data.doc["materials"]
    out.doc["nodes"][0]["name"]=out.doc["meshes"][0]["name"]=dest.stem
    count=0
    for part in data.doc["meshes"][0]["primitives"]:
        idx=part["material"]
        name=data.doc["materials"][idx]["name"]
        attrs=part["attributes"]
        raw=data.array(attrs["POSITION"],3)
        xyz=raw[:,[2,0,1]]*[-100.,100.,100.]
        tri=edit(name,xyz,data.array(part["indices"],1).reshape(-1,3))
        if not len(tri):
            continue
        vertices,ids=np.unique(tri.ravel(),return_inverse=True)
        pos=(xyz[vertices][:,[1,2,0]]*[.01,.01,-.01]).astype("<f4")
        indices=ids.reshape(-1,3)
        a,b,c=pos[indices].transpose(1,0,2)
        indices=indices[np.linalg.norm(np.cross(b-a,c-a),axis=1)>1.e-11]
        nor=data.array(attrs["NORMAL"],3)[vertices]
        uv=data.array(attrs["TEXCOORD_0"],2)[vertices]
        spec=dict(POSITION=out.accessor(pos,"VEC3",True),NORMAL=out.accessor(nor,"VEC3"),
                  TEXCOORD_0=out.accessor(uv,"VEC2"))
        out.parts.append(dict(attributes=spec,indices=out.accessor(indices.ravel().astype("<u4"),"SCALAR"),material=idx))
        count+=len(indices)
        t=xyz[vertices][indices]
        hit=((t.max(axis=1)>[-24.9,470,5])&(t.min(axis=1)<[124.9,690,240])).all(axis=1)
        if hit.any():
            print("DC025 check",name,hit.sum(),t[hit].min(axis=(0,1)),t[hit].max(axis=(0,1)))
    out.write(dest)
    return count


SOURCES={"PassageStreet":(Path("C:/Hackathon/DC015/BellCloseFrames/StairStreet.glb"),street),
         "PassageVerge":(TOOLS/"DC020/Frontage/HeroFront.glb",verge),
         "PassageMarket":(TOOLS/"DC022/Cast/RainTeam.glb",market)}
