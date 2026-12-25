"""Persist the collision override on the five new rein rail pieces only."""
from pathlib import Path
import sys
import unreal as u

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from reopen31 import audit,matches,ACT,ED,LIVING,SOURCE,stage,survey

NAMES=("Left upright","Right upright","Rail","Left rein cleat","Right rein cleat")


def main():
    stage()
    if not ED.load_level(LIVING):
        raise RuntimeError("Reopen current")
    old=survey()["solids"]
    for name in NAMES:
        a=matches("DC031 "+name)
        c=a.get_component_by_class(u.StaticMeshComponent)
        if a.actor_has_tag("MuirBlock") or c.get_editor_property("static_mesh").get_path_name()!="/Engine/BasicShapes/Cube.Cube":
            raise ValueError(f"Unexpected rein rail part {name}")
        a.modify()
        c.modify()
        c.set_collision_profile_name("NoCollision",True)
        a.set_actor_enable_collision(False)
        if a.get_actor_enable_collision() or c.get_collision_enabled()!=u.CollisionEnabled.NO_COLLISION:
            raise RuntimeError(name)
    if sorted(survey()["solids"])!=sorted(old) or not ED.save_current_level():
        raise RuntimeError("Rein rail correction save")
    if not ED.load_level(SOURCE):
        raise RuntimeError("Unload living map")
    audit("Final.json",require_rail_disabled=True)

if __name__=="__main__":
    main()
