"""Old Town uphill extension. Coordinates are already in UE world centimetres."""

from math import atan, cos, degrees, hypot, sin
from typing import NamedTuple


class Part(NamedTuple):
    shape: str
    finish: str
    centre: tuple
    size: tuple
    pitch: float = 0
    roll: float = 0


def ground(x):
    return 0.04 * x


def _slab(start, end, y, width, finish, depth=20, drop=0):
    # Rotate about the centre, then offset along the normal so the top edge
    # meets the existing paving at (1500, y, 60), including its 4% incline.
    slope = atan(0.04)
    mid = (start + end) / 2
    centre = (mid + sin(slope) * depth / 2, y, ground(mid) - cos(slope) * depth / 2 - drop)
    return Part("Cube", finish, centre, ((end - start) / cos(slope), width, depth), degrees(slope))


def _street(parts):
    # Leave the full carriageway and both footways open up to a cross street.
    parts.append(_slab(1500, 4600, 0, 600, "cobble"))
    for sign in (-1, 1):
        parts.append(_slab(1500, 3600, sign * 310, 20, "stone"))
        for start in range(1500, 3600, 150):
            parts.append(_slab(start, start + 149, sign * 410, 180, "stone"))
        parts.append(_slab(1500, 3600, sign * 410, 180, "roof", drop=2))
        parts.append(_slab(1500, 3600, sign * 525, 50, "stone"))
        parts.append(_slab(3600, 4600, sign * 835, 1070, "cobble"))
    parts.append(_slab(4600, 5510, 0, 2740, "stone"))


class Front:
    """Local U runs along a frontage. Positive depth recedes into the building."""

    def __init__(self, parts, x, y, side=0):
        self.parts, self.x, self.y, self.side = parts, x, y, side

    def add(self, finish, u, depth, z, width, thick, height, shape="Cube", tilt=0):
        if self.side:
            centre = (self.x + u, self.y + self.side * depth, z)
            part = Part(shape, finish, centre, (width, thick, height), roll=-self.side * tilt)
        else:
            centre = (self.x + depth, self.y + u, z)
            part = Part(shape, finish, centre, (thick, width, height), pitch=tilt)
        self.parts.append(part)

    def window(self, u, z, divided):
        # A dark reveal behind the glass also backs translucent pane materials.
        self.add("timber", u, -4, z, 126, 10, 178)
        self.add("glass", u, -10, z, 111, 4, 163)
        self.add("timber", u, -15, z, 114, 7, 9)
        if divided:
            self.add("timber", u, -14, z, 5, 6, 164)
        self.add("stone", u, -13, z - 95, 155, 34, 15)
        self.add("stone", u, -9, z + 96, 142, 24, 17)

    def doorway(self, u, base):
        self.add("timber", u, -5, base + 123, 135, 14, 265)
        for du in (-77, 77):
            self.add("stone", u + du, -14, base + 127, 20, 33, 263)
        self.add("glass", u, -14, base + 229, 118, 7, 35)
        self.add("stone", u, -18, base + 269, 199, 39, 20)
        self.add("brass", u + 36, -16, base + 102, 10, 8, 12, "Sphere")

    def lamp(self, u, base):
        self.add("iron", u, -26, base + 337, 8, 66, 9)
        self.add("iron", u, -54, base + 325, 7, 7, 26, "Cylinder")
        self.add("iron", u, -54, base + 309, 53, 53, 20, "Cone")
        self.add("glass", u, -54, base + 276, 35, 35, 47)
        for edge in (-18, 18):
            self.add("iron", u + edge, -71, base + 276, 4, 4, 49)
        self.add("brass", u, -54, base + 250, 42, 42, 6, "Cylinder")
        self.add("iron", u, -54, base + 242, 11, 11, 14, "Sphere")

    def roof(self, span, top, rise, pots):
        # Paired slate pitches meet a lead ridge. Stepped stone ends fill the gables.
        angle = degrees(atan(rise / 355))
        for sign in (-1, 1):
            self.add("roof", 0, 330 + sign * 177.5, top + rise / 2, span,
                     hypot(355, rise) + 6, 22, tilt=-sign * angle)
        self.add("iron", 0, 330, top + rise + 6, span, 27, 21)
        for side in (-1, 1):
            for step in range(6):
                self.add("stone", side * (span / 2 - 13), 330, top + (step + .5) * rise / 6,
                         24, 658 - step * 108, rise / 6 + 2)
        stack = span * (-.29 if pots == 3 else .29)
        cap = top + rise + 81
        self.add("stone", stack, 305, top + (rise + 75) / 2, 139, 86, rise + 85)
        self.add("stone", stack, 305, cap, 154, 99, 19)
        for i in range(pots):
            offset = stack + (i - (pots - 1) / 2) * 41
            height = 60 + (i % 2) * 12
            self.add("timber", offset, 305, cap + height / 2, 27, 27, height, "Cylinder")
            self.add("iron", offset, 305, cap + height, 33, 33, 9, "Cylinder")

    def tenement(self, span, floors, rise, pots, door, divided):
        base = ground(self.x)
        top = base + 34 + floors * 303
        self.add("stone", 0, 330, (base - 48 + top) / 2, span, 660, top - base + 48)
        self.add("stone", 0, -8, base + 302, span, 25, 16)
        self.add("stone", 0, -11, top - 13, span, 37, 29)
        self.add("iron", 0, -25, top, span, 14, 13)
        pipe = span / 2 - 32
        self.add("iron", pipe, -25, (base + top) / 2, 12, 12, top - base, "Cylinder")
        for column in (-1, 0, 1):
            u = column * span * .302
            for row in range(floors):
                if column == door and not row:
                    self.doorway(u, ground(self.x + u) if self.side else base)
                else:
                    self.window(u, base + 169 + row * 303, divided)
        self.roof(span, top, rise, pots)


