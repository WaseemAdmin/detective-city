"""Private material library. Linear masks, DirectX normals in UE, sRGB albedo."""
import unreal as ue
from private28 import DEST,CASK,LAMP
from finishes import import_one,LIB
from weather import Finish,save,P,S

EDIT=ue.MaterialEditingLibrary


def fresh(key):
    m=ue.AssetToolsHelpers.get_asset_tools().create_asset("BM_"+key,DEST+"/Surface",ue.Material,ue.MaterialFactoryNew())
    if not m:
        raise ValueError(key)
    return Finish(ue,m)


def output(g,p,socket):
    if not EDIT.connect_material_property(*socket,p):
        raise ValueError(p)


def grain(key,tint):
    g=fresh(key)
    uv=g._node("TextureCoordinate",-1230,200),""
    crop=g._shader("Timber strip", "return float2(.41+frac(Board.y*3.)*.076,Board.x*.5);",2,-965,100,Board=uv)
    def read(folder,channel,sampler,row):
        asset=ue.load_asset("/Game/ClockmakerCourtAssets/Timber/"+folder+"/weathered_planks_"+channel+"_4k")
        return g._sample(asset,sampler,crop,-593,row)
    rgb=read("color","diff",S.SAMPLERTYPE_COLOR,-503)
    n=read("normal","nor_dx",S.SAMPLERTYPE_NORMAL,-90)
    rough=read("roughness","rough",S.SAMPLERTYPE_MASKS,247)
    g.layer(P.MP_BASE_COLOR,"Stain",f"return max(float3(.009,.004,.003),Albedo*float3{tint});",3,-590,Albedo=rgb)
    g.layer(P.MP_NORMAL,"Planing","return normalize(float3(.58*B.y,.58*B.x,max(B.z,.5)));",3,-150,B=n)
    g.layer(P.MP_ROUGHNESS,"Wax","return clamp(.41*R.r+.115,.21,.53);",1,120,R=rough)
    return save(g.mat)


def prop(name,base):
    g=fresh(name)
    uv=g._node("TextureCoordinate",-1350,120),""
    for channel,kind,sampler,row in (("diff","TC_DEFAULT",S.SAMPLERTYPE_COLOR,-550),
                                    ("nor_gl","TC_NORMALMAP",S.SAMPLERTYPE_NORMAL,-90),
                                    ("arm","TC_MASKS",S.SAMPLERTYPE_MASKS,256)):
        path=base.parent/(base.name+"_"+channel+"_2k.jpg")
        tex=import_one(path,DEST+"/Objects/"+name+"/"+channel,ue.Texture2D)
        tex.set_editor_property("compression_settings",getattr(ue.TextureCompressionSettings,kind))
        tex.set_editor_property("srgb",channel=="diff")
        if channel=="nor_gl":
            tex.set_editor_property("flip_green_channel",True)
        if not LIB.save_loaded_asset(tex,False):
            raise ValueError(path)
        socket=g._sample(tex,sampler,uv,-777,row)
        if channel=="nor_gl":
            output(g,P.MP_NORMAL,socket)
        elif channel=="arm":
            output(g,P.MP_AMBIENT_OCCLUSION,(socket[0],"R"))
            output(g,P.MP_METALLIC,(socket[0],"B"))
            g.layer(P.MP_ROUGHNESS,"Damp finish","return clamp(.81*Pack.g,.21,.71);",1,210,Pack=socket)
        else:
            g.layer(P.MP_BASE_COLOR,"Oil wash","return C*float3(.74,.67,.61);",3,-551,C=socket)
    return save(g.mat)


