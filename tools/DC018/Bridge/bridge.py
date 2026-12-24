"""Blender 5.3 background build for the single, baked DC018 Bridge.glb."""
from math import asin, cos, sin
from pathlib import Path
import json
import sys

import bpy

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from quarry import Quarry
from fittings import stairs, lamps
from verify_bridge import verify


FRONT, BACK, DECK = 11.80, 14.94, 5.97


def cuts(q, a, b, count):
    pitch = (b-a)/count
    return [a] + [a+pitch*(i+q.rng.uniform(-.13, .13)) for i in range(1, count)] + [b]


def courses(q, left, right, bottom, top, rows, columns, start=FRONT, end=BACK):
    levels = cuts(q, bottom, top, rows)
    for row, (z, high) in enumerate(zip(levels, levels[1:])):
        # Alternate headers and stretchers on the exposed lateral reveals.
        depths = cuts(q, start, end, max(1, round((end-start)/.78) + row % 2 - 1))
        for j, (s, rear) in enumerate(zip(depths, depths[1:])):
            width = cuts(q, left, right, columns)
            for x, y in zip(width, width[1:]):
                proud = not j and not (left < 0 and z < 3.5)
                face = s - q.rng.uniform(.005, .045) if proud else s
                q.block(q.stone(z < 1.15 or high == top), x, y, face, rear, z, high, .019)


def barrel(q, centre, span, spring, rise, depth, count):
    """Circular-segment vault. Both the ring and haunches follow the same chords."""
    radius = (span**2 + rise**2)/(2*rise)
    origin = spring + rise - radius
    angle = asin(min(span/radius, 1))
    angles = cuts(q, -angle, angle, count)
    def arc(r):
        return [(centre+r*sin(a), origin+r*cos(a)) for a in angles]

    inner, outer = arc(radius), arc(radius+depth)
    for i, (a, b) in enumerate(zip(inner, inner[1:])):
        c, d = outer[i+1], outer[i]
        key = i == count//2
        profile = [a, b, c, d]
        seams = cuts(q, FRONT+.31, BACK-.29, 4)
        name = "Stone_Key" if key else q.stone()
        q.prism(name, profile, FRONT-(.124 if key else q.rng.uniform(.07, .106)), seams[0], .014)
        for s, end in zip(seams, seams[1:]):
            q.prism(q.stone(), profile, s, end, .009)
        q.prism(name, profile, seams[-1], BACK+.043, .013)
        # Split the shoulders into diminishing courses without any backing wall
        # across the opening. The last course carries the level deck.
        n = max(1, round((DECK-max(c[1], d[1]))/.34))
        for j in range(n):
            def at(p, t):
                return (p[0], p[1]+(DECK-p[1])*t/n)
            panel = [at(d,j), at(c,j), at(c,j+1), at(d,j+1)]
            # At the foot of the semicircle the outer chord is nearly vertical.
            # Keep its arris intact instead of collapsing the thin acute corner.
            bevel = 0 if c[0]-d[0] < .07 else .012
            q.prism(q.stone(j == n-1), panel, FRONT-q.rng.uniform(.005,.052), BACK, bevel)
    return outer[-1][0], outer[-1][1]


def masonry(q):
    half, spring = 3.08, 4.07
    edge, shoulder = barrel(q, 0, half, spring, 1.30, .41, 27)
    # The smaller vault fits between the road arch and the existing projecting sills.
    outer = (4.65-edge)/2
    portal = -(edge+outer)
    barrel(q, portal, .50, 5.25, .50, outer-.50, 13)
    for side in (-1, 1):
        left, right = sorted((side*half, side*edge))
        courses(q, left, right, .78, 3.79, 10, 1)
        q.block("Coping_Drip", left-(.045 if side>0 else 0), right+(.045 if side<0 else 0),
                FRONT-.08, BACK+.035, 3.79, spring, .022)
        q.prism("Stone_Silver", [(side*half,spring), (side*edge,spring),
                                (side*edge,shoulder)], FRONT-.024, BACK, .012)

    # The foot courses meet the 4% slope instead of projecting over the setts.
    for x, y in ((-4.65, -half), (half, 4.65)):
        for lo, hi in zip((11.80, 12.52, 13.31, 14.16), (12.52, 13.31, 14.16, BACK)):
            q.solid("Stone_Damp", [(r,s,.04*s) for r,s in ((x,lo),(y,lo),(y,hi),(x,hi))],
                    [(r,s,.78) for r,s in ((x,lo),(y,lo),(y,hi),(x,hi))], .009)
    courses(q, edge, 4.65, .78, DECK, 16, 2)
    # Landing, then jambs on either side of the open stair vault.
    courses(q, -4.65, -edge, .78, 3.395, 8, 2)
    q.block("Coping_Tread", -4.65, -edge, FRONT, BACK, 3.395, 3.50)
    courses(q, -4.65, portal-.50, 3.50, 5.25, 6, 1)
    courses(q, portal+.50, -edge, 3.50, 5.25, 6, 1)

    # Horizontal broken-joint parapet, with a projecting and weathered coping.
    for s in (FRONT, BACK-.36):
        courses(q, -4.65, 4.65, DECK, 6.29, 1, 13, s, s+.36)
        edges = cuts(q, -4.67, 4.67, 10)
        for x, y in zip(edges, edges[1:]):
            q.block("Coping_Drip", x, y, s-.093, s+.412, 6.29,
                    q.rng.uniform(6.412,6.439), .021)
    return portal


def build():
    output = HERE/"Bridge.glb"
    lights = HERE/"lights.json"
    if output.exists() or lights.exists():
        raise FileExistsError("Use a fresh destination for the bridge build")
    bpy.ops.wm.read_factory_settings(use_empty=True)
    q = Quarry()
    centre = masonry(q)
    stairs(q, centre)
    sources = lamps(q)
    obj = bpy.data.objects.new("BellCloseBridge", q.mesh())
    bpy.context.scene.collection.objects.link(obj)
    bpy.context.view_layer.objects.active = obj
    obj.select_set(True)
    # Only publish the binary once the decoded export passes the route checks.
    temporary = HERE/"Bridge.build.glb"
    if temporary.exists():
        raise FileExistsError(temporary)
    bpy.ops.export_scene.gltf(filepath=str(temporary), use_selection=True,
                              export_format='GLB', export_yup=True, export_animations=False,
                              export_texcoords=True, export_normals=True, export_materials='EXPORT')
    verify(temporary, sources)
    temporary.rename(output)
    with lights.open("x", encoding="utf-8") as file:
        json.dump(sources, file)
        file.write("\n")
    print(f"{q.blocks} closed solids, {len(q.faces)} triangles, {len(sources)} lights")


if __name__ == "__main__":
    build()
