"""Save and reopen a workshop-only child of the verified living street."""
import json
from pathlib import Path
import runpy
import sys
import unreal as u

sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parent))
import audit32 as audit
from activity32 import rebind
from finish32 import library
from paths32 import GEOMETRY,LIVING,NAMESPACE,OUT,STAGE,TEMPLATE,TOOLS,WORKSHOP,digest,write

LIB=u.EditorAssetLibrary
MESH=u.get_editor_subsystem(u.StaticMeshEditorSubsystem)
import_one=runpy.run_path(str(TOOLS/"DC016/Art/finishes.py"))["import_one"]
SHOP="Sutherland Shop"
BENCH="Sutherland Repair"
EXTRAS=("WorkshopBoards","WorkshopFittings")


def static(a):
    return a.get_component_by_class(u.StaticMeshComponent)


def slot_names(mesh):
    return [mesh.get_material(i).get_name() for i in range(len(mesh.get_editor_property("static_materials")))]


def palette(c):
    return {n:c.get_material(i) for i,n in enumerate(slot_names(c.get_editor_property("static_mesh")))}


def mesh_for(name,record):
    p=GEOMETRY/(name+".glb")
    if digest(p)!=record["sha"]:
        raise ValueError(f"{name} geometry revision changed")
    m=import_one(p,NAMESPACE+"/Models/"+name,u.StaticMesh)
    settings=MESH.get_nanite_settings(m)
    if settings.enabled:
        settings.enabled=False
        MESH.set_nanite_settings(m,settings,True)
        if not LIB.save_loaded_asset(m,False):
            raise RuntimeError(f"Nanite setting did not save for {name}")
    return m


def bind(c,m,materials):
    c.modify()
    if c.get_editor_property("static_mesh")!=m:
        c.set_static_mesh(m)
    c.set_editor_property("override_materials",[])
    bindings={}
    for i,name in enumerate(slot_names(m)):
        mat=materials[name]
        if not mat:
            raise RuntimeError(f"{m.get_name()} has no material for {name}")
        c.set_material(i,mat)
        bindings[name]=audit.path(mat)
    return bindings


def place(m,mats):
    a=audit.ACT.spawn_actor_from_object(m,u.Vector(220,1040,2),u.Rotator(yaw=90))
    a.set_actor_label("DC032 "+m.get_name())
    a.set_actor_enable_collision(False)
    c=static(a)
    c.set_collision_profile_name("NoCollision",True)
    return bind(c,m,mats)


def inspect(before,geometry,bindings,source_activity):
    saved=audit.survey()
    rows=saved["actors"]
    updated={name:d for name,d in rows.items() if name in before["actors"] and before["actors"][name]!=d}
    if {r["label"] for r in updated.values()}!={SHOP,BENCH} or before["actors"].keys()-rows.keys():
        raise RuntimeError(f"Unexpected actor changes: {[r['label'] for r in updated.values()]}")
    for name,row in updated.items():
        old=before["actors"][name]
        if any(v!=old[k] for k,v in row.items() if k!="components"):
            raise RuntimeError(f"Changed placement or collision on {row['label']}")
        for old_c,new_c in zip(old["components"],row["components"],strict=True):
            if any(v!=old_c[k] for k,v in new_c.items() if k not in ("mesh","materials")):
                raise RuntimeError(f"Changed component collision on {row['label']}")
    if {rows[n]["label"] for n in rows.keys()-before["actors"].keys()}!={"DC032 "+n for n in EXTRAS}:
        raise RuntimeError("Unexpected new actors")
    actual={}
    for label,expected in bindings.items():
        a=audit.one(label)
        c=static(a)
        m=c.get_editor_property("static_mesh")
        record={n:audit.path(v) for n,v in palette(c).items()}
        if record!=expected:
            raise RuntimeError(f"Reopened {label} materials differ: {record}")
        entry=dict(mesh=audit.path(m),materials=record,bounds=audit.bounds(a))
        if label.startswith("DC032 "):
            if (a.get_actor_enable_collision() or str(c.get_collision_profile_name())!="NoCollision" or
                c.get_collision_enabled()!=u.CollisionEnabled.NO_COLLISION):
                raise RuntimeError(f"Decorative collision on {label}")
            expected_bounds=geometry[label.removeprefix("DC032 ")]["bounds"]
            if max(abs(x-y) for r,s in zip(entry["bounds"],expected_bounds) for x,y in zip(r,s))>.25:
                raise RuntimeError(f"Import changed {label} bounds: {entry['bounds']}")
        if label!=BENCH and MESH.get_nanite_settings(m).enabled:
            raise RuntimeError(f"{label} keeps unwanted Nanite usage")
        actual[label]=entry
    activity=audit.verify_activity()
    for role,original in source_activity.items():
        if any(v!=activity[role][k] for k,v in original.items() if k!="sequence"):
            raise RuntimeError(f"Rebinding changed {role} clip timing or subject")
    return dict(level=WORKSHOP,source=LIVING,mode=saved["mode"],solids=saved["solids"],changed=actual,
                watch=next(r for r in rows.values() if r["label"]=="Sutherland MuirWatch"),
                lens=next(r for r in rows.values() if r["label"]=="Sutherland Lens"),
                rain=audit.verify_rain(),activity=activity,source_activity=source_activity,
                inherited_actors=len(before["actors"]))


