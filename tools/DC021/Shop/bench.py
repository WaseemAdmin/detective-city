"""Original Clockmaker Court parts in metres (right, uphill, up)."""
from math import cos, sin, tau

import bpy
from mathutils import Vector

from quarry import Quarry, PALETTE


OAK, RED, EDGE = "Wood_Oak", "Wood_Claret", "Wood_Faded"
GOLD, DARK, BRIGHT = "Brass_Worn", "Iron_Forged", "Brass_Bright"
GLASS, LIGHT = "Glass_Clear", "Glow_Mantle"
COLOURS = {OAK:(.11,.042,.018), RED:(.14,.026,.016), EDGE:(.32,.132,.048),
           GOLD:(.47,.207,.04), DARK:(.032,.024,.021), BRIGHT:(.86,.51,.14),
           GLASS:(.69,.86,.98), LIGHT:(1,.55,.16)}


def material(name):
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    inputs = m.node_tree.nodes.get("Principled BSDF").inputs
    inputs["Base Color"].default_value = (*COLOURS[name],1)
    inputs["Metallic"].default_value = .79 if name in (GOLD,BRIGHT,DARK) else 0
    inputs["Roughness"].default_value = {GLASS:.115,BRIGHT:.21,GOLD:.32}.get(name,.48)
    if name == GLASS:
        m.surface_render_method = 'BLENDED'
        inputs["Alpha"].default_value = .09
    if name == LIGHT:
        inputs["Emission Color"].default_value = (1,.45,.095,1)
        inputs["Emission Strength"].default_value = 5
    return m


class Bench(Quarry):
    """Reuse the closed-solid builder. Track the long axis before bevel cuts."""
    def __init__(self):
        super().__init__()
        self.axes = []

    def solid(self, name, a, b, bevel=0):
        start = len(self.faces)
        dims = [max(v)-min(v) for v in zip(*(a+b))]
        axis = max(range(3),key=dims.__getitem__)
        super().solid(name,a,b,bevel)
        self.axes.extend([axis]*(len(self.faces)-start))

    def board(self, mat, r,s,z, depth,width,height, cut=.003):
        self.block(mat,r-depth/2,r+depth/2,s-width/2,s+width/2,z-height/2,z+height/2,cut)

    def band(self, mat, r,s,h, inner,outer, depth, count=48):
        def corner(i,d,x):
            a = tau*i/count
            return (x,s+d*cos(a),h+d*sin(a))
        for i in range(count):
            def face(x):
                return [corner(i,inner,x),corner(i,outer,x),
                        corner(i+1,outer,x),corner(i+1,inner,x)]
            self.solid(mat,face(r),face(r+depth))

    def mesh_for(self, name):
        data = bpy.data.meshes.new(name)
        data.from_pydata(self.vertices,[],self.faces)
        if data.validate():
            raise ValueError(f"Unexpected Blender repair in {name}")
        used = sorted(set(self.slots))
        for idx in used:
            data.materials.append(material(list(PALETTE)[idx]))
        data.polygons.foreach_set("material_index",[used.index(i) for i in self.slots])
        uv = data.uv_layers.new(name="Metres",do_init=False)
        basis = [Vector(v) for v in ((1,0,0),(0,1,0),(0,0,1))]
        for face,axis,(du,dv) in zip(data.polygons,self.axes,self.shifts):
            # U follows the board, including bevels. Rotate on end grain.
            n = face.normal
            along = basis[axis]
            if abs(n.dot(along))>.999:
                along = basis[(axis+1)%3]
            v = n.cross(along).normalized()
            u = v.cross(n)
            for idx in face.loop_indices:
                p = data.vertices[data.loops[idx].vertex_index].co
                uv.uv[idx].vector = p.dot(u)+du,p.dot(v)+dv
        data.update()
        return data
