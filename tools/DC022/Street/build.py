"""Offline. Run with Blender 5.3's bundled Python and -B from this folder."""
from collections import defaultdict
from hashlib import sha256
import json
from pathlib import Path
import sys

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]/"DC015/Scene"))
from portable import StaticGLB, Workshop
import bindings
import courses


class Mesh:
    def __init__(self):
        self.parts = defaultdict(list)

    def add(self, name, p, n, uv, faces):
        self.parts[name].append((p,n,uv,faces))

    def write(self, name):
        glb = StaticGLB(None, None)
        doc = glb.doc
        doc["asset"]["generator"] = "DC022 Street"
        doc["nodes"][0]["name"] = doc["meshes"][0]["name"] = name
        del doc["images"], doc["textures"]
        xyz = []
        total = 0
        for i, (key, batches) in enumerate(self.parts.items()):
            offsets = np.cumsum([0]+[len(batch[0]) for batch in batches])
            p,n,uv = (np.vstack(group) for group in list(zip(*batches))[:3])
            tri = np.vstack([b[3].astype(np.int64)+start for b,start in zip(batches, offsets)])
            xyz.append(p)
            # UE centimetres -> glTF metres. Recheck winding on the serialized mesh.
            pos = (p[:,[1,2,0]]*[.01,.01,-.01]).astype("<f4")
            nor = (n[:,[1,2,0]]*[1.,1.,-1.]).astype("<f4")
            a,b,c = pos[tri].transpose(1,0,2)
            dot = (np.cross(b-a,c-a)*nor[tri].sum(1)).sum(1)
            # Tiny folded page corners can collapse after conversion to absolute float32.
            if key == "Paper" and (dot==0).any():
                print("Culled collapsed page triangles", (dot==0).sum())
                tri, dot = tri[dot!=0], dot[dot!=0]
            if not np.isfinite(dot).all() or (dot==0).any() or not np.isfinite(uv).all():
                raise ValueError(f"{key} invalid triangles {(dot==0).sum()}")
            if not np.allclose(np.linalg.norm(nor,axis=1),1,atol=.002):
                raise ValueError(key)
            if name == "Innes":
                tri[dot<0] = tri[dot<0,::-1]
            glb.material(key,(.12+.016*i,.08,.05),.55)
            attrs = dict(POSITION=glb.accessor(pos,"VEC3",True),
                         NORMAL=glb.accessor(nor,"VEC3"),
                         TEXCOORD_0=glb.accessor(uv.astype("<f4"),"VEC2"))
            indices = glb.accessor(tri.astype("<u4").ravel(),"SCALAR")
            glb.parts.append(dict(attributes=attrs, indices=indices, material=i, mode=4))
            total += len(tri)
        points = np.vstack(xyz)
        bounds = np.r_[points.min(0),points.max(0)].round(3).tolist()
        if name == "Innes":
            assert -500 < bounds[0] < bounds[3] < 578 and -425 < bounds[1] < bounds[4] < -390
        path = HERE/(name+".glb")
        glb.write(path)
        return dict(bounds=bounds, slots=list(self.parts), triangles=total,
                    sha256=sha256(path.read_bytes()).hexdigest())


def verify_road():
    base = Workshop(courses.SOURCE)
    road = Workshop(HERE/"RainSetts.glb")
    protected = 0
    for i, part in base.parts.items():
        old, new = part["attributes"],road.parts[i]["attributes"]
        p = base.array(old["POSITION"],3)
        q = road.array(new["POSITION"],3)[:len(p)]
        keep = courses.protected(p[:,[2,0,1]]*[-100.,100.,100.])
        assert np.array_equal(p[keep],q[keep])
        assert np.array_equal(base.array(old["NORMAL"],3)[keep],road.array(new["NORMAL"],3)[:len(p)][keep])
        assert np.array_equal(base.array(old["TEXCOORD_0"],2),road.array(new["TEXCOORD_0"],2)[:len(p)])
        tri = base.array(part["indices"],1)
        assert np.array_equal(tri, road.array(road.parts[i]["indices"],1)[:len(tri)])
        protected += int(keep.sum())
    return protected


if __name__ == "__main__":
    report = {}
    for name, builder in (("RainSetts",courses),("Innes",bindings)):
        mesh = Mesh()
        report[name] = {**builder.build(mesh), **mesh.write(name)}
        print(name, report[name])
    report["RainSetts"]["protected_vertices"] = verify_road()
    with (HERE/"street.json").open("x", encoding="utf-8") as file:
        json.dump(report, file, indent=2)
