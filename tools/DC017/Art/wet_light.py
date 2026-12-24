"""View-dependent sky and four gaslight lobes on the stone crowns."""
import unreal as ue

from rainy_surfaces import Surface, textures


class WetStone(Surface):
    """Approximate the local light sources lost in the rough reflected image."""
    lamps = ((-580, 343), (-300, -343), (690, -343), (970, 343))

    def __init__(self, base, gain):
        super().__init__("Glaze_" + base)
        self.gain = gain
        self.row = 770

    def expression(self, kind, column, **attrs):
        node = self.node(getattr(ue, "MaterialExpression" + kind), column * 235,
                         self.row, **attrs)
        self.row += 130
        return node

    def vector(self, rgb):
        return self.expression("Constant3Vector", -14, constant=ue.LinearColor(*rgb, 1))

    def pair(self, op, a, b, x):
        node = self.expression(op, x)
        self.connect(a, node, "A")
        if isinstance(b, (float, int)):
            node.set_editor_property("const_b", float(b))
        else:
            self.connect(b, node, "B")
        return node

    def unary(self, op, source, x):
        node = self.expression(op, x)
        self.connect(source, node, "")
        return node

    def gate(self, source, minimum, scale, x):
        delta = self.pair("Subtract", source, minimum, x)
        return self.unary("Saturate", self.pair("Multiply", delta, scale, x+1), x+2)

    def highlight(self, lamp, position, reflected):
        x, y = lamp
        offset = self.pair("Subtract", self.vector((x, y, 305 + .04*x)), position, -13)
        direction = self.unary("Normalize", offset, -12)
        alignment = self.pair("DotProduct", direction, reflected, -10)
        lobe = self.gate(alignment, .939, 16.4, -9)
        distance2 = self.pair("DotProduct", offset, offset, -12)
        falloff = self.gate(distance2, 2400000., -1/2400000., -9)
        return self.pair("Multiply", self.pair("Multiply", lobe, lobe, -6), falloff, -5)

    def finish(self):
        # Smooth some of the small-scale relief beneath the water film.
        reflected = self.expression("ReflectionVectorWS", -14)
        view = self.expression("CameraVectorWS", -14)
        flat = self.pair("Multiply", view, self.vector((-1, -1, 1)), -13)
        blended = self.pair("Add", reflected, self.pair("Multiply", flat, .78, -12), -11)
        ray = self.unary("Normalize", blended, -10)
        world = self.expression("WorldPosition", -14)
        lights = [self.highlight(p, world, ray) for p in self.lamps]
        total = self.pair("Add", self.pair("Add", *lights[:2], -4),
                          self.pair("Add", *lights[2:], -4), -3)
        amber = self.pair("Multiply", total, self.vector((365, 159, 44)), -2)
        across = self.pair("DotProduct", reflected, self.vector((0, 1, 0)), -10)
        opening = self.gate(self.unary("Abs", across, -9), .46, -2.17, -8)
        sky = self.pair("Multiply", self.vector((24, 43, 69)), opening, -3)
        normal = self.expression("PixelNormalWS", -14)
        upward = self.pair("DotProduct", normal, self.vector((0, 0, 1)), -11)
        crown = self.gate(upward, .959, 24.4, -9)
        weight = self.pair("Multiply", crown, self.gain, -3)
        combined = self.pair("Multiply", self.pair("Add", sky, amber, -2), weight, -1)
        self.output(combined, ue.MaterialProperty.MP_EMISSIVE_COLOR)
        return super().finish()


def glaze(component):
    scan = textures("cobble")
    values = {
        "Damp": (.14, (.69, .66, .64), .17, .39, .35),
        "Rain": (.62, (.49, .49, .50), .105, .31, .46),
        "Water": (1.10, (.36, .40, .44), .075, .17, .52),
        "Basalt": (.30, (.40, .44, .49), .16, .33, .39),
    }
    for i in range(component.get_num_materials()):
        base = component.get_material(i).get_name()
        gain, *params = values.pop(base)
        component.set_material(i, WetStone(base, gain).surface(scan, 2.4, *params))
    if values:
        raise RuntimeError(f"Unmatched course materials {values}")
