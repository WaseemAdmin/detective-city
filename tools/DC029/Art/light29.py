"""Build the lighting study on the isolated template and save only new packages."""
from pathlib import Path
import json
import sys
import unreal as u

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from survey29 import ACT,ED,ROOT,SRC,WORLD,HOME,STAGE,check,inspect,write
from dusk29 import light,move
from surfaces29 import LIB,hardwood,gold,paving,mantle


def inventory():
    solids=[]
    objects={}
    for a in ACT.get_all_level_actors():
        if not isinstance(a,u.StaticMeshActor):
            continue
        if a.actor_has_tag("MuirBlock"):
            p=a.get_actor_location()
            s=a.get_actor_scale3d()
            solids.append([a.get_actor_label().removeprefix("Muir collision "),p.x,p.y,p.z,
                           round(s.x*100,3),round(s.y*100,3),round(s.z*100,3)])
            continue
        c=a.get_component_by_class(u.StaticMeshComponent)
        obj=c.get_editor_property("static_mesh")
        if obj:
            objects.setdefault(obj.get_name(),[]).append(c)
    old=STAGE.parents[1]/"DC028/Stage/Saved/EvidenceB/Map.json"
    if len(solids)!=31 or sorted(solids)!=sorted(json.loads(old.read_bytes())["solids"]):
        raise ValueError("Blocker drift")
    return objects,solids


def bind(c,source,mat):
    slot,=[i for i,m in enumerate(c.get_materials()) if m and m.get_name()==source]
    c.modify()
    c.set_material(slot,mat)
    if c.get_material(slot)!=mat:
        raise ValueError(source)


def fascia(finish):
    # The old brass name is at Y487.4, facing down the lane. The sign face
    # sits 0.6 cm behind the displaced glyphs and clears the clock bracket.
    box=LIB.load_asset("/Engine/BasicShapes/Cube")
    brass=LIB.load_asset("/Game/ClockmakerCourtAssets/Finishes/Brass_Worn")
    for title,y,z,w,d,height,mat in (("Back",468,309,372,33,52,finish),
                                     ("Upper",451,333,376,5,2,brass),
                                     ("Lower",451,285,376,5,2,brass)):
        a=ACT.spawn_actor_from_object(box,u.Vector(500,y,z),u.Rotator())
        a.set_actor_label("Sutherland fascia "+title)
        a.set_actor_scale3d(u.Vector(w/100,d/100,height/100))
        c=a.get_component_by_class(u.StaticMeshComponent)
        c.set_collision_enabled(u.CollisionEnabled.NO_COLLISION)
        c.set_material(0,mat)


def clearance(objects):
    # Move the pavement pair downhill, still behind the inaccessible kerb.
    coop,=objects["Coopers"]
    move(coop.get_owner(),(-114.,17.,-4.56))
    # Keep the entire footprint occupied. Reduce the height of the stock
    # and pitch the base back to the .04 X + .015 Y plane after scaling.
    c,=objects["Consignment"]
    a=c.get_owner()
    if abs(a.get_actor_rotation().yaw-90.)>.1:
        raise ValueError("Freight axes")
    a.modify()
    a.set_actor_scale3d(u.Vector(1,1,.51))
    a.set_actor_rotation(u.Rotator(pitch=.421,yaw=90,roll=1.123),True)


def finish_street(objects):
    road=paving(False)
    flag=paving(True)
    for name in ("Setts28","West28","Rise28","Far28"):
        c,=objects[name]
        bind(c,"M_Setts28",road)
    bind(objects["Flags28"][0],"M_Flags28",flag)
    library,=objects["Library"]
    bind(library,"WornFlags",flag)
    bind(library,"Gold",gold())
    cabinet,=objects["Cabinet"]
    for key,dye in (("Bole",(.56,.196,.137)),("Rim",(1.13,.599,.31)),
                    ("Heartwood",(.86,.344,.191)),("Reveal",(.268,.201,.15))):
        board=hardwood(key,dye)
        bind(cabinet,"BM_"+key,board)
    fascia(board)
    warm=mantle()
    for c in [library,*objects["Cube"]]:
        if any(m and m.get_name()=="GasMantle" for m in c.get_materials()):
            bind(c,"GasMantle",warm)
    if sum(m.get_name()=="RemoveStandIn" for m in library.get_materials())!=4:
        raise RuntimeError("Stand-in slots")


def main():
    check()
    if LIB.does_asset_exist(WORLD) or LIB.does_directory_exist(ROOT):
        raise FileExistsError(WORLD)
    if not ED.new_level_from_template(WORLD,SRC):
        raise RuntimeError(SRC)
    objects,solids=inventory()
    light()
    clearance(objects)
    u.log("DC029 set lighting and stair clearance")
    finish_street(objects)
    _,solids=inventory()
    after=inspect()
    materials=list(LIB.list_assets(ROOT,True,False))
    if not ED.get_current_level().get_path_name().startswith(WORLD+".") or not ED.save_current_level():
        raise RuntimeError("Level save failed")
    write("Map.json",dict(level=WORLD,source=SRC,solids=solids,materials=materials,actors=after))
    u.log("DC029 map saved "+WORLD)

if __name__=="__main__":
    main()
