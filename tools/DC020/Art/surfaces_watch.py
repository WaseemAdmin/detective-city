"""Local WatchClose material instances and wet-sett response for the lower view."""
from pathlib import Path
import runpy

import unreal as ue

from finishes import GRAPH, LIB, TOOLS
from vapour import Treatment, MP

ROOT = "/Game/WatchCloseAssets"
ROAD = Path(__file__).resolve().parents[2] / "DC019/Road"


def save_new(asset):
    if not asset.get_path_name().startswith(ROOT + "/") or not LIB.save_loaded_asset(asset, False):
        raise RuntimeError(f"Unable to save WatchClose asset {asset}")


class CabinetBack(Treatment):
    def __init__(self):
        self.material = TOOLS.create_asset("FrenchPolish", ROOT+"/Shop", ue.Material, ue.MaterialFactoryNew())
        if not self.material:
            raise RuntimeError("Missing new shop material")
        self.index = 0

    def finish(self):
        GRAPH.recompile_material(self.material)
        save_new(self.material)
        return self.material

    def build(self):
        # Warm the backboard only. The original glass, hands and dials keep their contrast.
        world = self.expr("WorldPosition")
        grain = self.noise(self.mul(world, self.rgb(.22, 1.4, .11)), 11., 2)
        level = self.saturate(self.add(self.mul(self.axis(world, 2), .007), -.60))
        light = self.add(self.add(self.mul(level, .80), .21), self.mul(grain, .24))
        self.output(self.mul(light, self.rgb(417, 174, 42)), MP.MP_EMISSIVE_COLOR)
        return self.solid((.184, .067, .021), .56, .26)


def puddles(lamps):
    optics = runpy.run_path(str(ROAD / "sett_optics.py"))
    # Extend the same drainage field into the close foreground. Preserve the shelter mask.
    basins = [(-147, 238, 141, 49), (-12, 175, 102, 39), (166, 69, 95, 52),
              (-183, 46, 80, 26), (72, -145, 88, 42)]
    field = "\n".join(f"pool = max(pool, 1.0 - length((q - float2({x},{y})) / float2({a},{b})));"
                      for x, y, a, b in basins)
    start = "float pool = 0;"
    if optics["FILM"].count(start) != 1:
        raise RuntimeError("Unexpected DC019 film")
    optics["FILM"] = optics["FILM"].replace(start, start + "\n" + field)
    optics["LIGHT"] = optics["reflected_light"](lamps)
    return optics


def road_surface(actors, window_lights):
    road = runpy.run_path(str(ROAD / "road.py"))
    actor, = [a for a in actors.get_all_level_actors() if a.get_actor_label() == "Worn granite courses"]
    part = actor.get_component_by_class(ue.StaticMeshComponent)
    slots = {part.get_material(i).get_name(): i for i in range(part.get_num_materials())}
    if set(slots) != {"Film_" + key for key in road["_FINISHES"]}:
        raise RuntimeError(f"Unexpected road materials {slots}")
    scans = road["_scans"](ue)
    shader = puddles(road["_lamps"]() + window_lights)
    for key, finish in road["_FINISHES"].items():
        mat = TOOLS.create_asset("Wet_" + key, ROOT + "/Street", ue.Material, ue.MaterialFactoryNew())
        if not mat:
            raise RuntimeError("Cannot create material for " + key)
        road["_WetGraph"](ue, mat).build(scans, shader, *finish)
        save_new(mat)
        part.set_material(slots["Film_" + key], mat)
    ue.log(f"DC020 four road finishes, shop reflections {window_lights}")