def _belfry(parts):
    """The distant steeple breaks the roofline without competing with the shop clock."""
    tower = Front(parts, 6250, -638)
    tower.add("stone", 0, 170, 1230, 340, 340, 1980)
    tower.add("stone", 0, 170, 2210, 376, 376, 40)
    tower.add("iron", 0, 170, 2340, 314, 314, 224)
    for u in (-144, 0, 144):
        tower.add("stone", u, 15, 2340, 32, 54, 236)
    for z in range(2250, 2440, 34):
        tower.add("timber", 0, 10, z, 284, 12, 12)
    tower.add("stone", 0, 170, 2460, 368, 368, 40)
    tower.add("roof", 0, 170, 2490, 392, 392, 32)
    tower.add("roof", 0, 170, 2800, 389, 389, 612, "Cone")
    tower.add("iron", 0, 170, 3114, 12, 12, 94, "Cylinder")
    tower.add("brass", 0, 170, 3152, 28, 28, 28, "Sphere")


def continuation():
    parts = []
    _street(parts)
    for side, first, second in ((-1, 3, 4), (1, 4, 3)):
        Front(parts, 2025, 542 * side, side).tenement(1050, first, 233, 3, -1, True)
        Front(parts, 3075, 545 * side, side).tenement(1050, second, 285, 2, 1, False)

    # Stagger the opposite side of the junction. The return walls naturally
    # reveal depth at each party line instead of one plane closing the view.
    for x, y, floors, rise, pots in ((4850, -840, 4, 303, 2),
                                     (5190, 0, 5, 244, 3),
                                     (4720, 840, 3, 276, 2)):
        front = Front(parts, x, y)
        front.tenement(840, floors, rise, pots, 0, floors != 3)
        front.lamp(-128, ground(x))
    _belfry(parts)
    return parts


def dress(actors, materials):
    """Populate only /Game/OldTown. The integrating caller owns saving."""
    import unreal as ue

    level = ue.get_editor_subsystem(ue.LevelEditorSubsystem).get_current_level()
    if not level or level.get_path_name() != "/Game/OldTown.OldTown:PersistentLevel":
        raise RuntimeError("Only the active OldTown persistent level may be dressed")

    parts = continuation()
    palette = dict(materials)
    palette.setdefault("cobble", palette.get("stone"))
    missing = {p.finish for p in parts if not palette.get(p.finish)}
    if missing:
        raise ValueError(f"Missing OldTown materials {sorted(missing)}")
    shapes = {key: ue.EditorAssetLibrary.load_asset("/Engine/BasicShapes/" + key)
              for key in sorted({p.shape for p in parts})}
    if not all(shapes.values()):
        raise RuntimeError("Missing engine basic shape")

    spawned = []
    try:
        for i, part in enumerate(parts):
            rotation = ue.Rotator(pitch=part.pitch, roll=part.roll)
            actor = actors.spawn_actor_from_object(shapes[part.shape], ue.Vector(*part.centre), rotation)
            if not actor:
                raise RuntimeError(f"Failed to place OldTown part {i}")
            spawned.append(actor)
            actor.set_actor_scale3d(ue.Vector(*(v / 100 for v in part.size)))
            component = actor.get_component_by_class(ue.StaticMeshComponent)
            component.set_material(0, palette[part.finish])
            actor.set_actor_label(f"UpperClose_{i:03d}_{part.finish}")
    except Exception:
        actors.destroy_actors(spawned)
        raise
    ue.log(f"OldTown upper close placed {len(spawned)} parts")
    return spawned
