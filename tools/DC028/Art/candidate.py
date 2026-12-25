"""Preserve first and all its packages. Only the B level and B namespace may change."""
import json
from pathlib import Path
import sys
import unreal as ue

sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import stage
from private28 import TOOLS,STAGE,ART,REPORT,MAP,LEVEL,sha,write,check
from stage import LIB,EDITOR,MESH,ACTORS,import_one

B="/Game/BenchmarkBSutherlandPassage"
DEST="/Game/BenchmarkArtB"


def capture_parts():
    targets={}
    for a in ACTORS.get_all_level_actors():
        if isinstance(a,ue.StaticMeshActor):
            c=a.get_component_by_class(ue.StaticMeshComponent)
            mesh=c.get_editor_property("static_mesh")
            if mesh and mesh.get_name() in ("Freight","ShopRow","Voussoirs"):
                if mesh.get_name() in targets or a.actor_has_tag("MuirBlock"):
                    raise ValueError(a.get_actor_label())
                targets[mesh.get_name()]=c
    return targets


def replace(c,key,spec):
    src=ART/(key+".glb")
    assert sha(src)==spec["sha"]
    old=c.get_editor_property("static_mesh")
    palette={old.get_material(i).get_name():c.get_material(i) for i in range(c.get_num_materials())}
    obj=import_one(src,DEST+"/"+key,ue.StaticMesh)
    opts=MESH.get_nanite_settings(obj)
    if opts.enabled:
        opts.enabled=False
        MESH.set_nanite_settings(obj,opts,True)
        if not LIB.save_loaded_asset(obj,False):
            raise RuntimeError(key)
    c.modify()
    c.set_static_mesh(obj)
    c.set_editor_property("override_materials",[])
    bindings={}
    for i in range(c.get_num_materials()):
        name=obj.get_material(i).get_name()
        c.set_material(i,palette[name])
        bindings[name]=c.get_material(i).get_path_name()
    if key=="Library":
        for tag in ("Slot_Daniel_Coat","Slot_Daniel_Skin"):
            assert bindings[tag].endswith(".RemoveStandIn")
    return dict(mesh=obj.get_path_name(),slots=bindings,source=spec)


def moss(c):
    obj=c.get_editor_property("static_mesh")
    i,=[i for i in range(c.get_num_materials()) if obj.get_material(i).get_name()=="Moss"]
    source=c.get_material(i).get_path_name().split(".")[0]
    assert source=="/Game/BenchmarkArt/Surface/BM_Moss"
    mat=LIB.duplicate_asset(source,DEST+"/CopingMoss")
    usage=next(getattr(ue.MaterialUsage,k) for k in dir(ue.MaterialUsage) if k.upper().endswith("NANITE"))
    ue.MaterialEditingLibrary.set_base_material_usage(mat,usage,True)
    ue.MaterialEditingLibrary.recompile_material(mat)
    if not LIB.save_loaded_asset(mat,False):
        raise RuntimeError("Moss")
    c.modify()
    c.set_material(i,mat)
    return c.get_material(i).get_path_name()


def main():
    check()
    if Path(ue.Paths.convert_relative_path_to_full(ue.Paths.project_dir())).resolve()!=STAGE:
        raise ValueError("Wrong project")
    if LIB.does_asset_exist(B) or LIB.does_directory_exist(DEST) or not sha(MAP).startswith("9a7dbfbcf132"):
        raise ValueError("Wrong source or occupied B")
    if not EDITOR.new_level_from_template(B,LEVEL):
        raise RuntimeError("Copy")
    report=json.loads((REPORT/"Map.json").read_bytes())
    inputs=json.loads((ART/"Correction.json").read_bytes())
    targets=capture_parts()
    changes=report["assets"]
    changes["Voussoirs"]["slots"]["Moss"]=moss(targets["Voussoirs"])
    for src,key in (("ShopRow","Library"),("Freight","Haul")):
        changes[key]=replace(targets[src],key,inputs[key])
        ue.log("DC028 corrected "+key)
    stage.DEST=DEST
    mats={"Cask":LIB.load_asset("/Game/BenchmarkArt/Surface/BM_Cask")}
    changes["Consignment"]=stage.install("Consignment",inputs["Consignment"],mats)
    sys.path.insert(0,str(TOOLS/"DC028/Road"))
    import edges28
    report["edges"]=edges28.restore()
    report["level"]=B
    parts,report["solids"]=stage.survey()
    if set(parts)!={"Ascent","Setts28","Flags28"}:
        raise RuntimeError(list(parts))
    json.dumps(report,allow_nan=False)
    if not EDITOR.get_current_level().get_path_name().startswith(B+".") or not EDITOR.save_current_level():
        raise RuntimeError("B save")
    write(STAGE/"Saved/EvidenceB/Map.json",report)
    ue.log("DC028 saved "+B)


main()
