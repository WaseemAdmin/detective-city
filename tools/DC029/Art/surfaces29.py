"""Private materials, using only the surveys and timber already present in B."""
from pathlib import Path
import runpy
import unreal as u
from survey29 import ROOT

Graph=runpy.run_path(str(Path(__file__).resolve().parents[2]/"DC019/Road/road.py"))["_WetGraph"]
LIB=u.EditorAssetLibrary
EDIT=u.MaterialEditingLibrary
P=u.MaterialProperty
S=u.MaterialSamplerType
COLOR=S.SAMPLERTYPE_COLOR
NORMAL=S.SAMPLERTYPE_NORMAL
MASK=S.SAMPLERTYPE_MASKS


class Finish(Graph):
    def __init__(self,name):
        m=u.AssetToolsHelpers.get_asset_tools().create_asset(name,ROOT,u.Material,u.MaterialFactoryNew())
        if not m:
            raise RuntimeError(name)
        super().__init__(u,m)

    def wire(self,prop,signal):
        if not EDIT.connect_material_property(*signal,prop):
            raise RuntimeError(str(prop))

    def layer(self,prop,title,body,channels,row,**pins):
        self.wire(prop,self._shader(title,body,channels,-350,row,**pins))

    def finish(self):
        flag=next(getattr(u.MaterialUsage,n) for n in dir(u.MaterialUsage) if n.upper().endswith("NANITE"))
        EDIT.set_base_material_usage(self.mat,flag,True)
        EDIT.recompile_material(self.mat)
        if not LIB.save_loaded_asset(self.mat,False):
            raise RuntimeError(self.mat.get_name())
        return self.mat


# Joints fill before crowns. Lateral fall and uneven wheel tracks collect water
# from the same world coordinates on all four sections of the carriageway.
WATER="""
float x=Pos.x, y=abs(Pos.y);
float rim=(y-249.+17.*sin(.022*x))/42.;
float rut=(y-93.+8.*sin(.032*x+.017*Pos.y))/34.;
float run=.15*sin(x*.047+Pos.y*.022)+.11*cos(Pos.y*.049-x*.016)
         +.065*sin(x*.133+Pos.y*.101);
float threshold=.31+.40*exp(-rim*rim)+.24*exp(-rut*rut)+run;
return smoothstep(-.105,.125,threshold-Ht);
"""


def paving(flags):
    name,scan,low,span=("Flags28","rectangular_paving",.554025,.061235) if flags else (
        "Setts28","cobblestone_pavement",.526421,.175952)
    g=Finish("Landing" if flags else "RainCourses")
    pos=g._node("WorldPosition",-2450,300),""
    # Same mapping across the raised overlay and inherited threshold.
    uv=(g._shader("Flag survey","""
return float2(Pos.y+400.+1.35*sin(.019*Pos.x)+.42*sin(.043*Pos.y),
1100.-Pos.x+1.8*sin(Pos.y*.018+Pos.x*.006))/200.;
""",2,-2100,0,Pos=pos) if flags else (g._node("TextureCoordinate",-2090,0),""))

    def read(channel,kind,row):
        asset=u.load_asset(f"/Game/DC028Road/{name}/{channel}/{scan}_{channel}_4k")
        if not asset:
            raise RuntimeError(channel)
        return g._sample(asset,kind,uv,-1690,row)

    color=read("diff",COLOR,-870)
    rough=read("rough",MASK,-490)[0],"R"
    detail=read("nor_dx",NORMAL,-90)
    height=read("disp",MASK,260)[0],"R"
    relief=g._shader("Height range",f"return saturate((D-{low})/{span});",1,-1300,360,D=height)
    film=g._shader("Standing water",WATER,1,-935,270,Pos=pos,Ht=relief)
    tint="float3(.46,.555,.65)" if flags else "float3(.57,.635,.726)"
    g.layer(P.MP_BASE_COLOR,"Mineral",f"""
float mottling=.97+.075*sin(.021*Pos.x+.053*Pos.y)+.07*sin(.059*Pos.x-.025*Pos.y);
return Stone*{tint}*mottling*(.83+.24*Ht)*(1.-.33*Wet);
""",3,-900,Stone=color,Pos=pos,Ht=relief,Wet=film)
    matte=".18+.26*R" if flags else ".31+.38*(R-.9)"
    g.layer(P.MP_ROUGHNESS,"Damp grain",f"""
return lerp(clamp({matte}-.08*Ht,.18,.52),{.13 if flags else .082},Wet);
""",1,-510,R=rough,Ht=relief,Wet=film)
    g.layer(P.MP_NORMAL,"Meniscus","return normalize(float3(N.xy*lerp(.83,.105,Wet),max(.44,N.z)));",
            3,-150,N=detail,Wet=film)
    return g.finish()


