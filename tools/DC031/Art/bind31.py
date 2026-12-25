"""Audit material parameters and restore full instance chains in the isolated street."""
import unreal as u
from paths31 import NAMESPACE
from survey31 import LIB

EDIT=u.MaterialEditingLibrary
SURFACE=NAMESPACE+"/Finishes"
RECOVER=SURFACE+"/Restored"
CAST={"Keep_Clyde","Keep_Mane","Keep_Tailored","Keep_Neighbours","Keep_Letter"}
CART={"Keep_Canvas","Keep_Deal","Keep_Oak","RC22_Hame","RC22_Hide","RC22_Stud"}

def path(obj):
    return obj.get_path_name() if obj else None


def parent(mat):
    return mat.get_editor_property("parent") if isinstance(mat,u.MaterialInstanceConstant) else None


def base(mat):
    while (p:=parent(mat)) is not None:
        mat=p
    if not isinstance(mat,u.Material):
        raise ValueError(f"Unknown material graph {path(mat)}")
    return mat


def vector(v):
    return [v.r,v.g,v.b,v.a] if v is not None else None


def parameters(mat):
    if not isinstance(mat,u.MaterialInstanceConstant):
        return {}
    return {
        "textures": {str(n):path(EDIT.get_material_instance_texture_parameter_value(mat,n))
                     for n in EDIT.get_texture_parameter_names(mat)},
        "scalars": {str(n):EDIT.get_material_instance_scalar_parameter_value(mat,n)
                    for n in EDIT.get_scalar_parameter_names(mat)},
        "vectors": {str(n):vector(EDIT.get_material_instance_vector_parameter_value(mat,n))
                    for n in EDIT.get_vector_parameter_names(mat)},
    }


def describe(mat):
    root=base(mat)
    return dict(asset=path(mat),kind=mat.get_class().get_name(),parent=path(parent(mat)),
                base=path(root),textures=sorted({path(t) for t in EDIT.get_used_textures(root) if t}),
                skeletal=bool(root.get_editor_property("used_with_skeletal_mesh")),
                parameters=parameters(mat))


def clone_layers(origin,new_base,folder):
    first=parent(origin)
    if first is None:
        return new_base
    replacement=clone_layers(first,new_base,folder+"/Parent")
    asset=LIB.duplicate_asset(path(origin).split(".")[0],folder+"/"+origin.get_name())
    if not isinstance(asset,u.MaterialInstanceConstant):
        raise RuntimeError(f"No instance clone at {folder}")
    EDIT.set_material_instance_parent(asset,replacement)
    EDIT.update_material_instance(asset)
    if parameters(asset)!=parameters(origin) or not LIB.save_loaded_asset(asset,False):
        raise RuntimeError(f"Material parameters changed on {path(origin)}")
    return asset


def restore(original,derived,key):
    info=describe(original)
    current=describe(derived)
    if not path(derived).startswith(SURFACE+"/") or not isinstance(derived,u.Material):
        raise RuntimeError(f"Unexpected new material {path(derived)}")
    if len(info["textures"]) and not set(info["textures"])<=set(current["textures"]):
        raise RuntimeError(f"Missing inherited base textures {key}")
    if key in CAST and not current["skeletal"]:
        EDIT.set_material_usage(derived,u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
        EDIT.recompile_material(derived)
        if not LIB.save_loaded_asset(derived,False):
            raise RuntimeError(key)
    result=clone_layers(original,derived,RECOVER+"/"+key)
    if describe(result)["parameters"]!=info["parameters"]:
        raise RuntimeError(f"Failed to restore {key}")
    u.log(f"DC031 material {key} {info['kind']} -> {result.get_class().get_name()} "
          f"texture parameters {info['parameters'].get('textures',{})}")
    return result
