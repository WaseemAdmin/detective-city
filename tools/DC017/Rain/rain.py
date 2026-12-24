"""Time-driven, depth-tested rain for the RainyClose street. UE units are cm."""

from math import atan, cos, degrees, hypot
from random import Random
from typing import NamedTuple


_RAIN_FOLDER = "/Game/RainyCloseAssets/Rain"
_RAIN_NAME = "M_UpperCloseRain"
_CYCLE = 382.0
_LAMPS = ((-580, 343), (-300, -343), (690, -343), (970, 343))


class _RainPath(NamedTuple):
    centre: tuple
    scale: tuple
    pitch: float
    roll: float
    data: tuple


def _distance_to_segment(x, y, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = ((x - a[0]) * dx + (y - a[1]) * dy) / (dx * dx + dy * dy)
    t = max(0, min(1, t))
    return hypot(x - a[0] - t * dx, y - a[1] - t * dy)


def _rain_paths(seed=18901110):
    rng = Random(seed)
    # One sample per cell to avoid both dense knots and regular parallel rows.
    for column in range(72):
        for lane in range(9):
            x = -1800 + (column + rng.random()) * 60
            y = -450 + (lane + rng.random()) * 100
            speed = rng.uniform(490, 860)
            dx = rng.uniform(28, 53) / speed
            dy = rng.uniform(69, 107) / speed
            bottom = .04 * x - 5
            height = rng.uniform(670, 930)
            # The track leans upwind from its landing site. Reserve a margin
            # around the sightlines over the whole vertical extent of each cue.
            if y - height * dy < -465 or x - height * dx < -1840:
                continue
            def clearance(z, start, end):
                return _distance_to_segment(x - dx * (z - bottom), y - dy * (z - bottom), start, end)

            if clearance(148, (-200, 0), (50, 545)) < 22:
                continue
            if clearance(167, (195.23, 416.235), (60, 380)) < 24:
                continue

            pitch = atan(dx)
            roll = -atan(dy * cos(pitch))
            length = height / (cos(pitch) * cos(roll))
            centre = (x - dx * height / 2, y - dy * height / 2, bottom + height / 2)
            width = rng.uniform(.41, .83)
            streak = speed * rng.uniform(.014, .026)
            distance = min(hypot(x - dx * 305 - lx, y - dy * 305 - ly) for lx, ly in _LAMPS)
            warmth = max(0, 1 - distance / 225) ** 2
            data = (rng.random(), speed / _CYCLE, 2 * _CYCLE / streak,
                    rng.uniform(.16, .36), warmth)
            yield _RainPath(centre, (width / 100, width / 100, length / 100),
                            degrees(pitch), degrees(roll), data)


class _RainGraph:
    """One shared translucent material. Each narrow mesh encloses a full flight path."""

    def __init__(self, ue, material):
        self.ue = ue
        self.material = material
        self.edit = ue.MaterialEditingLibrary

    def node(self, kind, x, y, **properties):
        cls = getattr(self.ue, "MaterialExpression" + kind)
        node = self.edit.create_material_expression(self.material, cls, x, y)
        if not node:
            raise RuntimeError(f"Rain material could not create {kind}")
        for key, value in properties.items():
            node.set_editor_property(key, value)
        return node

    def link(self, source, target, pin="", output=""):
        if not self.edit.connect_material_expressions(source, output, target, pin):
            raise RuntimeError(f"Rain graph connection failed at {pin}")
        return target

    def output(self, source, prop):
        if not self.edit.connect_material_property(source, "", prop):
            raise RuntimeError(f"Rain graph output failed at {prop}")

    def binary(self, kind, a, b, x, y):
        node = self.node(kind, x, y)
        self.link(a, node, "A")
        if isinstance(b, (int, float)):
            node.set_editor_property("const_b", float(b))
        else:
            self.link(b, node, "B")
        return node

    def per_path(self, slot, name, x, y):
        return self.node("ScalarParameter", x, y, parameter_name=name,
                         use_custom_primitive_data=True, primitive_data_index=slot)

    def streaks(self, z):
        # A crest moves down when (world Z + elapsed * fall speed) is constant.
        # Thin inclined geometry gives the motion real lateral drift and parallax.
        time = self.node("Time", -2700, 250)
        rate = self.per_path(1, "CyclesPerSecond", -2700, 410)
        travel = self.binary("Multiply", time, rate, -2450, 260)
        start = self.per_path(0, "StartPhase", -2440, 520)
        clock = self.binary("Add", travel, start, -2210, 290)
        altitude = self.binary("Multiply", z, 1 / _CYCLE, -2220, 60)
        phase = self.binary("Add", altitude, clock, -1990, 130)
        wrapped = self.link(phase, self.node("Frac", -1800, 130))
        signed = self.binary("Subtract", wrapped, .5, -1640, 130)
        distance = self.link(signed, self.node("Abs", -1450, 130))
        scale = self.per_path(2, "InverseHalfLength", -1520, 340)
        edge = self.binary("Multiply", distance, scale, -1270, 130)
        mask = self.link(edge, self.node("Saturate", -1080, 130))
        return self.link(mask, self.node("OneMinus", -900, 130))

    def build(self):
        props = self.ue.MaterialProperty
        world = self.node("WorldPosition", -2710, 0)
        z = self.link(world, self.node("ComponentMask", -2450, 0, r=False, g=False, b=True, a=False))
        pulse = self.streaks(z)
        # Fade out near the lens so individual paths never become large bars.
        depth = self.node("PixelDepth", -1690, 670)
        near = self.binary("Subtract", depth, 135, -1470, 670)
        ramp = self.binary("Multiply", near, 1 / 200, -1240, 670)
        fade = self.link(ramp, self.node("Saturate", -1040, 670))
        gain = self.per_path(3, "StreakOpacity", -990, 455)
        alpha = self.binary("Multiply", gain, fade, -690, 390)
        self.output(self.binary("Multiply", pulse, alpha, -380, 190), props.MP_OPACITY)

        # Gaslight affects only the section of a path passing a lantern.
        level = self.binary("Subtract", z, 305, -2070, -400)
        height = self.link(level, self.node("Abs", -1830, -400))
        extent = self.binary("Multiply", height, 1 / 270, -1620, -400)
        cutoff = self.link(extent, self.node("Saturate", -1410, -400))
        falloff = self.link(cutoff, self.node("OneMinus", -1220, -400))
        lamp = self.per_path(4, "LampProximity", -1220, -200)
        tint = self.binary("Multiply", falloff, lamp, -900, -310)
        colour = self.node("LinearInterpolate", -410, -420)
        for pin, rgb, y in (("A", (260, 340, 455), -890), ("B", (865, 535, 246), -600)):
            node = self.node("Constant3Vector", -840, y, constant=self.ue.LinearColor(*rgb, 1))
            self.link(node, colour, pin, "RGB")
        self.link(tint, colour, "Alpha")
        self.output(colour, props.MP_EMISSIVE_COLOR)


def _new_rain_material(ue):
    library = ue.EditorAssetLibrary
    path = _RAIN_FOLDER + "/" + _RAIN_NAME
    if library.does_asset_exist(path):
        raise RuntimeError("Rain material already exists. Refusing to edit it.")
    tools = ue.AssetToolsHelpers.get_asset_tools()
    material = tools.create_asset(_RAIN_NAME, _RAIN_FOLDER, ue.Material, ue.MaterialFactoryNew())
    if not material or material.get_path_name() != path + "." + _RAIN_NAME:
        raise RuntimeError("Expected a fresh material in RainyCloseAssets/Rain")
    material.set_editor_property("blend_mode", ue.BlendMode.BLEND_TRANSLUCENT)
    material.set_editor_property("shading_model", ue.MaterialShadingModel.MSM_UNLIT)
    _RainGraph(ue, material).build()
    ue.MaterialEditingLibrary.recompile_material(material)
    return material


def add_rain(actors):
    """Called once by the RainyClose integrator. Caller saves the level."""
    import unreal as ue

    level = ue.get_editor_subsystem(ue.LevelEditorSubsystem).get_current_level()
    if not level or level.get_path_name() != "/Game/RainyClose.RainyClose:PersistentLevel":
        raise RuntimeError("Rain requires the active RainyClose persistent level")
    cube = ue.EditorAssetLibrary.load_asset("/Engine/BasicShapes/Cube")
    if not cube:
        raise RuntimeError("Missing engine cube for rain")
    material = _new_rain_material(ue)
    spawned = []
    try:
        for i, track in enumerate(_rain_paths()):
            rotation = ue.Rotator(pitch=track.pitch, roll=track.roll)
            actor = actors.spawn_actor_from_object(cube, ue.Vector(*track.centre), rotation)
            if not actor:
                raise RuntimeError(f"Rain actor {i} was not created")
            spawned.append(actor)
            actor.set_actor_label(f"UpperClose_Rain_{i:03d}")
            actor.set_actor_scale3d(ue.Vector(*track.scale))
            component = actor.get_component_by_class(ue.StaticMeshComponent)
            component.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
            component.set_cast_shadow(False)
            component.set_material(0, material)
            component.set_default_custom_primitive_data_float_array(0, list(track.data))
        if not ue.EditorAssetLibrary.save_loaded_asset(material, False):
            raise RuntimeError("Could not save fresh rain material")
    except Exception:
        if spawned:
            actors.destroy_actors(spawned)
        raise
    ue.log(f"RainyClose added {len(spawned)} world rain paths, one animated material")
    return spawned
