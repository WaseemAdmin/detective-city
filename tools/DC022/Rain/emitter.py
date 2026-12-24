"""Configure the installed UE 5.9 lightweight template on its local duplicate."""
from math import isclose


ORIGIN = (270., 28., 650.)
BOX = (1400., 810., 35.)
RATE = 760.
LIFE = (.974, 1.02)
VELOCITY = ((-58., 15., -864.), (-32., 42., -735.))
SPRITE = ((.75, 12.), (1.7, 24.))


def _read(obj, field):
    return obj.get_editor_property(field)


def _enum(obj, field, choice):
    enum = type(_read(obj, field))
    value = getattr(enum, choice)
    obj.set_editor_property(field, value)
    if _read(obj, field) != value:
        raise RuntimeError(f"Niagara did not retain {field} = {choice}")


def _literal(values):
    if len(values) == 1:
        return str(values[0])
    return "(" + ",".join(f"{axis}={v}" for axis, v in zip("XYZ", values)) + ")"


def _distribution(owner, name, low, high=None):
    # UE recalculates Min/Max from editor channel values after a property edit.
    # Write both representations atomically so reopening cannot undo the range.
    lo = low if isinstance(low, tuple) else (low,)
    hi = lo if high is None else high if isinstance(high, tuple) else (high,)
    mode = ("Uniform" if len(lo) == 1 else "NonUniform") + ("Constant" if lo == hi else "Range")
    channels = ",".join(map(str, lo if lo == hi else lo + hi))
    text = (f"(Mode={mode},ChannelConstantsAndRanges=({channels}),"
            f"Min={_literal(lo)},Max={_literal(hi)})")
    dist = _read(owner, name).copy()
    if not dist.import_text(text):
        raise RuntimeError(f"Could not import {name} {text}")
    owner.set_editor_property(name, dist)
    result = _read(owner, name)
    for field, expected in (("min", lo), ("max", hi)):
        value = _read(result, field)
        actual = (value,) if len(lo) == 1 else tuple(getattr(value, axis) for axis in "xyz"[:len(lo)])
        if not all(isclose(a, b, abs_tol=.001) for a, b in zip(actual, expected)):
            raise RuntimeError(f"Niagara {name}.{field} was {actual}, expected {expected}")


def _continuous(emitter):
    state = _read(emitter, "emitter_state").copy()
    if not state.import_text("(LoopBehavior=Once,LoopDurationMode=Infinite,bLoopDelayEnabled=False)"):
        raise RuntimeError("Cannot set the indefinite emitter loop")
    emitter.set_editor_property("emitter_state", state)
    # Keep the template spawn GUID for the Niagara stack.
    info = _read(emitter, "spawn_infos")[0].copy()
    _enum(info, "type", "RATE")
    info.set_editor_property("enabled", True)
    info.set_editor_property("loop_count_limit_enabled", False)
    info.set_editor_property("spawn_probability_enabled", False)
    _distribution(info, "rate", RATE)
    emitter.set_editor_property("spawn_infos", [info])
    saved, = _read(emitter, "spawn_infos")
    if not _read(saved, "enabled") or _read(_read(saved, "rate"), "min") != RATE:
        raise RuntimeError("Spawn rate did not persist")


def _modules(modules):
    # Remove fountain forces and scale curves. The particle solver controls
    # actual translation. Only the sprite's visibility fades at the paving.
    stack = {}
    for module in modules:
        key = module.get_class().get_name().removeprefix("NiagaraStatelessModule_")
        enabled = key in ("InitializeParticle", "ShapeLocation", "AddVelocity", "SolveVelocitiesAndForces")
        if enabled and key not in stack:
            stack[key] = module
        else:
            enabled = False
        if bool(_read(module, "module_enabled")) != enabled:
            module.set_editor_property("module_enabled", enabled)
    initial = stack["InitializeParticle"]
    _distribution(initial, "lifetime_distribution", *LIFE)
    _distribution(initial, "sprite_size_distribution", *SPRITE)
    _distribution(initial, "sprite_rotation_distribution", 0.)
    shape = stack["ShapeLocation"]
    _enum(shape, "shape_primitive", "BOX")
    shape.set_editor_property("box_surface_only", False)
    _distribution(shape, "box_size", BOX)
    motion = stack["AddVelocity"]
    _enum(motion, "velocity_type", "LINEAR")
    _distribution(motion, "linear_velocity_distribution", *VELOCITY)
    _distribution(motion, "linear_velocity_scale", 1.)
    return sorted(stack)


def configure(system, material):
    handle, = _read(system, "emitter_handles")
    emitter = _read(handle, "stateless_emitter")
    if not emitter or not _read(handle, "is_enabled"):
        raise RuntimeError("Expected a single enabled lightweight emitter")
    sprite, = _read(emitter, "renderer_properties")
    modules = list(_read(emitter, "modules"))
    for obj in [emitter, sprite, *modules]:
        owner = obj.get_outer()
        while owner and owner != system:
            owner = owner.get_outer()
        if owner != system:
            raise RuntimeError(f"Refusing to edit shared Niagara object {obj}")
    if sprite.get_class().get_name() != "NiagaraSpriteRendererProperties":
        raise RuntimeError("Expected Niagara sprite renderer")
    names = _modules(modules)
    if "SolveVelocitiesAndForces" not in names:
        raise RuntimeError("Missing Niagara motion solver")
    _continuous(emitter)
    sprite.set_editor_property("material", material)
    _enum(sprite, "alignment", "VELOCITY_ALIGNED")
    if _read(sprite, "material") != material:
        raise RuntimeError("Sprite material override failed")
    bounds = _read(emitter, "fixed_bounds").copy()
    if not bounds.import_text("(Min=(X=-820,Y=-500,Z=-950),Max=(X=820,Y=500,Z=74),IsValid=True)"):
        raise RuntimeError("Cannot set emitter bounds")
    emitter.set_editor_property("fixed_bounds", bounds)
    return bounds, dict(emitter=emitter.get_path_name(), modules=names, rate_per_s=RATE,
                        lifetime_s=LIFE, velocity_cm_s=VELOCITY, sprite_cm=SPRITE,
                        spawn_center_cm=ORIGIN, spawn_box_cm=BOX)
