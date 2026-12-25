"""Blender correction. Preserve the seated cast, shop landing, vehicle and original UVs."""
from pathlib import Path
import sys
import json
import numpy as np
from math import atan

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from private28 import TOOLS,CASK,BASE,ART,MAP,sha,write

sys.path.extend(str(TOOLS/k) for k in ("DC015/Scene","DC025/Art"))
from remodel import rebuild
from model import kit


def stock(name,p,t):
    x,y,z=p.T
    drop=(y<-128)&(y>-288)&(x>16)&(x<120)&(z<100)
    if drop.any():
        assert name in {"Keep_Strap","Keep_Oak","Keep_Rivet","Keep_Deal","Keep_Paper","Keep_Ink"}
        assert np.all(drop[t].all(1)==drop[t].any(1))
    return t[~drop[t].all(1)]


def books(name,p,t):
    x,y,z=p.T
    if name not in ("Slot_Ivory","Slot_Walnut","Slot_Pine","Slot_Slate","Slot_Red"):
        return t
    # The first two 147 cm shelves are the only boxes reaching into the cask view.
    mask=(y>-471)&(y<-435)&(x>-87)&(x<216)&(z>72)&(z<249)
    discard=mask[t].all(1)
    if np.any(discard):
        assert np.all(mask[t].any(1)==discard)
        print(name,"shelf triangles",int(discard.sum()))
    return t[~discard]


def main():
    if not sha(MAP).startswith("9a7dbfbcf132"):
        raise ValueError(MAP)
    old=BASE/"Saved/Validated"
    original=json.loads((BASE/"Saved/Evidence/Manifest.json").read_bytes())
    for name in ("Freight","ShopRow"):
        src=old/(name+".glb")
        assert sha(src)==original[src.as_posix()]
    if (ART/"Correction.json").exists():
        raise FileExistsError("Already published")
    result={}
    for name,former,filter_fn in (("Haul","Freight",stock),("Library","ShopRow",books)):
        path=ART/(name+".glb")
        count=rebuild(old/(former+".glb"),path,filter_fn)
        result[name]=dict(sha=sha(path),triangles=count)
    placements=[]
    for x,y,k,yaw in ((-.619,-2.253,.887,-.17),(.122,-2.149,.984,1.66),(.807,-1.815,.824,2.77)):
        assert -1.02<x-.404*k and x+.404*k<1.20 and -2.76<y-.404*k and y+.404*k<-1.36
        placements.append((y,x,.04*x+.015*y,k,yaw,atan(.04)))
    result["Consignment"]=kit("Consignment",CASK/"wooden_barrels_01_2k.gltf","wooden_barrels_01_barrel01",
                               placements,{"wooden_barrels_01_barrel01":"Cask"})
    write(ART/"Correction.json",result)
    print(result)


main()