def main():
    if Path(u.Paths.convert_relative_path_to_full(u.Paths.project_dir())).resolve()!=STAGE:
        raise RuntimeError("Wrong project")
    if LIB.does_directory_exist(NAMESPACE) or not audit.ED.load_level(LIVING):
        raise RuntimeError("Need the original living level and a fresh asset namespace")
    before=audit.survey()
    source_activity=audit.verify_activity()
    if (OUT/"Before.json").is_file():
        if before!=json.loads((OUT/"Before.json").read_bytes()):
            raise RuntimeError("Inherited actor survey changed between attempts")
    else:
        write("Before.json",before)
    geometry=json.loads((OUT/"Geometry.json").read_bytes())
    # Resolve inherited slots before creating any candidate packages.
    shop_mats=palette(static(audit.one(SHOP)))
    bench_mats=palette(static(audit.one(BENCH)))
    if "Wood_Oak" not in bench_mats:
        raise RuntimeError("Bench oak slot missing")
    if LIB.does_asset_exist(WORKSHOP):
        p=STAGE/"Content/WorkshopSutherlandPassage.umap"
        if digest(p)!=TEMPLATE or not audit.ED.load_level(WORKSHOP):
            raise RuntimeError("The first candidate is not the untouched template")
    elif not audit.ED.new_level_from_template(WORKSHOP,LIVING):
        raise RuntimeError("Level copy failed")
    current=audit.ED.get_current_level().get_path_name()
    if not current.startswith(WORKSHOP+"."):
        raise RuntimeError(f"Wrong active level: {current}")
    rebind()
    audit.verify_activity()
    mats=library()
    meshes={name:mesh_for(name,geo) for name,geo in geometry.items()}
    new_bindings={SHOP:bind(static(audit.one(SHOP)),meshes["WorkshopShell"],shop_mats|mats)}
    bench=static(audit.one(BENCH))
    new_bindings[BENCH]=bind(bench,bench.get_editor_property("static_mesh"),bench_mats|{"Wood_Oak":mats["BenchOak"]})
    for name in EXTRAS:
        new_bindings["DC032 "+name]=place(meshes[name],mats)
    if not audit.ED.save_current_level():
        raise RuntimeError("Workshop save failed")
    if not audit.ED.load_level(LIVING) or not audit.ED.load_level(WORKSHOP):
        raise RuntimeError("Workshop reopen failed")
    write("Workshop.json",inspect(before,geometry,new_bindings,source_activity))
    u.log("DC032 workshop reopened "+WORKSHOP)


if __name__=="__main__":
    main()
