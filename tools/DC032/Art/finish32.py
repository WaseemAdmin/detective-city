"""Private PBR shader graphs. Albedo stays sRGB and roughness/normal remain linear."""
import runpy
import unreal as u
from paths32 import TOOLS,NAMESPACE

Graph=runpy.run_path(str(TOOLS/"DC019/Road/road.py"))["_WetGraph"]
LIB=u.EditorAssetLibrary
EDIT=u.MaterialEditingLibrary
P=u.MaterialProperty
S=u.MaterialSamplerType
FOLDER=NAMESPACE+"/Material"
WOOD="/Game/ClockmakerCourtAssets/Timber"
STONE="/Game/DuskAssets/Maps/stone_brick_wall_001"

WOOD_DYES={"PineHeart":(.53,.44,.34),"PineSap":(.60,.54,.43),"PineKnot":(.43,.36,.28),
           "PineWax":(.51,.43,.33),"RoughJoist":(.22,.197,.16),"BenchOak":(.46,.35,.245),
           "CherryCase":(.43,.297,.222)}
SOLIDS={"BoardGap":((.029,.022,.017),.91,0),
        "BlackNail":((.041,.033,.026),.68,.78),
        "BoneDial":((.67,.59,.45),.61,0),
        "LacquerTin":((.039,.062,.059),.47,.36),
        "GlazedStoneware":((.28,.25,.19),.38,0),
        "Ebony":((.017,.014,.011),.61,0),
        "BluedSteel":((.056,.073,.079),.41,.84),
        "OiledBrass":((.37,.237,.086),.42,.74)}


class Finish(Graph):
    def __init__(self,name):
        material=u.AssetToolsHelpers.get_asset_tools().create_asset(name,FOLDER,u.Material,u.MaterialFactoryNew())
        if not material:
            raise RuntimeError(name)
        super().__init__(u,material)

    def wire(self,key,node):
        if not EDIT.connect_material_property(*node,key):
            raise RuntimeError(str(key))

    def layer(self,key,description,code,channels,row,**pins):
        self.wire(key,self._shader(description,code,channels,-310,row,**pins))

    def finish(self):
        EDIT.recompile_material(self.mat)
        if not LIB.save_loaded_asset(self.mat,False):
            raise RuntimeError(self.mat.get_name())
        return self.mat


def load_maps(g,uv,root,kind):
    stem="weathered_planks" if kind=="wood" else "stone_brick_wall_001"
    res="4k" if kind=="wood" else "2k"
    output={}
    for channel,folder,sampler,row in (("diff","color",S.SAMPLERTYPE_COLOR,-570),
          ("nor_dx","normal",S.SAMPLERTYPE_NORMAL,-250),("rough","roughness" if kind=="wood" else "arm",S.SAMPLERTYPE_MASKS,100)):
        source=u.load_asset(f"{root}/{folder}/{stem}_{channel}_{res}")
        if not source or bool(source.get_editor_property("srgb"))!=(channel=="diff"):
            raise ValueError(f"{kind}: unsuitable {channel} texture")
        if channel=="nor_dx" and source.get_editor_property("flip_green_channel"):
            raise ValueError(f"{kind}: DX normal is already correctly oriented")
        output[channel]=g._sample(source,sampler,uv,-1130,row)
    return output


def timber(name,dye):
    g=Finish(name)
    pos=g._node("WorldPosition",-1940,320),""
    uv=g._node("TextureCoordinate",-2030,-620),""
    r=g._shader("Clear grain between original scan seams","""
float2 t=float2(.372 + frac(UV.y*.217)*.071,UV.x*.488+2.7*sin(.037*UV.y));
return t;
""",2,-1640,-530,UV=uv)
    m=load_maps(g,r,WOOD,"wood")
    floor=name.startswith("Pine")
    mask="""
float lane=50.+355.*smoothstep(588.,810.,Pos.y);
float footfall=(1.-smoothstep(22.,135.,abs(Pos.x-lane)))*(1.-.7*smoothstep(1030.,1515.,Pos.y));
float wear=.88+.16*footfall;
""" if floor else "float wear=1.;"
    g.layer(P.MP_BASE_COLOR,"Worn grain",mask+f"""
float grain=smoothstep(.04,.44,dot(Albedo,float3(.21,.72,.07)));
return Albedo*float3{dye}*(.75+.27*grain)*wear;
""",3,-590,Pos=pos,Albedo=m["diff"])
    rough=".30+.52*R.r" if floor else ".32+.51*R.r"
    g.layer(P.MP_ROUGHNESS,"Wax and abraded grain",f"return clamp({rough},.415,.81);",1,-230,R=m["rough"])
    g.layer(P.MP_NORMAL,"Relief along the grain",
            "return normalize(float3(.64*N.y,.64*N.x,max(.57,N.z)));",3,120,N=m["nor_dx"])
    return g.finish()


def limewash():
    g=Finish("Limewash")
    pos=g._node("WorldPosition",-1910,-620),""
    vertex=g._node("VertexNormalWS",-2100,-300)
    normal=g._node("VertexInterpolator",-1910,-300)
    if not EDIT.connect_material_expressions(vertex,"",normal,""):
        raise RuntimeError("Could not interpolate the wall normal")
    uv=g._shader("Masonry survey 250 cm",
                 "return float2(abs(Axis.x)>.52 ? Pos.y : -Pos.x,-Pos.z)/250.;",
                 2,-1610,-490,Pos=pos,Axis=(normal,""))
    m=load_maps(g,uv,STONE,"stone")
    wear=g._shader("Wear on lower wall and plaster cracks","""
float noise=.49+.17*sin(.023*W.y+.035*W.x)+.11*sin(.129*W.z+.056*W.y)+.08*cos(.19*W.x+.041*W.z);
float edge=1.-smoothstep(130.,167.,W.z);
return smoothstep(.605,.835,noise+.17*edge);
""",1,-840,130,W=pos)
    g.layer(P.MP_BASE_COLOR,"Soot in limewash","""
float shade=.93+.053*sin(W.y*.055+W.z*.037)+.033*sin(W.x*.093)*cos(W.z*.153);
return lerp(float3(.43,.429,.373)*shade,Stone*float3(.63,.60,.532),.92*Wear);
""",3,-610,Stone=m["diff"],Wear=wear,W=pos)
    g.layer(P.MP_NORMAL,"Lime and exposed mortar",
            "return normalize(float3(N.xy*(.14+.62*Wear),max(N.z,.54)));",
            3,-190,N=m["nor_dx"],Wear=wear)
    g.layer(P.MP_ROUGHNESS,"Dry wall","return lerp(.84,R.r,.68*Wear);",1,150,R=m["rough"],Wear=wear)
    return g.finish()


def solid(name,spec):
    g=Finish(name)
    rgb,rough,metal=spec
    g.wire(P.MP_BASE_COLOR,(g._node("Constant3Vector",-715,-360,constant=u.LinearColor(*rgb,1)),""))
    g.wire(P.MP_ROUGHNESS,(g._node("Constant",-720,-95,r=rough),""))
    g.wire(P.MP_METALLIC,(g._node("Constant",-720,150,r=metal),""))
    return g.finish()


def library():
    mats={n:timber(n,c) for n,c in WOOD_DYES.items()}
    mats.update({n:solid(n,s) for n,s in SOLIDS.items()})
    mats["Lime"]=limewash()
    return mats
