"""Blender 5.3 background entry point. All dimensions in street metres."""
from pathlib import Path
import sys

import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1]/"DC018/Bridge")]
import quarry
from shop_display import fit_shop
from check_frontage import verify


# Use the existing bridge solid builder and its metric per-face UV projection.
# Palette changes are confined to this standalone Blender process.
quarry.PALETTE = {
    "Stone_Smoke": (.19, .174, .149), "Stone_Ochre": (.31, .257, .19),
    "Stone_Silver": (.274, .261, .232), "Stone_Damp": (.102, .11, .078),
    "Wood_Claret": (.164, .034, .022), "Wood_Faded": (.245, .075, .039),
    "Wood_Oak": (.12, .056, .025), "Wood_Verdigris": (.037, .103, .088),
    "Iron_Forged": (.044, .042, .037), "Iron_Oxide": (.129, .066, .035),
    "Brass_Worn": (.55, .28, .064), "Brass_Bright": (.90, .64, .25),
}

IRON, RUST, GOLD = "Iron_Forged", "Iron_Oxide", "Brass_Worn"


class Front:
    def __init__(self, q, side):
        self.q, self.sign = q, side

    def plate(self, mat, s, r, h, width, depth, height, bevel=.006):
        r *= self.sign
        self.q.block(mat, r-depth/2, r+depth/2, s-width/2, s+width/2,
                     h-height/2, h+height/2, bevel)

    def bar(self, mat, a, b, radius, tip=None, sides=8):
        self.q.rod(mat, (self.sign*a[0], *a[1:]), (self.sign*b[0], *b[1:]),
                   radius, tip, sides)

    def drain(self, s, top):
        # Swaged sockets, wall straps, rainwater hopper and angled outlet.
        foot = .04*s
        r = 4.562
        self.bar(IRON, (r,s,foot+.36), (r,s,top-.38), .073, sides=16)
        self.bar(IRON, (r,s,foot+.36), (4.412,s,foot+.19), .073, sides=16)
        self.bar(RUST, (4.427,s,foot+.207), (4.38,s,foot+.154), .091, sides=16)
        self.bar(IRON, (4.379,s,foot+.153), (4.377,s,foot+.151), .069, sides=16)
        for i in range(9):
            z = foot+.51+i*1.435
            if z > top-.6:
                break
            self.bar(RUST, (r,s,z), (r,s,z+.114), .08, .10, 14)
            self.bar(IRON, (r,s,z+.114), (r,s,z+.139), .104, sides=14)
            self.plate(IRON, s, 4.747, z+.04, .063, .224, .057)
            self.plate(RUST, s, 4.9, z+.04, .175, .081, .134)
            for d in (-.06,.06):
                self.bar(GOLD, (4.86,s+d,z+.04), (4.836,s+d,z+.04), .016, sides=6)
        self.bar(IRON, (r,s,top-.38), (r,s,top-.176), .075, .185)
        self.bar(RUST, (r,s,top-.176), (r,s,top-.14), .193)
        self.bar(IRON, (r,s,top-.14), (r,s,top), .176)
        self.plate(IRON, s, 4.785, top-.09, .16, .155, .12)

    def quoin(self, s, low, n):
        for i in range(n):
            h = low + i*.34
            mat = self.q.rng.choice(["Stone_Smoke","Stone_Ochre","Stone_Silver"])
            cap = .275 if -1.4<s<-1 else .316 if s>7 else .488
            width = cap * self.q.rng.uniform(.65,.76) if i%2 else cap
            depth = self.q.rng.uniform(.125,.167)
            self.plate(mat, s, 4.961-depth/2, h+.166, width, depth, .332, .021)

    def sash(self, s, h, timber, count):
        # Recessed layers read from both the long perspective and the door shot.
        for sign in (-1,1):
            self.plate(timber, s+sign*.689, 4.8, h, .112, .065, 1.854)
            self.plate("Wood_Faded", s+sign*.638, 4.758, h, .029, .042, 1.865)
            self.plate(timber, s, 4.811, h+sign*.889, 1.22, .051, .067)
        for i in range(count):
            x = s + .384*(i-(count-1)*.5)
            self.plate(timber, x, 4.795, h, .031, .026, 1.71, .003)
        self.plate(timber, s, 4.786, h, 1.234, .035, .068)
        self.plate("Stone_Silver", s, 4.71, h+1.026, 1.66, .162, .146, .017)
        for z, w, d in ((1.133,1.73,.178),(1.2,1.808,.222)):
            self.plate("Stone_Smoke",s,4.604,h+z,w,d,.065)
        if h < 2:
            for k in (-1,1):
                self.plate("Stone_Ochre", s+k*.701,4.682,h-1.174,.172,.11,.15,.014)

    def guard(self, s, h):
        # Cast-iron window basket with bowed balusters and brass terminal knobs.
        for dz in (.042,.425):
            self.bar(IRON,(4.44,s-.734,h+dz),(4.44,s+.734,h+dz),.022)
            for k in (-1,1):
                self.bar(IRON,(4.44,s+k*.724,h+dz),(4.762,s+k*.724,h+dz),.017)
        for i in range(-6,7):
            x = s+i*.12
            profile = [(4.44,.042),(4.39,.14),(4.404,.235),(4.44,.303),(4.44,.425)]
            for a,b in zip(profile,profile[1:]):
                self.bar(IRON,(a[0],x,h+a[1]),(b[0],x,h+b[1]),.011, sides=6)
            self.bar(GOLD if i%3==0 else RUST,(4.44,x,h+.298),(4.44,x,h+.35),.022)
            if abs(i)==6:
                self.bar(GOLD,(4.44,x,h+.446),(4.44,x,h+.515),.042,.009)

    def dado(self, s, timber):
        plan = [(self.sign*r,x) for r,x in ((4.76,s-.93),(4.96,s-.93),(4.96,s+.93),(4.76,s+.93))]
        self.q.solid("Stone_Damp",[(r,x,.04*x+.002) for r,x in plan],
                     [(r,x,.025) for r,x in plan],.012)
        self.plate(timber,s,4.89,.235,1.805,.141,.414,.01)
        for e in (-1,1):
            self.plate(timber,s+e*.409,4.8,.235,.745,.037,.302)
            self.plate("Wood_Faded",s,4.783,.235+e*.182,1.795,.071,.036)
        for d in (-.834,0,.834):
            self.plate("Wood_Oak",s+d,4.764,.235,.064,.071,.349)
        self.plate("Wood_Oak",s,4.831,.472,1.842,.245,.052)


