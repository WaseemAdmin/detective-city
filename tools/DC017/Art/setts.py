"""Batch irregular stone courses into one static mesh, in street metres."""
from array import array
import json
from math import cos, sin, hypot
from random import Random
import struct


# Centres of individual stones in the licensed 2048px Cobblestone Floor 02
# scan. Crop *within* a face so its scanned joints never cross the real ones.
ORIGINS = ((226, 225), (462, 249), (916, 242), (1230, 245), (1732, 234),
           (343, 560), (673, 529), (1054, 516), (1577, 518), (1810, 490),
           (285, 915), (609, 881), (984, 871), (1596, 841), (1872, 867),
           (648, 1207), (1093, 1185), (1454, 1190), (1900, 1191),
           (230, 1463), (830, 1480), (1229, 1449), (1593, 1441), (1856, 1444))


class Batch:
    def __init__(self):
        self.pos = array("f")
        self.nor = array("f")
        self.uv = array("f")
        self.indices = array("I")

    def vertex(self, point, normal, uv):
        x, y, z = point
        u, v, w = normal
        length = hypot(u, v, w)
        self.pos.extend((x, z, -y))
        self.nor.extend((u/length, w/length, -v/length))
        self.uv.extend(uv)
        return len(self.pos)//3 - 1

    def stone(self, rng, r, s, a, b, grade, crossfall, lift):
        # A clipped rectangle with individually broken corners and a worn crown.
        l, m, n, k = (rng.uniform(.012, .032) for _ in range(4))
        outline = [(-a+l, -b), (0, -b), (a-m, -b), (a, -b+m), (a, b-n),
                   (a-n, b), (0, b), (-a+k, b), (-a, b-k), (-a, -b+l)]
        dx, dy = rng.uniform(-.026, .026), rng.uniform(-.035, .035)
        tex_x, tex_y = rng.choice(ORIGINS)
        tex_x += rng.uniform(-16, 16)
        tex_y += rng.uniform(-18, 18)
        warp = rng.uniform(-.003, .003)

        def corner(u, v, drop, edge):
            x = r + u
            y = s + v
            # Bend the course as a whole before adding individual corner wear.
            y += .022*sin(3.2*x + .84*y) + .008*sin(9*x + 1.7*y)
            h = .04*y - crossfall*abs(x) + grade + lift - drop + u*dx + v*dy
            normal = (u/a*edge - dx + (.015 if x > 0 else -.015),
                      v/b*edge - .04 - dy, 1)
            return self.vertex((x, y, h), normal,
                               ((tex_x + u/a*75)/2048, (tex_y - v/b*55)/2048))

        centre = corner(0, 0, -.002, 0)
        jitter = [(u + rng.uniform(-.003, .003), v + rng.uniform(-.003, .003),
                   rng.uniform(-.002, .002)) for u, v in outline]
        previous = []
        for inset, drop, edge in ((0, .027, 3.1), (.002, .011, .85), (.012, .002, .095)):
            ring = [corner(u*(1-inset/a), v*(1-inset/b), drop + noise + warp*u*v/(a*b), edge)
                    for u, v, noise in jitter]
            if previous:
                for i, j in enumerate(ring):
                    self.indices.extend((previous[i-1], previous[i], j, previous[i-1], j, ring[i-1]))
            previous = ring
        for i, j in enumerate(previous):
            self.indices.extend((previous[i-1], j, centre))


def courses():
    rng = Random(18901110)
    sets = {name: Batch() for name in ("Damp", "Rain", "Water", "Basalt")}
    start = -15.
    while start < 46:
        end = start + rng.uniform(.14, .213)
        if end > 45.9:
            end = 46.
        s = (start + end)/2
        offset = -3.
        while offset < 3:
            stop = offset + rng.uniform(.175, .38)
            if stop > 2.865:
                stop = 3.
            r = (stop + offset)/2
            patch = .5*sin(4*r + s) + .34*cos(2.6*s - r) + rng.uniform(-.43, .43)
            patch += .28 * (abs(r) > 2.45)
            name = "Water" if patch > .78 else "Rain" if patch > .01 else (
                "Basalt" if rng.random() < .37 else "Damp")
            # The upper close uses a flat cross section. Its bed is lowered in UE.
            slope = .015*min(1., max(0., (15.8-s)/.8))
            lift = rng.uniform(-.002, .005) + .0018*sin(s*3 + r*6)
            sets[name].stone(rng, r, s, (stop-offset)/2-.005, (end-start)/2-.005,
                             0., slope, lift)
            offset = stop
        start = end
    return sets


def write(path):
    views, accessors, parts, materials = [], [], [], []
    blob = bytearray()

    def add(data, channels, position=False):
        views.append(dict(buffer=0, byteLength=len(data)*4, byteOffset=len(blob)))
        blob.extend(data.tobytes())
        acc = dict(bufferView=len(views)-1, count=len(data)//channels,
                   componentType=5125 if channels == 1 else 5126,
                   type={1: "SCALAR", 2: "VEC2", 3: "VEC3"}[channels])
        if position:
            acc.update(min=[min(data[i::3]) for i in range(3)], max=[max(data[i::3]) for i in range(3)])
        accessors.append(acc)
        return len(accessors)-1

    count = 0
    for i, (name, batch) in enumerate(courses().items()):
        count += len(batch.pos)//93
        if max(batch.indices) >= len(batch.pos)//3 or len(batch.indices) % 150:
            raise RuntimeError(f"Incomplete stone batch {name}")
        attributes = dict(POSITION=add(batch.pos, 3, True), NORMAL=add(batch.nor, 3),
                          TEXCOORD_0=add(batch.uv, 2))
        materials.append(dict(name="Road_" + name, pbrMetallicRoughness=dict(
            baseColorFactor=[.2 + i*.04, .2, .2, 1], metallicFactor=0, roughnessFactor=.5)))
        parts.append(dict(attributes=attributes, indices=add(batch.indices, 1), material=i, mode=4))
    doc = dict(asset={"version": "2.0"}, scenes=[dict(nodes=[0])], scene=0,
               nodes=[dict(name="Courses", mesh=0)], meshes=[dict(name="Courses", primitives=parts)],
               buffers=[dict(byteLength=len(blob))], bufferViews=views, accessors=accessors, materials=materials)
    header = json.dumps(doc, allow_nan=False).encode()
    header += b" " * (-len(header) % 4)
    with path.open("xb") as file:
        file.write(struct.pack("<4sIII4s", b"glTF", 2, 28+len(header)+len(blob), len(header), b"JSON"))
        file.write(header)
        file.write(struct.pack("<I4s", len(blob), b"BIN\0"))
        file.write(blob)
    print(f"Rainy Close roadway: {count} setts")
