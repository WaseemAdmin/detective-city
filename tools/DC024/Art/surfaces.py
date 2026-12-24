"""Private workshop surfaces. Keep the saved court's scanned wood and brass intact."""
from pathlib import Path
import unreal as ue
from finishes import import_one, LIB

ASSETS="/Game/MuirWorkshopAssets"
FINISHES="/Game/ClockmakerCourtAssets/Finishes/"
GRAPH=ue.MaterialEditingLibrary
P=ue.MaterialProperty


def new(name):
    asset=ue.AssetToolsHelpers.get_asset_tools().create_asset(name,ASSETS+"/Finishes",ue.Material,ue.MaterialFactoryNew())
    if not asset:
        raise RuntimeError("Material construction failed "+name)
    return asset


def assign(mat, prop, kind, output="", **props):
    node=GRAPH.create_material_expression(mat,kind,-360,-360+len(props)*120)
    for k,value in props.items():
        node.set_editor_property(k,value)
    if not GRAPH.connect_material_property(node,output,prop):
        raise RuntimeError("Unconnected material "+mat.get_name())
    return node


def save(mat):
    GRAPH.recompile_material(mat)
    if not LIB.save_loaded_asset(mat,False):
        raise RuntimeError("Failed to save "+mat.get_name())
    return mat


def matte(name,rgb,rough,glow=None):
    mat=new(name)
    assign(mat,P.MP_BASE_COLOR,ue.MaterialExpressionConstant3Vector,constant=ue.LinearColor(*rgb,1))
    assign(mat,P.MP_ROUGHNESS,ue.MaterialExpressionConstant,r=rough)
    if glow:
        assign(mat,P.MP_EMISSIVE_COLOR,ue.MaterialExpressionConstant3Vector,constant=ue.LinearColor(*glow,1))
    return save(mat)


def glass():
    file=Path("D:/Hackathon/Assets/DC024/Leaking018A/Leaking018A_2K-PNG_Displacement.png")
    wet=import_one(file,ASSETS+"/Runoff",ue.Texture2D)
    wet.set_editor_property("srgb",False)
    wet.set_editor_property("compression_settings",ue.TextureCompressionSettings.TC_MASKS)
    if not LIB.save_loaded_asset(wet,False):
        raise RuntimeError("Missing pane mask")
    mat=new("WetPane")
    mat.set_editor_property("blend_mode",ue.BlendMode.BLEND_TRANSLUCENT)
    mat.set_editor_property("shading_model",ue.MaterialShadingModel.MSM_UNLIT)
    # Only the outside surface is visible. Amplify the shallow 0..0.09 relief.
    assign(mat,P.MP_EMISSIVE_COLOR,ue.MaterialExpressionConstant3Vector,constant=ue.LinearColor(125,215,335,1))
    sample=GRAPH.create_material_expression(mat,ue.MaterialExpressionTextureSample,-940,230)
    sample.set_editor_property("texture",wet)
    sample.set_editor_property("sampler_type",ue.MaterialSamplerType.SAMPLERTYPE_MASKS)
    uv=GRAPH.create_material_expression(mat,ue.MaterialExpressionWorldPosition,-1550,270)
    coord=GRAPH.create_material_expression(mat,ue.MaterialExpressionCustom,-1280,260)
    coord.set_editor_property("code","return float2(Pos.x,-Pos.z)/180.0;")
    coord.set_editor_property("output_type",ue.CustomMaterialOutputType.CMOT_FLOAT2)
    GRAPH.add_custom_input(coord,"Pos")
    mul=GRAPH.create_material_expression(mat,ue.MaterialExpressionMultiply,-680,180)
    mul.set_editor_property("const_b",4.1)
    alpha=assign(mat,P.MP_OPACITY,ue.MaterialExpressionAdd,const_b=.09)
    for src,channel,dst,pin in ((uv,"",coord,"Pos"),(coord,"",sample,"UVs"),
                                (sample,"R",mul,"A"),(mul,"",alpha,"A")):
        if not GRAPH.connect_material_expressions(src,channel,dst,pin):
            raise RuntimeError("Incomplete pane graph")
    return save(mat)


def finishes():
    result={name:ue.load_asset(FINISHES+name) for name in
            ("Brass_Bright","Brass_Worn","Wood_Oak","Wood_Faded","Wood_Claret",
             "Iron_Forged","Glass_Clear","Glow_Mantle")}
    result.update(WetPane=glass(),Porcelain=matte("Enamel",(.71,.63,.49),.43),
                  Baize=matte("Baize",(.021,.097,.052),.87),
                  Lime=ue.load_asset("/Game/BellCloseAssets/Masonry/Stone_Smoke"),
                  Amber=matte("Window",(.46,.22,.07),.51,(590,266,77)))
    if not all(result.values()):
        raise RuntimeError("Incomplete material library")
    return result
