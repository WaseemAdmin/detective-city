"""Only the inherited Consignment actor changes. Coordinates are UE centimetres."""
import hashlib
import json
from math import cos,radians,sin,tan
from pathlib import Path
import struct

RATIO=.81
DX,DY=28.,-17.5
SHIFT=(DX,DY,.04*DX+.015*DY)
SOURCE=Path("C:/Hackathon/DC028/Stage/Saved/Art/Consignment.glb")
PIN="21a3d2269b7a4e1e3a57c4a70b33a6b250b9ea2b6c6d539b9d891e8d27ca75cb"


def vertices():
    data=SOURCE.read_bytes()
    if hashlib.sha256(data).hexdigest()!=PIN:
        raise ValueError(SOURCE)
    n=struct.unpack_from("<I",data,12)[0]
    doc=json.loads(data[20:20+n])
    for mesh in doc["meshes"]:
        for part in mesh["primitives"]:
            a=doc["accessors"][part["attributes"]["POSITION"]]
            v=doc["bufferViews"][a["bufferView"]]
            offset=28+n+v.get("byteOffset",0)+a.get("byteOffset",0)
            for i in range(a["count"]):
                x,y,z=struct.unpack_from("<fff",data,offset+i*v.get("byteStride",12))
                yield (-100*z,100*x,100*y)


def screen(points,eye,pitch):
    f=960/tan(radians(84.342018/2))
    c,s=cos(radians(pitch)),sin(radians(pitch))
    cols={}
    for x,y,z in points:
        dx,dz=x-eye[0],z-eye[2]
        depth=c*dx+s*dz
        u=round(960+f*(y-eye[1])/depth)
        v=round(540-f*(c*dz-s*dx)/depth)
        # Approximate the top outline by the nearest ten-pixel column.
        bucket=round(u/10)*10
        cols[bucket]=min(v,cols.get(bucket,1080))
    return dict(sorted(cols.items()))


def measure():
    pts=[tuple(RATIO*a+b for a,b in zip(pt,SHIFT)) for pt in vertices()]
    bounds=[[round(op(axis),4) for axis in zip(*pts)] for op in (min,max)]
    lo,hi=bounds
    if not (-102<lo[0]<hi[0]<120 and -276<lo[1]<hi[1]<-136):
        raise ValueError(bounds)
    eye=(-165-303*cos(radians(6)),7,118-7.305+303*sin(radians(6)))
    return dict(bounds=bounds,vertices=len(pts),scale=RATIO,offset=SHIFT,
                matched=screen(pts,(-465,85,113),-1.5),play=screen(pts,eye,-6))


if __name__=="__main__":
    print(measure())
