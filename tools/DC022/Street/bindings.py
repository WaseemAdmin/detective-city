"""Innes's freestanding second-hand shelves and a Poly Haven reference set."""
from collections import defaultdict
from hashlib import sha256
import json
from math import sin, cos, pi
from pathlib import Path
from random import Random

import numpy as np


SOURCE = Path("D:/Hackathon/Assets/DC022/Books")
STEM = "book_encyclopedia_set_01"
TINTS = ("Oxblood", "Calf", "Bottle", "Umber", "Indigo")


def original(path, expected):
    data = path.read_bytes()
    if sha256(data).hexdigest() != expected:
        raise ValueError(f"Unexpected book revision {path}")
    return data


class Shelf:
    def __init__(self):
        self.batches = defaultdict(list)

    def quad(self, key, vertices, rect=(12, 379, 293, 540)):
        a,b,c,d = rect
        uv = np.array(((a,d), (c,d), (c,b), (a,b)))/2048
        self.batches[key].append((vertices, uv))

    def block(self, key, x, y, z, w, d, h):
        v = [(x+u*w,y+t*d,z+r*h) for r in (0,1) for t in (0,1) for u in (0,1)]
        for ids in ((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)):
            self.quad(key, [v[i] for i in ids])

    def frame(self, x, width):
        # Thin backing intercepts the primary sightline to the block books.
        # The case ends at X575, before the first descending stair nosing.
        self.block("Walnut", x, -424.8, 63, width, 2, 182)
        for side in (x, x+width-3):
            floor = .04*side - .3
            self.block("Walnut", side, -424.8, floor, 3, 32, 246-floor)
        for j in range(5):
            base = 78 + j*41
            self.block("Walnut", x+3, -422.8, base-3.3, width-6, 30, 3.3)
            self.block("Trim", x, -392.8, base-2.7, width, .6, .58)
        self.block("Walnut", x, -424.8, 246, width, 33, 2.4)
        self.block("Walnut", x+3, -421, 57, width-6, 28, 17.7)

    def volume(self, rng, x, z, w, h):
        key = rng.choices(TINTS, (3, 4, 2, 4, 1))[0]
        d = min(24, h*rng.uniform(.56, .76))
        y = -394-rng.uniform(.15, 3.1)
        self.block("Leaves", x+.31, y-d, z+.35, w-.62, d-.37, h-.7)
        for side in (x, x+w-.31):
            self.block(key, side, y-d-.31, z, .31, d+.31, h)
        # Rounded spine, raised sewing supports, rubbed tips and gilt fillets.
        bands = [0,.32, h*.13,h*.13+.28, h*.66,h*.66+.34,h*.84,h*.84+.28,h-.32,h]
        extra = (0,.12,.1,.18,.12,.22,.11,.21,.15,0)
        tag = rng.choice(("Bottle","Oxblood","Umber"))
        start = rng.randint(8,157)
        for i, (low, high) in enumerate(zip(bands, bands[1:])):
            mat = tag if i == 5 else key
            if i in (0,8) and rng.random() < .58:
                mat = "Rub"
            if i in (2,4,6) and rng.random() < .86:
                mat = "Gilt"
            for j in range(5):
                def point(k, level, lip):
                    return x+w*k/5, y-.53+(.85+lip)*sin(k*pi/5), z+level
                self.quad(mat, [point(j,low,extra[i]),point(j+1,low,extra[i]),
                                point(j+1,high,extra[i+1]),point(j,high,extra[i+1])],
                          (start+18*j, 390, start+18*(j+1), 546))
        if rng.random() < .68:
            # A small lozenge keeps the bindings legible at grazing angles.
            a, b = x+w/2, z+h*.75
            self.quad("Gilt", [(a-w*.14,y+.56,b),(a,y+.56,b-1.08),
                                (a+w*.14,y+.56,b),(a,y+.56,b+1.08)])

    def flush(self, out):
        for key, batch in self.batches.items():
            faces, uv = map(np.array, zip(*batch))
            normal = np.cross(faces[:,2]-faces[:,0], faces[:,1]-faces[:,0])
            normal /= np.linalg.norm(normal, axis=1, keepdims=True)
            indices = np.arange(len(faces))[:,None]*4 + [0,1,2,0,2,3]
            out.add(key, faces.reshape(-1,3), normal.repeat(4, axis=0),
                    uv.reshape(-1,2), indices.reshape(-1,3))


def reference_set(out, start, base):
    """Translate the 20 real volumes separately, retaining the worn gilt UVs."""
    doc = json.loads(original(SOURCE/(STEM+"_2k.gltf"),
                              "6c8c76560ca8e3c28516c0831545db903111bea069ce569579c2848a2e781bed"))
    blob = original(SOURCE/(STEM+".bin"),
                    "bbc726698b6e40ab5537b73e082f7bb4db97b9e6f978f52cdaf763dddc85d9ba")

    def read(index, width):
        a = doc["accessors"][index]
        view = doc["bufferViews"][a["bufferView"]]
        dtype = {5123:"<u2",5126:"<f4",5125:"<u4"}[a["componentType"]]
        return np.frombuffer(blob, dtype, a["count"]*width,
                             view.get("byteOffset",0)+a.get("byteOffset",0)).reshape(-1,width)

    x = start
    for i, mesh in enumerate(doc["meshes"]):
        cover = read(mesh["primitives"][0]["attributes"]["POSITION"],3)
        x -= 125*cover[:,0].min()
        for part in mesh["primitives"]:
            attr = part["attributes"]
            p = read(attr["POSITION"],3)[:, [0,2,1]]*125.
            p += (x, -395+.5*sin(i), base)
            n = read(attr["NORMAL"],3)[:, [0,2,1]]
            out.add(("Edition","Paper")[part["material"]], p, n,
                    read(attr["TEXCOORD_0"],2), read(part["indices"],1).reshape(-1,3))
        x += .19+125*cover[:,0].max()
    return x


def build(out):
    rng = Random(18901110)
    shelf = Shelf()
    books = 0
    for x in (-65, 95, 255, 415):
        shelf.frame(x, 160)
        for j in range(4):
            base = 78 + 41*j
            left = x + 3.6
            if x == 255 and j == 1:
                left = reference_set(out, left, base) + 1
            while left < x+151:
                width = rng.uniform(3.2, 7.9)
                if left+width > x+156:
                    break
                shelf.volume(rng, left, base, width, rng.uniform(21, 36.8))
                left += width + rng.uniform(.14,.49)
                books += 1
    shelf.flush(out)
    return dict(bound=books, encyclopedia=20, licence="CC0", creator="John Malcolm",
                source="https://polyhaven.com/a/book_encyclopedia_set_01")
