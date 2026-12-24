"""Verify the assembled front against frozen street meshes and the DC020 lens."""
from hashlib import sha256
from math import cos, radians, sin, tan
from pathlib import Path

import numpy as np

from check_frontage import INPUTS, TOOLS, fittings, geometry, tree


FRONT = TOOLS/"DC019/Frontage/Frontage.glb"
MAP = Path("C:/Hackathon/DC015/Unreal/Content/GaslightClose.umap")
CAMERA = np.array([.85,-4.65,1.13])


def project(points):
    r,s,z = (points-CAMERA).T
    a = radians(-1.5)
    k = (540/tan(radians(27)))/(s*cos(a)+z*sin(a))
    return np.column_stack((960+r*k,540-(z*cos(a)-s*sin(a))*k))


def envelopes(t):
    # Inherited UE actor fittings outside the source GLBs, in street metres.
    fittings(t)
    def clear(r,s,z,dr,ds,dz):
        hits = ((t.min(axis=1)<[r+dr,s+ds,z+dz]) &
                (t.max(axis=1)>[r-dr,s-ds,z-dz])).all(axis=1)
        if hits.any():
            raise ValueError(f"Fitting collision {(r,s,z)} {t[hits][0]}")

    for i in range(4):
        s = 2.2875+i*1.175
        clear(4.98,s,.70,.035,.533,.255)
        clear(4.93,s,.70,.015,.045,.045)
        clear(4.96,s,2.58,.04,.36,.14)
    for s in (1.43,6.72):
        for z in (.44,.49,2.79,2.85):
            clear(4.88,s,z,.025,.175,.01)
    clear(4.21,1.52,3.6108,.134,.012,.134)
    clear(5.645,4.05,1.872,.026,2.345,.85)
    clear(4.83,13.39,3.2,.19,1.545,3.20)
    clear(-4.83,13.39,3.2,.19,1.545,3.20)


def intersections(t, fresh):
    inputs = {**INPUTS, FRONT:"e72d506f97d72bb88e6ed535418773ca291fcb51ab9491fc26f81e1355f2d1e5"}
    low,high = t.min((0,1)),t.max((0,1))
    failures = 0
    blockers = []
    for path, digest in inputs.items():
        if sha256(path.read_bytes()).hexdigest()!=digest:
            raise ValueError(f"Changed input {path}")
        old, labels = geometry(path)
        # A camera-to-surface ray can only hit geometry inside this box.
        use = ((old.min(1)<=np.maximum(high,CAMERA)) &
               (old.max(1)>=np.minimum(low,CAMERA))).all(1)
        blockers.append(old[use])
        mask = ((old.min(1)<=high) & (old.max(1)>=low)).all(1)
        old, labels = old[mask], labels[mask]
        pairs = np.asarray(fresh.overlap(tree(old)),dtype=int)
        print(path.name,len(old),"candidates",len(pairs),"intersections")
        if len(pairs):
            for name in set(labels[pairs[:,1]]):
                points = t[pairs[labels[pairs[:,1]]==name,0]].mean(axis=1)
                print(name,len(points),points.min(0),points.max(0))
            failures += len(pairs)
    if failures:
        raise ValueError(f"{failures} surface intersections")
    return tree(np.concatenate(blockers))


def visibility(t, fresh, inherited):
    # Sample triangle centres, including occlusion by our own geometry.
    points = t.mean(1)
    r,s,h = points.T
    for label,mask in (("Bracket",(h>3.25)&(r>0)),("Window",r>4.7),("Stair",r<0),
                       ("Barrel",(s<0)&(r>3.25)),("Curb",(r>3)&(r<3.2))):
        samples = points[mask]
        uv = project(samples)
        visible = []
        for pixel,p in zip(uv,samples):
            if not (0<pixel[0]<1920 and 0<pixel[1]<1080):
                continue
            d = p-CAMERA
            reach = float(np.linalg.norm(d))-.0001
            if all(b.ray_cast(CAMERA,d,reach)[0] is None for b in (fresh,inherited)):
                visible.append(pixel)
        assert visible,label
        print(label,len(visible),"visible samples",np.min(visible,0).round(),np.max(visible,0).round())


def verify(path):
    assert sha256(MAP.read_bytes()).hexdigest()=="1a228574260692afff03fb78cfbfcdec849859231ccace33c8b9f12952394c2e"
    t,slots = geometry(path,True)
    assert np.isfinite(t).all() and (np.abs(t[:,:,0])>3.).all()
    assert (t[:,:,0].min(axis=1)*t[:,:,0].max(axis=1)>0).all()
    fresh = tree(t)
    inherited = intersections(t,fresh)
    envelopes(t)
    for target in [(-6.38,63.3,22.595),(3.95,1.39,2.931),(5.45,.50,1.42),
                   (0,11.8,5.36),(-.47,-1.65,1.68),(-4.01,11.80,4.88),
                   (5.15,2.22,1.602),(5.198,3.28,1.665),(5.15,3.96,1.602),(5.15,5.47,1.602)]:
        d = np.array(target)-CAMERA
        assert fresh.ray_cast(CAMERA,d,float(np.linalg.norm(d)))[0] is None,target
    visibility(t,fresh,inherited)
    xyz = t.reshape(-1,3)
    print("Bounds UE cm",xyz.min(0)[[1,0,2]]*100,xyz.max(0)[[1,0,2]]*100)
    print("PASS",len(t),"triangles",sorted(set(slots.tolist())),sha256(path.read_bytes()).hexdigest())
