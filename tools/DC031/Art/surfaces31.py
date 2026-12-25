"""Finish the existing horse and cart assets on private copies of their materials."""
import runpy
import unreal as u
from paths31 import TOOLS,NAMESPACE

Graph=runpy.run_path(str(TOOLS/"DC019/Road/road.py"))["_WetGraph"]
LIB=u.EditorAssetLibrary
EDIT=u.MaterialEditingLibrary
P=u.MaterialProperty
ROOT=NAMESPACE+"/Finishes"

HAIR="""
float y=dot(Albedo,float3(.21,.72,.07));
float2 p=UV*float2(310.,42.);
float strand=sin(p.x+1.6*sin(p.y)+.65*sin(1.71*p.x+p.y*.46));
float locks=.94 + .12*sin(UV.x*62.+sin(p.y*.14));
float fade=saturate(1.-max(length(ddx(p)),length(ddy(p)))*1.3);
return Albedo*float3(.65,.61,.535)*(locks+.15*fade*strand);
"""
COAT="""
float gray=dot(Albedo,float3(.21,.72,.07));
float lightHair=smoothstep(.22,.65,gray);
float2 z=UV*float2(318.,56.);
float fade=1.-saturate(max(length(ddx(z)),length(ddy(z)))*1.3);
float w=sin(z.x+1.42*sin(z.y))*.13*fade;
return Albedo*lerp(float3(1.22,1.10,1.04),float3(.69,.66,.59),lightHair)*(1.+w);
"""
CART={
    "Keep_Canvas":(.91,.83,.66,.78),
    "Keep_Deal":(.78,.68,.542,.72),
    "Keep_Oak":(.94,.89,.81,.56),
    "RC22_Hame":(.86,.90,.97,.45),
    "RC22_Hide":(.91,.80,.71,.46),
    "RC22_Stud":(.69,.60,.47,.48),
}

def shade(label,origin,code,rough,skinned=False):
    base=origin
    while isinstance(base,u.MaterialInstanceConstant):
        base=base.get_editor_property("parent")
    if not isinstance(base,u.Material):
        raise ValueError(origin.get_path_name())
    key="/".join([ROOT,label])
    material=LIB.duplicate_asset(base.get_path_name().split(".")[0],key)
    if not material:
        raise RuntimeError(label)
    g=Graph(u,material)
    if code:
        source=EDIT.get_material_property_input_node(material,P.MP_BASE_COLOR)
        if not source:
            raise RuntimeError("Missing inherited albedo "+label)
        uv=g._node("TextureCoordinate",350,-530),""
        col=g._shader(label,code,3,750,-670,Albedo=(source,""),UV=uv)
        if not EDIT.connect_material_property(*col,P.MP_BASE_COLOR):
            raise RuntimeError(label+" base color")
    if rough:
        node=g._node("Constant",760,-290,r=rough)
        if not EDIT.connect_material_property(node,"",P.MP_ROUGHNESS):
            raise RuntimeError(label+" roughness")
    if skinned:
        EDIT.set_material_usage(material,u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
    EDIT.recompile_material(material)
    if not LIB.save_loaded_asset(material,False):
        raise RuntimeError(label)
    return material


def finishes(bound):
    out={}
    for key in ("Keep_Clyde","Keep_Mane","Keep_Tailored","Keep_Neighbours","Keep_Letter"):
        code={"Keep_Clyde":COAT,"Keep_Mane":HAIR}.get(key)
        rough={"Keep_Clyde":.61,"Keep_Mane":.83}.get(key)
        out[key]=shade(key,bound[key],code,rough,True)
    for key,(r,g,b,rough) in CART.items():
        code=f"return Albedo * float3({r},{g},{b}) * (.95+.065*sin(UV.y*92.+sin(UV.x*127.)));"
        out[key]=shade(key,bound[key],code,rough)
    return out
