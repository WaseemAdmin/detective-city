"""BellClose-only façade fittings and shelter for the inherited DC-017 rain."""

from math import cos, radians, sin
from typing import NamedTuple


_LEVEL = "/Game/BellClose.BellClose:PersistentLevel"
_PREFIX = "BellClose_Joinery_"
_RAIN = "UpperClose_Rain_"
_SHELTER = (1150, 1530)  # 30 cm margin on both faces, in addition to the track's drift.
_DRY_TOP = 738  # 660 cm parapet + uphill grade + clearance, absolute world Z.
_WOOD = "/Game/RainyCloseAssets/Street/Materials/"
_MASONRY = "/Game/OldTownAssets/Finishes/"
_METAL = "/Game/PavedBlock/Paved/Materials/"
_PALETTE = {
    "oak": _WOOD + "Oak", "green": _WOOD + "Verdigris", "light": _WOOD + "Amber",
    "iron": _METAL + "Iron", "clay": _METAL + "Clay", "walnut": _METAL + "Walnut",
    "ashlar": _MASONRY + "WeatheredWall", "cap": _MASONRY + "DressStone",
}


class _Fitting(NamedTuple):
    finish: str
    centre: tuple
    size: tuple
    yaw: float = 0
    mesh: str = "Cube"


def _leaf(x, side, z, hinge, angle, paint):
    """Turn a raised-panel shutter and its straps about the window jamb."""
    yaw = side * hinge * angle
    c, s = cos(radians(yaw)), sin(radians(yaw))

    def board(material, offset, relief, height, size):
        u, v = -hinge * offset, -side * relief
        centre = (x + hinge * 57 + u*c - v*s, 481*side + u*s + v*c, z + height)
        return _Fitting(material, centre, size, yaw)

    yield board(paint, 28, 0, 0, (56, 4, 171))
    for sign in (-1, 1):
        yield board("oak", 28, 2.7, sign * 38, (43, 2, 64))
        yield board("iron", 19, 4.2, sign * 72, (38, 1.7, 5))
    yield board(paint, 28, 3.2, 0, (54, 2.8, 8))
    yield board("iron", 1, 1, 0, (3, 10, 168))


def _sashes():
    # OpenStreet.glb has 115 x 176 cm panes, front face |Y|=489. Slip the
    # amber backing between the pane and the projecting walnut muntins.
    for x, side, z, height in ((-450, 1, 160, 86), (-227.4, -1, 475, 130),
                               (45.6, -1, 505, 86), (554.4, 1, 505, 174),
                               (845.6, 1, 537, 130)):
        yield _Fitting("light", (x, side * 488.5, z + 87 - height / 2), (112, .45, height))
        if height < 170:
            yield _Fitting("walnut", (x, side * 483, z + 87 - height), (117, 4, 5))

    # No changes to the bookseller's existing ground-floor shutters, either
    # shop fascia or the stair against the left-hand wall.
    for leaf in ((-672.6, 1, 160, -1, 0, "oak"), (-672.6, 1, 160, 1, 2, "oak"),
                 (-450, 1, 160, 1, 4, "green"), (-450, -1, 475, -1, 31, "oak"),
                 (-227.4, -1, 475, 1, 14, "green"), (45.6, 1, 505, -1, 38, "green"),
                 (300, -1, 505, 1, 24, "oak"), (845.6, 1, 537, -1, 33, "walnut")):
        yield from _leaf(*leaf)

    # The return at the upper close faces downhill. Its axes differ from the
    # foreground tenements. A projecting moulding unifies only the top storey.
    yield _Fitting("cap", (5174, 0, 1456), (39, 838, 16))
    for y, row, edge in ((-253.68, 3, -1), (253.68, 4, 1), (0, 2, 1)):
        z = 376.6 + 303 * row
        yield _Fitting("green", (5170, y + edge * 30, z), (6, 53, 161))
        for dz in (-51, 51):
            yield _Fitting("oak", (5165, y + edge * 30, z + dz), (5, 53, 7))


def _stack(x, y, base, heights):
    width = 39 * len(heights) + 10
    yield _Fitting("ashlar", (x, y, base + 52), (width, 71, 108))
    yield _Fitting("cap", (x, y, base + 87), (width + 6, 77, 9))
    yield _Fitting("cap", (x, y, base + 109), (width + 14, 85, 13))
    for i, height in enumerate(heights):
        px = x + (i - (len(heights)-1)/2) * 39
        yield _Fitting("clay", (px, y, base + 114 + height/2), (26, 26, height), mesh="Cylinder")
        yield _Fitting("clay", (px, y, base + 113 + height), (32, 32, 8), mesh="Cylinder")
        yield _Fitting("iron", (px, y, base + 117 + height), (21, 21, 2), mesh="Cylinder")


