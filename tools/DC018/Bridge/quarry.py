"""Original solid masonry and metalwork. Coordinates are right, uphill, up in metres."""
from math import cos, sin, tau
from random import Random

import bmesh
import bpy
from mathutils import Vector


PALETTE = {
    "Stone_Smoke": (.19, .174, .149),
    "Stone_Ochre": (.31, .257, .19),
    "Stone_Soot": (.115, .108, .104),
    "Stone_Silver": (.274, .261, .232),
    "Stone_Damp": (.102, .11, .078),
    "Stone_Key": (.361, .32, .249),
    "Coping_Drip": (.25, .237, .184),
    "Coping_Tread": (.201, .19, .168),
    "Iron_Forged": (.044, .042, .037),
    "Iron_Oxide": (.129, .066, .035),
    "Glass_Amber": (1., .57, .197),
}
TILE = 3.8


class Quarry:
    def __init__(self):
        self.rng = Random(18042026)
        self.vertices, self.faces, self.slots, self.shifts = [], [], [], []
        self.blocks = 0

    def stone(self, damp=False):
        choices = ["Stone_Smoke"] * 4 + ["Stone_Ochre", "Stone_Silver", "Stone_Soot"]
        if damp:
            choices.extend(["Stone_Damp"] * 3)
        return self.rng.choice(choices)

    def solid(self, name, a, b, bevel=0):
        """Close the profile, then cut back the edges within the original volume."""
        bm = bmesh.new()
        try:
            low, high = [[bm.verts.new(p) for p in ring] for ring in (a, b)]
            bm.faces.new(low[::-1])
            bm.faces.new(high)
            for i in range(len(low)):
                bm.faces.new([low[i-1], low[i], high[i], high[i-1]])
            bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
            if bevel:
                # Vary arris wear per block. A single cut reads at the camera distance.
                bmesh.ops.bevel(bm, geom=list(bm.edges) + list(bm.verts),
                                offset=bevel*self.rng.uniform(.65, 1.15),
                                segments=1, affect='EDGES', clamp_overlap=True)
            bmesh.ops.triangulate(bm, faces=list(bm.faces))
            bm.normal_update()
            bm.verts.index_update()
            if not all(e.is_contiguous for e in bm.edges) or bm.calc_volume(signed=True) <= 0:
                raise ValueError(f"Open or reversed solid {name} at {a[0]}")
            base = len(self.vertices)
            self.vertices.extend(tuple(v.co) for v in bm.verts)
            shift = (self.rng.random(), self.rng.random())
            slot = list(PALETTE).index(name)
            for f in bm.faces:
                if f.calc_area() < 1e-10:
                    raise ValueError(f"Collapsed face in {name} at {a[0]}")
                self.faces.append(tuple(base + v.index for v in f.verts))
                self.slots.append(slot)
                self.shifts.append(shift)
            self.blocks += 1
        finally:
            bm.free()

    def prism(self, name, profile, front, rear, bevel=.014):
        self.solid(name, [(x, front, z) for x, z in profile],
                   [(x, rear, z) for x, z in profile], bevel)

    def block(self, name, left, right, front, rear, bottom, top, bevel=.014):
        self.prism(name, [(left, bottom), (right, bottom), (right, top), (left, top)],
                   front, rear, bevel)

    def rod(self, name, start, end, radius, tip=None, sides=10):
        axis = (Vector(end) - Vector(start)).normalized()
        u = axis.cross(Vector((0, 0, 1) if abs(axis.z) < .95 else (0, 1, 0))).normalized()
        v = axis.cross(u)
        circle = [u*cos(i*tau/sides) + v*sin(i*tau/sides) for i in range(sides)]
        self.solid(name, [Vector(start) + radius*p for p in circle],
                   [Vector(end) + (tip or radius)*p for p in circle])

    def mesh(self):
        data = bpy.data.meshes.new("BellCloseBridge")
        data.from_pydata(self.vertices, [], self.faces)
        if data.validate():
            raise ValueError("Blender had to repair the bridge")
        for name, colour in PALETTE.items():
            m = bpy.data.materials.new(name)
            m.use_nodes = True
            shader = m.node_tree.nodes.get("Principled BSDF")
            shader.inputs["Base Color"].default_value = (*colour, 1)
            shader.inputs["Metallic"].default_value = .73 if name.startswith("Iron") else 0
            shader.inputs["Roughness"].default_value = .38 if name.startswith(("Coping", "Iron")) else .68
            if name.startswith("Glass"):
                shader.inputs["Emission Color"].default_value = (1, .41, .083, 1)
                shader.inputs["Emission Strength"].default_value = 1.
            data.materials.append(m)
        data.polygons.foreach_set("material_index", self.slots)
        # Local orthonormal face frames preserve real distances on inclined stones
        # and the soffit. One random translation per stone avoids repeated stains.
        layer = data.uv_layers.new(name="StoneMetres", do_init=False)
        for face, (du, dv) in zip(data.polygons, self.shifts):
            n = face.normal
            up = Vector((0, 0, 1) if abs(n.z) < .98 else (0, 1, 0))
            u = up.cross(n).normalized()
            v = n.cross(u)
            for loop in face.loop_indices:
                p = data.vertices[data.loops[loop].vertex_index].co
                layer.uv[loop].vector = (p.dot(u)/TILE + du, p.dot(v)/TILE + dv)
        data.update()
        return data
