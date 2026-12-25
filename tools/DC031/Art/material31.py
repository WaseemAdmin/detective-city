"""Repair only the selected DC031 mesh assets and map material bindings."""
from pathlib import Path
import sys
import unreal as u

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
from paths31 import OUT,LIVING,SOURCE,write
from build31 import LIB,ED,cart_actor,stage,verify_rain
from reopen31 import audit,matches
from bind31 import CAST,CART,SURFACE,describe,restore,path

STATIC=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
ROLES=("Horse","Residents")
RAIL=("Left upright","Right upright","Rail","Left rein cleat","Right rein cleat")

def asset_settings(mesh):
    if isinstance(mesh,u.StaticMesh):
        return STATIC.get_nanite_settings(mesh)
    if isinstance(mesh,u.SkeletalMesh):
        return mesh.get_editor_property("nanite_settings")
    raise TypeError(path(mesh))


def disable(mesh):
    if not path(mesh).startswith("/Game/DC031/"):
        raise ValueError(f"Refusing inherited {path(mesh)}")
    settings=asset_settings(mesh)
    enabled=bool(settings.enabled)
    if enabled:
        mesh.modify()
        settings.enabled=False
        if isinstance(mesh,u.StaticMesh):
            STATIC.set_nanite_settings(mesh,settings,True)
        else:
            mesh.set_editor_property("nanite_settings",settings)
    if asset_settings(mesh).enabled:
        raise RuntimeError(f"Nanite still active on {path(mesh)}")
    return enabled


def components():
    cart=matches("DC031 Parked Cart").get_component_by_class(u.StaticMeshComponent)
    cast={r:matches("DC031 "+r).get_component_by_class(u.SkeletalMeshComponent) for r in ROLES}
    return cart,cast


def bind_cast(c,mats):
    asset=c.get_skeletal_mesh_asset()
    entries=list(asset.get_editor_property("materials"))
    expected=[]
    for i,entry in enumerate(entries):
        name=str(entry.get_editor_property("material_slot_name"))
        expected.append(mats[name])
        if c.get_material(i).get_name()!=name:
            raise RuntimeError(f"Unexpected active cast slot {name}")
    changed=any(path(s.get_editor_property("material_interface"))!=path(m) for s,m in zip(entries,expected,strict=True))
    enabled=disable(asset)
    if changed:
        asset.modify()
        for entry,material in zip(entries,expected,strict=True):
            entry.set_editor_property("material_interface",material)
        asset.set_editor_property("materials",entries)
    if (changed or enabled) and not LIB.save_loaded_asset(asset,False):
        raise RuntimeError(f"Could not save {path(asset)}")
    return enabled,[path(m) for m in expected]


def bind_cart(c,mats):
    mesh=c.get_editor_property("static_mesh")
    enabled=disable(mesh)
    if enabled and not LIB.save_loaded_asset(mesh,False):
        raise RuntimeError("Save cart mesh with Nanite disabled")
    c.modify()
    expected=[]
    for i in range(c.get_num_materials()):
        key=mesh.get_material(i).get_name()
        m=mats.get(key,c.get_material(i))
        c.set_material(i,m)
        expected.append(path(m))
    return enabled,expected


def rebind_rail(mats):
    result={}
    for label in RAIL:
        a=matches("DC031 "+label)
        c=a.get_component_by_class(u.StaticMeshComponent)
        key="RC22_Hame" if "cleat" in label else "Keep_Oak"
        c.modify()
        c.set_material(0,mats[key])
        result[label]=path(mats[key])
    return result


def verify_bindings(expected,rail):
    cart,cast=components()
    c={"Cart":cart,**cast}
    for key,slots in expected.items():
        comp=c[key]
        mesh=comp.get_editor_property("static_mesh") if key=="Cart" else comp.get_skeletal_mesh_asset()
        if bool(asset_settings(mesh).enabled) or [path(m) for m in comp.get_materials()]!=slots:
            raise RuntimeError(f"Reopened bindings or Nanite changed on {key}")
    for label,p in rail.items():
        a=matches("DC031 "+label)
        if path(a.get_component_by_class(u.StaticMeshComponent).get_material(0))!=p:
            raise RuntimeError(label)


def main():
    stage()
    if not ED.load_level(SOURCE):
        raise RuntimeError("Open approved source")
    _,_,materials=cart_actor()
    if not ED.load_level(LIVING):
        raise RuntimeError("Open saved living map")
    cart,cast=components()
    keys=sorted(CART|CAST)
    derived={k:LIB.load_asset(SURFACE+"/"+k) for k in keys}
    before={k:dict(source=describe(materials[k]),current=describe(derived[k])) for k in keys}
    write("MaterialBefore.json",before)
    matt={k:restore(materials[k],derived[k],k) for k in keys}
    states={}
    expected={}
    states["Cart"],expected["Cart"]=bind_cart(cart,matt)
    for role,comp in cast.items():
        states[role],expected[role]=bind_cast(comp,matt)
    rail=rebind_rail(matt)
    if not ED.save_current_level() or not ED.load_level(SOURCE):
        raise RuntimeError("Save isolated material bindings")
    audit("MaterialFinal.json",require_rail_disabled=True)
    verify_bindings(expected,rail)
    write("MaterialBindings.json",dict(nanite_before=states,nanite_after=dict.fromkeys(states,False),
                                      rebound=expected,rail=rail,resolved={k:describe(m) for k,m in matt.items()}))
    u.log("DC031 material recovery verified")

if __name__=="__main__":
    main()