def hardwood(key,tint):
    g=Finish(key)
    uv=g._node("TextureCoordinate",-1990,-90),""
    pos=g._node("WorldPosition",-2010,410),""
    strip=g._shader("Continuous grain","return float2(.407+Board.y*.073,Board.x*.47);",2,-1680,40,Board=uv)

    def read(folder,channel,sample,row):
        tex=u.load_asset("/Game/ClockmakerCourtAssets/Timber/"+folder+"/weathered_planks_"+channel+"_4k")
        return g._sample(tex,sample,strip,-1190,row)

    base=read("color","diff",COLOR,-650)
    detail=read("normal","nor_dx",NORMAL,-170)
    matte=read("roughness","rough",MASK,240)
    g.layer(P.MP_BASE_COLOR,"Faded varnish",f"""
float dye=.94+.085*sin(.066*Pos.x+.017*Pos.z)+.045*sin(.171*Pos.z);
return max(float3(.006,.004,.003),Wood*float3{tint}*dye);
""",3,-660,Wood=base,Pos=pos)
    g.layer(P.MP_NORMAL,"Board pores","return normalize(float3(.73*N.y,.73*N.x,max(.6,N.z)));",3,-215,N=detail)
    g.layer(P.MP_ROUGHNESS,"Wax and splash","return clamp(.24+.43*R.r-.11*(1.-smoothstep(20.,121.,Pos.z)),.23,.65);",
            1,120,R=matte,Pos=pos)
    return g.finish()


def gold():
    # The original name occupies its own triangles at Y487.4, X337..664.
    # Bring the cast letters onto the face of the new fascia. Leave the dial in place.
    g=Finish("Signwriting")
    pos=g._node("WorldPosition",-1200,-130),""
    g.layer(P.MP_WORLD_POSITION_OFFSET,"Fascia clearance","""
bool nameplate=abs(Pos.y-487.4)<.18 && Pos.x>330. && Pos.x<670. && Pos.z>329. && Pos.z<359.;
return nameplate ? float3(0.,-36.5,-35.) : float3(0.,0.,0.);
""",3,-580,Pos=pos)
    g.wire(P.MP_BASE_COLOR,(g._node("Constant3Vector",-770,-280,constant=u.LinearColor(.87,.56,.24,1)),""))
    g.wire(P.MP_METALLIC,(g._node("Constant",-720,20,r=.57),""))
    g.wire(P.MP_ROUGHNESS,(g._node("Constant",-660,160,r=.396),""))
    g.layer(P.MP_EMISSIVE_COLOR,"Letter visibility","""
return (Pos.x>330. && Pos.z>290. && Pos.z<359. && Pos.y>447.) ?
float3(235.,157.,74.) : float3(0.,0.,0.);
""",3,350,Pos=pos)
    return g.finish()


def mantle():
    g=Finish("AmberMantle")
    uv=g._node("TextureCoordinate",-1000,-220),""
    g.layer(P.MP_EMISSIVE_COLOR,"Frosted burner","""
float2 t=(UV-.5)*float2(5.,2.8);
float heat=exp(-dot(t,t));
return float3(605.,207.,41.)+heat*float3(4560.,2170.,620.);
""",3,-460,UV=uv)
    return g.finish()
