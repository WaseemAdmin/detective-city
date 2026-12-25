"""One editor operation on a fresh lighting final. No materials are created or saved."""
from pathlib import Path
import sys
import unreal as u

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from survey29 import WORLD,ED,write,inspect,vector,check
from light29 import inventory
from freight29 import RATIO,SHIFT,measure
from editor import MAP,digest,B_HASH,FINAL,CLONE_HASH

TARGET="/Game/"+FINAL.stem


def configure(c):
    a=c.get_owner()
    if a.actor_has_tag("MuirBlock") or a.get_actor_label()!="Benchmark Consignment":
        raise RuntimeError("Unexpected cargo")
    if vector(a.get_actor_scale3d())!=[1.,1.,.51] or vector(a.get_actor_location())!=[0.,0.,0.]:
        raise RuntimeError("Unexpected original transform")
    # MuirMode filters the sweep to MuirBlock actors. Preserve the inherited profile.
    a.modify()
    # The source mesh already follows the grade. Discard both compensating B angles.
    a.set_actor_rotation(u.Rotator(pitch=0.,yaw=90.,roll=0.),True)
    a.set_actor_scale3d(u.Vector(RATIO,RATIO,RATIO))
    a.set_actor_location(u.Vector(*SHIFT),False,True)
    r=a.get_actor_rotation()
    if max(abs(r.pitch),abs(r.yaw-90),abs(r.roll))>.001:
        raise ValueError("Rotation")
    if vector(a.get_actor_scale3d())!=[RATIO]*3 or vector(a.get_actor_location())!=list(SHIFT[:2])+[round(SHIFT[2],4)]:
        raise ValueError("Transform")
    return a.get_name()


def main():
    check()
    fit=measure()
    if digest(FINAL)!=CLONE_HASH or digest(MAP)!=B_HASH:
        raise RuntimeError("Check original and destination")
    if not ED.load_level(TARGET):
        raise RuntimeError("Load failed")
    objects,solids=inventory()
    before=inspect()
    c,=objects["Consignment"]
    def collision():
        return dict(enabled=str(c.get_collision_enabled()),profile=str(c.get_collision_profile_name()),
                    actor=c.get_owner().get_actor_enable_collision(),blocker=c.get_owner().actor_has_tag("MuirBlock"))
    prior=collision()
    name=configure(c)
    current=collision()
    if prior!=current or current["blocker"]:
        raise RuntimeError("Collision change")
    u.log("DC029 cargo "+str(current))
    after=inspect()
    if before.keys()!=after.keys() or [k for k in before if before[k]!=after[k]]!=[name]:
        raise RuntimeError("Unexpected actor change")
    if before[name]["slots"]!=after[name]["slots"] or sorted(inventory()[1])!=sorted(solids):
        raise RuntimeError("Changed material or solids")
    if not ED.get_current_level().get_path_name().startswith(TARGET+".") or not ED.save_current_level():
        raise RuntimeError("Save failed")
    write("Final.json",dict(level=TARGET,source=WORLD,source_sha=B_HASH,actor=name,fit=fit,solids=solids,
                            collision=dict(before=prior,after=current),actors=after))
    u.log("DC029 final saved "+TARGET)


if __name__=="__main__":
    main()
