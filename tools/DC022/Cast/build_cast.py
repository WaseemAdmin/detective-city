"""Blender 5.3 -b --factory-startup --disable-autoexec --python-exit-code 1 -P tools/DC022/Cast/build_cast.py"""
from hashlib import sha256
import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

import numpy as np

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
TOOLS = HERE.parents[1]
sys.path[:0] = [str(HERE),str(TOOLS/"DC015/Scene"),str(TOOLS/"DC018/Bridge")]
from contacts import clearance, fit, horse, load, read, road, rotation, tree, GRADE
from portable import StaticGLB, Workshop
from quarry import PALETTE, Quarry
from tailor import cut_coat, cut_residents, tailoring
from saddler import saddle


INPUTS = {
    "RainTeam":("Life/WatchMarket","ca63defecf94b8ead89b9e187fdc7b9e29b94fc8fe895fd3c744dc7d02195cd5"),
    "RainLead":("Hero/WatchDetective","0e4b274b1d5be089192ddf7fcb2145d1bffa2d6b29d59f4d09bff74398c9ca14"),
}
FINISH = {
    "Wool":((.037,.04,.05),.79,0),"Welt":((.093,.079,.062),.54,0),
    "Horn":((.046,.029,.019),.26,.12),"Hide":((.074,.028,.012),.39,0),
    "Hame":((.061,.055,.047),.26,.7),"Stud":((.61,.327,.09),.31,.68),
}


def append(glb,key,p,n,uv,f):
    n /= np.linalg.norm(n,axis=1)[:,None]
    glb.add(key,p[:,[1,0,2]],n[:,[1,0,2]],uv,f)


def fittings(glb,q,team):
    # BMesh solids use local longitudinal, lateral, vertical axes.
    p = np.array(q.vertices)
    if team:
        p[:,:2] = p[:,:2]@rotation(-15)+[3.95,2.34]
        p[:,2] += p[:,:2]@GRADE
    else:
        p[:,:2] = p[:,:2]@rotation(7)-[1.65,.47]
        p[:,2] -= .07305
    if np.max(abs(p[:,1]))>3:
        raise ValueError("Detail crosses kerb")
    for slot in sorted(set(q.slots)):
        name = list(PALETTE)[slot]
        key = "RC22_"+name
        glb.material(key,*FINISH[name])
        triangles = p[np.array(q.faces)[np.array(q.slots)==slot]]
        a,b,c = triangles.transpose(1,0,2)
        n = np.cross(b-a,c-a)
        flat = triangles.reshape(-1,3)
        uv = np.tile([[0,0],[1,0],[0,1]],(len(a),1))
        append(glb,key,flat,n.repeat(3,0),uv,np.arange(len(flat)).reshape(-1,3))


def adapt(name,source,surface,out):
    q = Quarry()
    glb = StaticGLB(source,lambda *_:None)
    glb.doc["asset"]["generator"] = "DC022 Blender cast from DC020"
    glb.doc["nodes"][0]["name"] = glb.doc["meshes"][0]["name"] = name
    # Rebind exact instance materials in UE. Do not copy any texture packs.
    for key in ("images","textures"):
        del glb.doc[key]
    for mat in source.doc["materials"]:
        glb.material("Keep_"+mat["name"],(.3,.3,.3),.6)
    parts = source.doc["meshes"][0]["primitives"]
    data = [read(source,a) for a in parts]
    offsets = {}
    if name=="RainTeam":
        for i in (0,6,9,7,8):
            part = parts[i]
            mat = source.doc["materials"][part["material"]]["name"]
            fit(mat,*data[i][:2],surface,offsets)
        data[0] = cut_residents(*data[0])
        saddle(q,tree(horse(data[9][0]),data[9][3]))
    else:
        data[1],back = cut_coat(*data[1])
        tailoring(q,back)
    for part,batch in zip(parts,data):
        key = glb.doc["materials"][part["material"]]["name"]
        append(glb,key,*batch)
    fittings(glb,q,name=="RainTeam")
    glb.write(out)
    return {k:round(v*1000,3) for k,v in offsets.items()}


def verify(path,src,surface):
    w = Workshop(path)
    assert w.doc["nodes"]==[dict(name=path.stem,mesh=0)]
    clouds,distances = [],{}
    for i,part in enumerate(w.doc["meshes"][0]["primitives"]):
        p,n,uv,f = read(w,part)
        clouds.append(p)
        a,b,c = p[f].transpose(1,0,2)
        assert ((np.cross(b-a,c-a)*n[f].sum(1)).sum(1)<0).all()
        assert np.allclose(np.linalg.norm(n,axis=1),1,atol=.001)
        mat = w.doc["materials"][part["material"]]["name"]
        if mat.startswith("Keep_"):
            old = src.doc["meshes"][0]["primitives"][i]
            assert old["material"]==part["material"]
            before,_,tex,faces = read(src,old)
            assert np.array_equal(tex,uv[:len(tex)])
            if (path.stem=="RainTeam" and i not in (0,6,7,8,9)) or mat in ("Keep_Hero_Skin","Keep_Hero_Contact"):
                assert np.array_equal(p,before)
                # The inherited neighbours atlas contains one reversed triangle.
                if mat=="Keep_Neighbours":
                    assert np.array_equal(np.sort(faces,axis=1),np.sort(f,axis=1))
                else:
                    assert np.array_equal(faces,f)
            if path.stem=="RainTeam" and i>11:
                continue
            for key,_,_,gap,count in clearance(mat[5:],p,surface):
                if abs(gap+.0008)>.0001 or count<8:
                    raise ValueError((key,gap,count))
                distances[key]=round(gap*1000,3)
    assert len(distances)==(14 if path.stem=="RainTeam" else 2)
    p = np.vstack(clouds)
    bounds = (np.r_[p.min(0),p.max(0)]*100).round(3).tolist()
    count = sum(w.doc["accessors"][a["indices"]]["count"]//3 for a in w.doc["meshes"][0]["primitives"])
    return dict(bounds_cm=bounds,contact_mm=distances,triangles=count,
                sha256=sha256(path.read_bytes()).hexdigest())


def build():
    PALETTE.update({name:spec[0] for name,spec in FINISH.items()})
    surface = road()
    report = {}
    files = [key+".glb" for key in INPUTS]+["cast.json"]
    if any((HERE/key).exists() for key in files):
        raise FileExistsError("Use a fresh destination")
    with TemporaryDirectory(dir=HERE) as tmp:
        for name,(file,digest) in INPUTS.items():
            src = load(TOOLS/"DC020"/(file+".glb"),digest)
            path = Path(tmp)/(name+".glb")
            delta = adapt(name,src,surface,path)
            report[name] = dict(source=file,source_sha256=digest,delta_mm=delta,**verify(path,src,surface))
        text = json.dumps(report,indent=2,allow_nan=False)
        print(text)
        (Path(tmp)/"cast.json").write_text(text+"\n",encoding="utf-8")
        for key in files:
            (Path(tmp)/key).rename(HERE/key)


if __name__=="__main__":
    build()