def mineral(key,source):
    mat=LIB.duplicate_asset(source.get_path_name().split(".")[0],DEST+"/Surface/BM_"+key)
    g=Finish(ue,mat)
    pos=g._node("WorldPosition",-1300,4870),""
    uv=g._shader("Runoff direction","return float2((W.y+.32*W.x)/120.,(648.-W.z)/60.);",2,-930,4740,W=pos)
    mask=ue.load_asset("/Game/HighClose/Scans/trail/Leaking001_2K-JPG_Opacity")
    stain=g._sample(mask,S.SAMPLERTYPE_MASKS,uv,-622,4540)[0],"R"
    detail=g._sample(ue.load_asset("/Game/HighClose/Scans/diff/rock_01_diff_2k"),
                     S.SAMPLERTYPE_COLOR,(g._node("TextureCoordinate",-1223,5050,u_tiling=2.533,v_tiling=2.533),""),
                     -649,4964)
    damp=g._shader("Rain shadow","""
float edge=1.-smoothstep(5.,33.,abs(W.z-617.));
float ankle=1.-smoothstep(33.,145.,W.z-.04*W.x);
return saturate(.57*ankle+edge*.37+Mark*(.45+.73*edge));
""",1,-365,4380,W=pos,Mark=stain)
    shade={"Stone_Smoke":.8,"Stone_Soot":.48,"Stone_Silver":1.1,"Stone_Damp":.51,"Stone_Ochre":.75,
           "Stone_Key":1.06,"Coping_Drip":.62,"Coping_Tread":.68}.get(key,.83)
    g.layer(P.MP_BASE_COLOR,"Carbon and wetting",f"""
float k=clamp(.24+dot(Grit,float3(.21,.72,.07))*3.75,.41,1.52);
return Original*float3(.94,.99,1.08)*{shade}*k*(1.-.53*Wet);
""",3,4550,Grit=detail,Wet=damp)
    g.layer(P.MP_ROUGHNESS,"Exposed stone","return clamp(Original-.22*Wet,.195,.72);",1,4880,Wet=damp)
    return save(mat)


def glass():
    base="/Game/ClockmakerCourtAssets/Finishes/Glass_Clear"
    mat=LIB.duplicate_asset(base,DEST+"/Surface/BM_Pane")
    g=Finish(ue,mat)
    g.layer(P.MP_OPACITY,"Clear chimney","return clamp(Original*1.1,.07,.29);",1,3070)
    g.layer(P.MP_EMISSIVE_COLOR,"Tint","return Original*.17+float3(155.,75.,23.);",3,3430)
    return save(mat)


def solid(key,rgb,rough=.41,glow=None):
    g=fresh(key)
    def col(v,y):
        return g._node("Constant3Vector",-461,y,constant=ue.LinearColor(*v,1)),""
    output(g,P.MP_BASE_COLOR,col(rgb,-540))
    output(g,P.MP_ROUGHNESS,(g._node("Constant",-452,70,r=rough),""))
    if glow:
        output(g,P.MP_EMISSIVE_COLOR,col(glow,410))
    return save(g.mat)


def masked():
    # Keep the kerbs and all original grates on Ascent. Only the opaque lamp insert disappears.
    g=fresh("OpenCage")
    g.mat.set_editor_property("blend_mode",ue.BlendMode.BLEND_MASKED)
    usage=next(getattr(ue.MaterialUsage,k) for k in dir(ue.MaterialUsage) if k.upper().endswith("NANITE"))
    EDIT.set_base_material_usage(g.mat,usage,True)
    output(g,P.MP_OPACITY_MASK,(g._node("Constant",-253,100,r=0.),""))
    return save(g.mat)


def library():
    mats={}
    for k in ("Stone_Smoke","Stone_Soot","Stone_Silver","Stone_Damp","Stone_Ochre","Stone_Key","Coping_Drip",
              "Coping_Tread","Iron_Forged","Iron_Oxide"):
        source=ue.load_asset("/Game/HighClose/Surfaces/M_"+k)
        mats[k]=source if k.startswith("Iron") else mineral(k,source)
    for k,dye in (("Heartwood",(1.14,.47,.235)),("Rim",(1.57,.79,.43)),("Bole",(.8,.19,.12)),
                  ("Reveal",(.32,.23,.17))):
        mats[k]=grain(k,dye)
    mats.update(Cask=prop("Cask",CASK/"textures/wooden_barrels_01_barrel01"),
                LampIron=prop("LampIron",LAMP/"textures/street_lamp_02"),GlassCase=glass(),
                Sash=solid("Sash",(.027,.039,.061),.14,(23.,31.,48.)),
                Inside=solid("Inside",(.007,.009,.012)),Moss=solid("Moss",(.042,.056,.025),.69),
                Lead=ue.load_asset("/Game/HighClose/Surfaces/M_RainIron"),
                Brass=ue.load_asset("/Game/ClockmakerCourtAssets/Finishes/Brass_Worn"),
                Mantle=solid("Fire",(.86,.64,.27),.53,(10200,4650,1110)),OpenCage=masked())
    return mats
