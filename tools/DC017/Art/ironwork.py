"""Gas brackets, belfry and display details, in UE centimetres."""
from math import cos, sin, tau, hypot

import unreal as ue


class Fittings:
    def __init__(self, actors, materials):
        self.actors = actors
        self.materials = materials
        self.shapes = {k: ue.EditorAssetLibrary.load_asset("/Engine/BasicShapes/" + k)
                       for k in ("Cube", "Sphere", "Cylinder", "Cone")}
        self.count = 0

    def add(self, finish, centre, size, shape="Cube", pitch=0, roll=0):
        actor = self.actors.spawn_actor_from_object(
            self.shapes[shape], ue.Vector(*centre), ue.Rotator(pitch=pitch, roll=roll))
        actor.set_actor_scale3d(ue.Vector(*(v/100 for v in size)))
        actor.get_component_by_class(ue.StaticMeshComponent).set_material(0, self.materials[finish])
        actor.set_actor_label(f"Close_{finish}_{self.count}")
        self.count += 1

    def lantern(self, x, y):
        h = 298 + x*.04
        side = 1 if y > 0 else -1
        self.add("Iron", (x, y+side*16, h+38), (5, 65, 5))
        self.add("Brass", (x, y, h+28), (6, 6, 22), "Cylinder")
        self.add("Iron", (x, y, h+17), (41, 41, 22), "Cone")
        self.add("Warm_Lamp", (x, y, h-4), (23, 23, 29))
        self.add("Iron", (x, y, h-20), (30, 30, 5))
        self.add("Brass", (x, y, h-25), (11, 11, 9), "Sphere")
        for u in (-12, 12):
            for v in (-12, 12):
                self.add("Iron", (x+u, y+v, h-4), (2, 2, 31))

    def belfry(self):
        # Remove the inner shutter, its slats and centre post only on this level.
        covers = []
        for actor in self.actors.get_all_level_actors():
            if not actor.get_actor_label().startswith("UpperClose_"):
                continue
            p = actor.get_actor_location()
            if 6255 <= p.x <= 6425 and 2240 < p.z < 2450 and abs(p.y + 638) < 1:
                covers.append(actor)
        if not covers:
            raise RuntimeError("Missing belfry")
        self.actors.destroy_actors(covers)
        for z, width, height in ((2428, 24, 50), (2400, 68, 34), (2362, 84, 55),
                                 (2323, 106, 28), (2303, 129, 16)):
            self.add("Iron", (6330, -638, z), (width, width, height), "Cylinder")
        self.add("Brass", (6330, -638, 2297), (134, 134, 7), "Cylinder")
        self.add("Iron", (6330, -638, 2281), (26, 26, 43), "Sphere")
        for y in (-806, -470):
            self.add("Stone", (6275, y, 2465), (46, 46, 142))
            self.add("Slate", (6275, y, 2590), (65, 65, 150), "Cone")
            self.add("Brass", (6275, y, 2674), (21, 21, 28), "Sphere")

    def dial(self):
        # Upright Roman numerals inside the brass minute chapter ring.
        h = 293.08
        for i, roman in enumerate(("XII", "I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI")):
            angle = i * tau/12
            z = h + cos(angle)*21.6
            y = 395 + sin(angle)*21.6
            widths = [1.32 if c == "I" else 3.65 for c in roman]
            cursor = y - sum(widths)/2
            for letter, width in zip(roman, widths):
                middle = cursor + width/2
                if letter == "I":
                    self.add("Ink", (139.32, middle, z), (.35, .72, 4.77))
                else:
                    for sign in (-1, 1):
                        spacing = sign*.71 if letter == "V" else 0
                        self.add("Ink", (139.32, middle+spacing, z), (.35, .66, 5.12),
                                 roll=sign*(17 if letter == "V" else 29))
                cursor += width
        for y in (379, 395, 440):
            self.add("Brass", (152, y, h+55), (11, 11, 11), "Sphere")
        for i in range(19):
            a, b = tau*i/19, tau*(i+1)/19
            u, v = 12*cos(a), 12*sin(a)
            p, q = 12*cos(b), 12*sin(b)
            self.add("Iron", (152, 421+(u+p)/2, h+68+(v+q)/2),
                     (2.1, 2.1, hypot(p-u, q-v)+.23), roll=-360*(i+.5)/19)

    def shop(self):
        for x in (194, 435, 580):
            self.add("Oak", (x, 526, 255), (3, 3, 37), "Cylinder")
            self.add("Brass", (x, 526, 234), (22, 22, 16), "Cone")
            self.add("Wick", (x, 526, 219), (12, 12, 19), "Sphere")
            self.add("Brass", (x, 526, 208), (17, 17, 5), "Cylinder")
        for i in range(4):
            x = 228.75 + 117.5*i
            for h in (47, 93):
                self.add("Oak", (x, 498, h), (104, 7, 5))
            for dx in (-51, 51):
                self.add("Oak", (x+dx, 498, 70), (4.5, 7, 46))
            self.add("Verdigris", (x, 498, 70), (96, 5, 38))
            self.add("Brass", (x, 493, 70), (9, 3, 9), "Sphere")
            for dx in (-35, 0, 35):
                self.add("Brass", (x+dx, 496, 258), (2, 8, 28))
        for x in (-30, 143, 672):
            for h in (44, 49, 279, 285):
                self.add("Brass", (x, 488, h), (35, 5, 2))

    def build(self):
        self.belfry()
        self.dial()
        self.shop()
        for x, y in ((-930, -458), (-164, -461), (436, -390), (1075, 463),
                     (1685, -485), (2250, 485), (3060, -485)):
            self.lantern(x, y)
        ue.log(f"RainyClose added {self.count} fittings")
