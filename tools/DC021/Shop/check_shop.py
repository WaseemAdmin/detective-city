"""Verify serialized DC021 geometry, sightlines and compatibility with WatchClose."""
from hashlib import sha256
from math import cos, radians, sin, tan
from pathlib import Path

import numpy as np

from check_frontage import INPUTS, TOOLS, Workshop, geometry, tree, fittings


MAP = Path("C:/Hackathon/DC015/Unreal/Content/WatchClose.umap")
CAMERA = np.array([.85,-4.65,1.13])
PRIOR = {
    next(iter(INPUTS)):next(iter(INPUTS.values())),
    TOOLS/"DC019/Frontage/Frontage.glb":"e72d506f97d72bb88e6ed535418773ca291fcb51ab9491fc26f81e1355f2d1e5",
    TOOLS/"DC020/Frontage/HeroFront.glb":"8ecb1d60ca04abb0d7f293ad2d3157cf940a9d7120b26f78e871748765a67322",
    TOOLS/"DC020/Life/WatchMarket.glb":"ca63defecf94b8ead89b9e187fdc7b9e29b94fc8fe895fd3c744dc7d02195cd5",
}


def check_mesh(path):
    reader = Workshop(path)
    node, = reader.doc["nodes"]
    assert node["mesh"]==0 and set(node).isdisjoint({"translation","rotation","matrix","scale"})
    assert "uri" not in reader.doc["buffers"][0]
    for part in reader.doc["meshes"][0]["primitives"]:
        assert part.get("mode",4)==4
        idx = reader.array(part["indices"],1).reshape(-1,3)
        def attrib(key,n):
            return reader.array(part["attributes"][key],n).astype(float)[idx]
        p,n,uv = attrib("POSITION",3),attrib("NORMAL",3),attrib("TEXCOORD_0",2)
        assert np.allclose(np.linalg.norm(n,axis=2),1,atol=.001)
        normal = np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
        assert ((n.sum(1)*normal).sum(1)>0).all()
        def lengths(a):
            return np.linalg.norm(np.roll(a,1,1)-a,axis=2)
        assert np.allclose(lengths(p),lengths(uv),atol=.000003,rtol=.001)
    t,slots = geometry(path)
    groups = {name.split("_")[0] for name in set(slots)}
    expected = {"Joinery":{"Wood","Brass","Iron"},"Display":{"Wood","Brass","Iron","Glass"},
                "Lantern":{"Iron","Glow","Brass","Glass"}}
    assert groups==expected[path.stem],groups
    low,high = t.min((0,1)),t.max((0,1))
    assert (low>[4.70,1.6,.4]).all() and (high<[5.619,6.5,2.73]).all()
    print(path.name,len(t),"triangles",sorted(set(slots.tolist())))
    print("UE cm",*(a[[1,0,2]].round(5)*100 for a in (low,high)),sha256(path.read_bytes()).hexdigest())
    return t,slots


def check_cabinet(t):
    fittings(t)
    # Inherited UE panels, pulls and transoms outside the street mesh.
    for i in range(4):
        x = 2.2875+i*1.175
        for r,z,w,d,h in ((4.98,.7,.533,.035,.255),(4.93,.7,.045,.015,.045),
                          (4.96,2.58,.36,.04,.14)):
            hit = ((t.min(1)<[r+d,x+w,z+h]) & (t.max(1)>[r-d,x-w,z-h])).all(1)
            assert not hit.any(),t[hit][0]


def visibility(parts,prior):
    # Glass is transparent in the material contract. Count first opaque hits.
    solid = {name:t[~np.char.startswith(slots,"Glass_")] for name,(t,slots) in parts.items()}
    fresh = tree(np.concatenate(list(solid.values())))
    old = tree(np.concatenate(prior))
    def clear(b,p):
        d = p-CAMERA
        return b.ray_cast(CAMERA,d,float(np.linalg.norm(d))-.0001)[0] is None
    for point in [(3.95,1.39,2.931),(5.45,.5,1.42),(-6.38,63.3,23.745),(0,11.8,5.36),
                  (4.85,3.8,3.44),(5.15,2.22,1.602),(5.198,3.28,1.665),
                  (5.15,3.96,1.602),(5.15,5.47,1.602)]:
        assert clear(fresh,np.array(point)),point
    a = radians(-1.5)
    for name,t in solid.items():
        hits = []
        for p in t.mean(1):
            if clear(fresh,p) and clear(old,p):
                r,s,h = p-CAMERA
                k = 540/tan(radians(27))/(s*cos(a)+h*sin(a))
                hits.append((960+r*k,540-(h*cos(a)-s*sin(a))*k))
        assert len(hits)>50,(name,len(hits))
        lo,hi = np.min(hits,0),np.max(hits,0)
        assert (lo>0).all() and (hi<[1920,1080]).all()
        print(name,len(hits),"visible centres",lo.round(),hi.round())


def verify(folder):
    assert sha256(MAP.read_bytes()).hexdigest()=="22dbf7c6b67beb3aefc2c72fe90949a23da6b0757a0fa7a1e4513e872ae60429"
    parts = {name:check_mesh(folder/(name+".glb")) for name in ("Joinery","Display","Lantern")}
    blockers,others = [],{}
    for path,digest in PRIOR.items():
        assert sha256(path.read_bytes()).hexdigest()==digest,path
        t,labels = geometry(path)
        use = ((t.max(1)>[.84,-4.66,.35]) & (t.min(1)<[5.62,6.5,2.74])).all(1)
        t,labels = t[use],labels[use]
        # DC020 Hero/hero.py masks both obsolete StairStreet stand-in slots.
        # The replacement Daniel is left of the frustum section tested here.
        hidden = ["Slot_Glass_Display","Slot_Daniel_Coat","Slot_Daniel_Skin"]
        blockers.append(t[~np.isin(labels,hidden)])
        others[path.name] = tree(t),labels
    failed = 0
    for name,(t,slots) in parts.items():
        check_cabinet(t)
        new = tree(t)
        for other,(b,labels) in others.items():
            pairs = np.asarray(new.overlap(b),dtype=int)
            if len(pairs):
                for label in set(labels[pairs[:,1]]):
                    idx = pairs[labels[pairs[:,1]]==label,0]
                    print(name,set(slots[idx].tolist()),other,label,len(idx),t[idx].min((0,1)),t[idx].max((0,1)))
                failed += len(pairs)
        others[name] = new,slots
    visibility(parts,blockers)
    assert not failed,f"{failed} surface contacts"
    print("PASS")
