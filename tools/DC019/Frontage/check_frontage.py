"""Verify against the actual BellClose foreground geometry before publication."""
from hashlib import sha256
from pathlib import Path
import sys

from mathutils.bvhtree import BVHTree
import numpy as np

TOOLS = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(TOOLS/"DC015/Scene"), str(TOOLS/"DC018/Details")]
from portable import Workshop
from details import _sashes


INPUTS = {
    Path("C:/Hackathon/DC015/BellCloseFrames/StairStreet.glb"): "56ab90e89b87b3b110e9eedd54d4b57e42d5bb3ac92b7d2f3eacab85f8c3d4be",
    TOOLS/"DC017/Life/Delivery.glb": "deeb8f44195f6b1d0bd9e4e66e9ed785791d856aca603b5a8e4be65bf0f5f313",
    TOOLS/"DC018/Bridge/Bridge.glb": "550422d59bd129624693bd27366fd2e4f130519d7509498a628c38894a60b6a2",
}


def geometry(path, new=False):
    reader = Workshop(path)
    if new:
        assert reader.doc["nodes"][0].keys().isdisjoint({"translation","rotation","matrix","scale"})
        assert len(reader.doc["nodes"]) == 1
        assert all("uri" not in b for b in reader.doc["buffers"])
    batches, labels, densities = [], [], []
    for part in reader.doc["meshes"][0]["primitives"]:
        slot = reader.doc["materials"][part["material"]]["name"]
        idx = reader.array(part["indices"],1).reshape(-1,3)
        def attrib(key, width):
            return reader.array(part["attributes"][key],width).astype(float)[idx]
        xyz = attrib("POSITION",3)
        if new:
            assert slot.startswith(("Iron_", "Brass_", "Wood_", "Stone_"))
            assert part.get("mode",4) == 4
            n = attrib("NORMAL",3)
            a,b,c = xyz.transpose(1,0,2)
            assert np.allclose(np.linalg.norm(n,axis=2),1,atol=.001)
            assert (np.sum(np.cross(b-a,c-a)*n.sum(axis=1),axis=1)>0).all(),slot
            uv = attrib("TEXCOORD_0",2)
            length = np.linalg.norm(np.roll(xyz,1,1)-xyz,axis=2)
            tex = np.linalg.norm(np.roll(uv,1,1)-uv,axis=2)
            mask = length>.005
            densities.append(2048*tex[mask]/length[mask])
        batches.append(xyz[:,:,[0,2,1]]*[1,-1,1])
        labels.extend([slot]*len(idx))
    if new:
        density = np.concatenate(densities)
        assert np.allclose(density,2048/3.8,rtol=.005)
        print("UV 2K px/m",density.min(),density.max())
    return np.concatenate(batches),np.array(labels)


def tree(t):
    return BVHTree.FromPolygons(t.reshape(-1,3).tolist(),
                                np.arange(len(t)*3).reshape(-1,3).tolist(),all_triangles=True)


def check_old(t, fresh):
    failures = 0
    for path, digest in INPUTS.items():
        assert sha256(path.read_bytes()).hexdigest() == digest, path
        old, labels = geometry(path)
        # Cull whole triangles outside the new assembly's broad-phase footprint.
        use = (old[:,:,1].min(1)<10.3) & (old[:,:,1].max(1)>-8) & (np.abs(old[:,:,0]).max(1)>4)
        old,labels = old[use],labels[use]
        pairs = np.array(fresh.overlap(tree(old)),dtype=int)
        if len(pairs):
            for name in set(labels[pairs[:,1]]):
                points = t[pairs[labels[pairs[:,1]] == name,0]].mean(axis=1)
                print("Collision", path.name, name, len(points), points.min(0), points.max(0))
            failures += len(pairs)
        print(path.name,"checked",len(old),"candidate triangles")
    assert not failures, f"{failures} intersections with existing surfaces"


def fittings(t):
    # OBB tests for shutters and conservative envelopes for inherited gas fittings.
    def clear(centre, size, angle=0):
        x,y,z = centre
        p = t - np.array([y,x,z])/100
        c,s = np.cos(np.radians(angle)),np.sin(np.radians(angle))
        p = p @ np.array([[c,s,0],[-s,c,0],[0,0,1]])
        half = np.array(size)[[1,0,2]]/200
        inside = ((p.min(1)<half) & (p.max(1)>-half)).all(axis=1)
        assert not inside.any(), (centre,t[inside][0])
    for item in _sashes():
        if item.centre[0]<1200:
            clear(item.centre,item.size,item.yaw)
    for x,y in ((-164,-461),(436,-390),(1075,463)):
        clear((x,y,306+.04*x),(42,42,76))
    for x in (194,435,580):
        clear((x,526,239),(22,22,68))


def verify(path):
    t,slots = geometry(path,True)
    print("UE cm bounds",t.min((0,1))[[1,0,2]]*100,t.max((0,1))[[1,0,2]]*100)
    assert np.isfinite(t).all() and (np.abs(t[:,:,0])>4.30).all()
    assert (t[:,:,1]<10.3).all()
    fresh = tree(t)
    check_old(t,fresh)
    fittings(t)
    def sight(a,b):
        d = np.subtract(b,a)
        assert fresh.ray_cast(a,d,float(np.linalg.norm(d)))[0] is None,(a,b)
    sight((0,-2,1.54),(5.45,.5,1.42))
    sight((4.16235,1.9523,1.674),(3.8,.60,1.674))
    for x in np.linspace(-12.22,-6.22,61):
        for mark in ((-6.38,63.3,22.595),(3.95,1.52,2.9308),(0,11.8,5.36)):
            sight((.95,x,.04*x+1.62),mark)
    print("PASS",len(t),"triangles",len(set(slots)),"slots",sha256(path.read_bytes()).hexdigest())