def _fittings():
    yield from _sashes()
    # Top of the original slate at 1089 + 20.5 cm. The third stack seats
    # through the pitched roof behind the far tenement's front cornice.
    yield from _stack(915, -579, 1108, (46, 61, 43))
    yield from _stack(1024, 605, 1108, (70, 53))
    yield from _stack(5380, 269, 1840, (48, 65))


def _intersects_shelter(actor):
    # UE 5.9 AActor::GetActorBounds(false) includes non-colliding components.
    # The engine's transformed box includes the tilt of each full flight path.
    origin, extent = actor.get_actor_bounds(False)
    if extent.z <= 0:
        raise RuntimeError("Missing world bounds on " + actor.get_actor_label())
    return (origin.x + extent.x >= _SHELTER[0] and origin.x - extent.x <= _SHELTER[1]
            and abs(origin.y) <= 500 + extent.y and origin.z - extent.z < _DRY_TOP)


def _shelter(ue, actor):
    # The material reads absolute world Z and time. Shortening a cube from
    # below preserves phase, speed and wind over the exposed part of its path.
    up = actor.get_actor_up_vector()
    scale = actor.get_actor_scale3d()
    centre = actor.get_actor_location()
    if up.z < .9 or scale.z <= 0:
        raise RuntimeError("Unexpected rain path orientation")
    length = 100 * scale.z
    trim = length/2 + (_DRY_TOP - centre.z) / up.z
    if length - trim < 24:
        actor.set_actor_hidden_in_game(True)
        actor.get_component_by_class(ue.StaticMeshComponent).set_visibility(False)
        return "hidden"

    offset = trim / 2
    actor.set_actor_scale3d(ue.Vector(scale.x, scale.y, (length - trim) / 100))
    actor.set_actor_location(ue.Vector(centre.x + up.x * offset, centre.y + up.y * offset,
                                       centre.z + up.z * offset), False, True)
    return "trimmed"


def dress(actors):
    """Apply once to the copied persistent level. Art owns saving and lighting."""
    import unreal as ue

    level = ue.get_editor_subsystem(ue.LevelEditorSubsystem).get_current_level()
    if not level or level.get_path_name() != _LEVEL:
        raise RuntimeError("BellClose must be the current persistent level")
    rain = []
    for actor in actors.get_all_level_actors():
        if not actor.get_path_name().startswith(_LEVEL + "."):
            continue
        label = actor.get_actor_label()
        if label.startswith(_PREFIX):
            raise RuntimeError("BellClose details already exist")
        if label.startswith(_RAIN) and label[len(_RAIN):].isdigit():
            rain.append(actor)
    if len(rain) != 577:
        raise RuntimeError(f"Expected RainyClose's 577 paths, found {len(rain)}")
    covered = [actor for actor in rain if _intersects_shelter(actor)]
    if not covered or len(covered) == len(rain):
        raise RuntimeError("Unexpected rain coverage at the bridge")

    load = ue.EditorAssetLibrary.load_asset
    meshes = {k: load("/Engine/BasicShapes/" + k) for k in ("Cube", "Cylinder")}
    palette = {k: load(path) for k, path in _PALETTE.items()}
    if not all(meshes.values()) or not all(palette.values()):
        raise RuntimeError("Missing RainyClose fittings or materials")

    count = 0
    for count, item in enumerate(_fittings(), 1):
        actor = actors.spawn_actor_from_object(meshes[item.mesh], ue.Vector(*item.centre),
                                              ue.Rotator(yaw=item.yaw))
        if not actor:
            raise RuntimeError(f"Failed to place BellClose fitting {count}")
        actor.set_actor_label(f"{_PREFIX}{count:03d}_{item.finish}")
        actor.set_actor_scale3d(ue.Vector(*(v / 100 for v in item.size)))
        part = actor.get_component_by_class(ue.StaticMeshComponent)
        part.set_collision_enabled(ue.CollisionEnabled.NO_COLLISION)
        # Avoid adding small shadow casters to the non-Nanite VSM queue.
        part.set_cast_shadow(False)
        part.set_material(0, palette[item.finish])

    result = dict(fittings=count, hidden=0, trimmed=0, unchanged=len(rain)-len(covered))
    for actor in covered:
        result[_shelter(ue, actor)] += 1
    ue.log(f"BellClose fittings and rain shelter {result}")
    return result
