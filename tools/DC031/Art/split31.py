"""Separate verified horse and resident primitives from the actual Haul export."""
from pathlib import Path
import numpy as np
from portable import Workshop,StaticGLB
from paths31 import OUT,digest

SRC=Path("C:/Hackathon/DC028/Stage/Saved/Art/Haul.glb")
PIN="a5c92004804fb57edc5379025433806b832952270b6c7521f6cbd7d20af3cc86"
HORSE={"Keep_Clyde","Keep_Mane"}
PEOPLE={"Keep_Tailored","Keep_Neighbours","Keep_Letter"}

def split():
    if digest(SRC)!=PIN:
        raise ValueError("Haul provenance")
    scan=Workshop(SRC)
    rest=StaticGLB(scan,lambda *_:None)
    rest.doc["nodes"][0]["name"]=rest.doc["meshes"][0]["name"]="ParkedCart"
    pieces={"Horse":[],"Residents":[]}
    count=0
    for part in scan.parts.values():
        name=scan.doc["materials"][part["material"]]["name"]
        attr=part["attributes"]
        p,n=[scan.array(attr[k],3)[:,[0,2,1]]*[1,-1,1] for k in ("POSITION","NORMAL")]
        uv=scan.array(attr["TEXCOORD_0"],2)
        faces=scan.array(part["indices"],1).reshape(-1,3)
        role="Horse" if name in HORSE else "Residents" if name in PEOPLE else None
        if role:
            pieces[role].append((name,p,n,uv,faces))
        else:
            rest.material(name,(.31,.27,.25),.65)
            # Copy serialized attributes so wheels, reins, UVs and vertex normals stay exact.
            idx=len(rest.doc["materials"])-1
            rest.parts.append(dict(attributes=dict(POSITION=rest.accessor(scan.array(attr["POSITION"],3),"VEC3",True),
                                                   NORMAL=rest.accessor(scan.array(attr["NORMAL"],3),"VEC3"),
                                                   TEXCOORD_0=rest.accessor(uv,"VEC2")),
                                   indices=rest.accessor(faces.ravel().astype("<u4"),"SCALAR"),material=idx))
            count+=len(faces)
    path=OUT/"ParkedCart.glb"
    if path.exists():
        raise FileExistsError(path)
    rest.write(path)
    return pieces,dict(input=PIN,cart_sha=digest(path),cart_triangles=count)
