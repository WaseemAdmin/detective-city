"""GaslightClose materials and depth-tested, advected smoke and mist fields."""
import unreal as ue

from finishes import GRAPH, LIB, TOOLS
from rainy_surfaces import Surface


ROOT = "/Game/GaslightCloseAssets"
MP = ue.MaterialProperty


def save(asset):
    if not asset.get_path_name().startswith(ROOT + "/") or not LIB.save_loaded_asset(asset, False):
        raise RuntimeError(f"Unable to save new GaslightClose asset {asset}")


class Treatment(Surface):
    def __init__(self, slot, translucent=False):
        self.material = TOOLS.create_asset(slot, ROOT+"/Atmosphere", ue.Material, ue.MaterialFactoryNew())
        if not self.material:
            raise RuntimeError(f"Could not create {slot}")
        if translucent:
            self.material.set_editor_property("blend_mode", ue.BlendMode.BLEND_TRANSLUCENT)
            self.material.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_UNLIT)
            self.material.set_editor_property("two_sided", True)
        self.index = 0

    def finish(self):
        GRAPH.recompile_material(self.material)
        save(self.material)
        return self.material

    def expr(self, kind, **properties):
        x, y = self.index % 10, self.index // 10
        self.index += 1
        return self.node(getattr(ue, "MaterialExpression"+kind), -2450+x*210, 510+y*410, **properties)

    def rgb(self, r, g, b):
        return self.expr("Constant3Vector", constant=ue.LinearColor(r, g, b, 1))

    def op(self, kind, a, b=None):
        result = self.expr(kind)
        self.connect(a, result, "" if b is None else "A")
        if isinstance(b, (int, float)):
            result.set_editor_property("const_b", float(b))
        elif b is not None:
            self.connect(b, result, "B")
        return result

    def mul(self, a, b):
        return self.op("Multiply", a, b)

    def add(self, a, b):
        return self.op("Add", a, b)

    def axis(self, vector, index):
        result = self.expr("ComponentMask", r=index == 0, g=index == 1, b=index == 2, a=False)
        self.connect(vector, result, "")
        return result

    def saturate(self, value):
        return self.op("Saturate", value)

    def noise(self, coord, pitch, levels):
        result = self.expr("Noise", scale=1./pitch, levels=levels, turbulence=False,
                           output_min=-1., output_max=1.)
        self.connect(coord, result, "World Position")
        return result

    def translucent(self, opacity, colour):
        self.output(self.saturate(opacity), MP.MP_OPACITY)
        self.output(colour, MP.MP_EMISSIVE_COLOR)
        return self.finish()


class Vapour(Treatment):
    def __init__(self, name):
        super().__init__(name, True)
        self.world = self.expr("WorldPosition")
        relative = self.op("Subtract", self.world, self.expr("ObjectPositionWS"))
        self.y = self.axis(relative, 1)
        self.z = self.axis(relative, 2)

    def wind(self, velocity, pitch):
        travel = self.mul(self.expr("Time"), self.rgb(*velocity))
        return self.noise(self.op("Subtract", self.world, travel), pitch, 3)

    def smoke(self):
        h = self.add(self.z, 300.)
        eddy = self.wind((11., 32., 89.), 134.)
        detail = self.wind((-19., 24., 81.), 57.)
        radius = self.add(self.mul(h, .286), 17.)
        drift = self.add(self.mul(h, .34), self.mul(self.mul(eddy, radius), .9))
        offset = self.op("Subtract", self.add(self.y, 100.), drift)
        side = self.op("Divide", self.op("Abs", offset), radius)
        edge = self.saturate(self.add(self.mul(side, -1.12), 1.))
        taper = self.saturate(self.add(self.mul(h, -1./520), 1.07))
        wisps = self.add(self.add(self.mul(detail, .49), self.mul(eddy, .36)), .53)
        opacity = self.mul(self.mul(edge, taper), self.saturate(wisps))
        return self.translucent(opacity, self.rgb(348, 375, 431))

    def mist(self):
        cloud = self.wind((4., 31., 3.), 287.)
        altitude = self.add(self.z, 36.)
        profile = self.saturate(self.add(self.mul(self.op("Abs", altitude), -1/278), 1.))
        density = self.add(self.mul(cloud, .16), .17)
        return self.translucent(self.mul(profile, density), self.rgb(203, 258, 351))


def install(actors):
    plane = LIB.load_asset("/Engine/BasicShapes/Plane")

    def field(name, centre, width, height, material):
        actor = actors.spawn_actor_from_object(plane, ue.Vector(*centre), ue.Rotator(pitch=90))
        actor.set_actor_label(name)
        actor.set_actor_scale3d(ue.Vector(height/100, width/100, 1))
        part = actor.get_component_by_class(ue.StaticMeshComponent)
        part.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
        part.set_cast_shadow(False)
        part.set_material(0, material)

    smoke = Vapour("HearthSmoke").smoke()
    pots = ((3400, -850, 1807), (5495, -243.6, 2153.6), (5399.5, 269, 2022))
    anchors = [a.get_actor_location() for a in actors.get_all_level_actors()
               if a.get_actor_label().endswith("_iron")]
    for x, y, z in pots:
        if not any(abs(p.x-x)+abs(p.y-y)+abs(p.z-z) < 1 for p in anchors):
            raise RuntimeError(f"Missing flue at {x}, {y}, {z}")
        field("Hearth smoke", (x, y+100, z+300), 840, 600, smoke)
    mist = Vapour("LowMist").mist()
    for x in (2160, 3400):
        field("Valley mist", (x, 0, x*.04+95), 1140, 660, mist)
    ue.log(f"GaslightClose three anchored plumes {pots}, two low mist layers")