def build():
    path = HERE/"Frontage.glb"
    temp = HERE/"Frontage.build.glb"
    if path.exists() or temp.exists():
        raise FileExistsError("Use a fresh destination")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    q = quarry.Quarry()
    right, left = Front(q,1), Front(q,-1)
    right.drain(-3.39,9.91)
    left.drain(-5.614,12.87)
    right.drain(9.71,10.48)
    for front, s in ((right,-5.62), (right,-1.23), (left,-1.26), (left,1.73),
                     (right,4.28), (right,7.415), (left,6.69)):
        if s < 0 and not (front is left and s > -2):
            front.quoin(s,.026,9)
        front.quoin(s,4.278,15)
    for front,s,h,colour,bars,basket in (
            (right,-2.274,1.60,"Wood_Claret",3,True),
            (right,-4.50,4.75,"Wood_Oak",2,True),
            (left,-6.726,1.60,"Wood_Oak",3,False),
            (left,.456,5.05,"Wood_Claret",2,False),
            (left,5.544,5.05,"Wood_Verdigris",3,True),
            (right,3.,5.05,"Wood_Claret",3,False),
            (right,-6.726,4.75,"Wood_Oak",3,True)):
        front.sash(s,h,colour,bars)
        if basket:
            front.guard(s,h-.9)
    for f,s,wood in ((right,-6.726,"Wood_Oak"),(right,-4.5,"Wood_Verdigris"),
                     (right,-2.274,"Wood_Claret"),(left,-6.726,"Wood_Oak")):
        f.dado(s,wood)
    fit_shop(q)
    data = q.mesh()
    data.name = "GaslightFrontage"
    for mat in data.materials:
        if mat.name.startswith("Brass"):
            bsdf = mat.node_tree.nodes.get("Principled BSDF")
            bsdf.inputs["Metallic"].default_value = .73
            bsdf.inputs["Roughness"].default_value = .29
    obj = bpy.data.objects.new("GaslightFrontage", data)
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    try:
        bpy.ops.export_scene.gltf(filepath=str(temp), use_selection=True, export_format="GLB",
                                  export_yup=True, export_animations=False, export_texcoords=True,
                                  export_normals=True, export_materials="EXPORT")
        verify(temp)
        temp.rename(path)
    finally:
        temp.unlink(missing_ok=True)
    print(q.blocks, "closed solids")


if __name__ == "__main__":
    build()
