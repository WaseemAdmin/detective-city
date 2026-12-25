"""New UE garment finishes on the drafted metric UVs."""
import unreal as u
from paths30 import NAMESPACE

ROOT=NAMESPACE+"/Wardrobe"
EDIT=u.MaterialEditingLibrary
TOOLS=u.AssetToolsHelpers.get_asset_tools()
P=u.MaterialProperty

COLORS={"Wool":(.033,.035,.038),"Serge":(.039,.042,.044),"Linen":(.46,.421,.339),
        "Calf":(.032,.016,.011),"Hide":(.082,.036,.015),"Welt":(.144,.076,.031),
        "Twill":(.082,.06,.044),"Facing":(.027,.024,.021)}
CLOTH={"Wool","Serge","Twill","Linen","Facing","Felt","Ribbon"}


class Surface:
    def __init__(self,name):
        self.mat=TOOLS.create_asset("M_"+name,ROOT,u.Material,u.MaterialFactoryNew())
        if not self.mat:
            raise RuntimeError(name)

    def node(self,key,x,y,**attrs):
        node=EDIT.create_material_expression(self.mat,getattr(u,"MaterialExpression"+key),x,y)
        for k,v in attrs.items():
            node.set_editor_property(k,v)
        return node

    def assign(self,prop,node,output=""):
        if not EDIT.connect_material_property(node,output,prop):
            raise RuntimeError(str(prop))

    def shader(self,y,channels,code,uv,color):
        expr=self.node("Custom",-360,y,code=code,output_type=getattr(u.CustomMaterialOutputType,f"CMOT_FLOAT{channels}"))
        for key,node in (("CutUV",uv),("Dye",color)):
            EDIT.add_custom_input(expr,key)
            if not EDIT.connect_material_expressions(node,"",expr,key):
                raise ValueError(key)
        return expr

    def save(self):
        EDIT.set_material_usage(self.mat,u.MaterialUsage.MATUSAGE_SKELETAL_MESH)
        EDIT.recompile_material(self.mat)
        if not u.EditorAssetLibrary.save_loaded_asset(self.mat,False):
            raise RuntimeError(self.mat.get_name())
        return self.mat


def fabric(finish,uv,dye,grain,name):
    # Vary yarn at two scales and fade fine detail as the weave falls below a pixel.
    scale=min(grain,490)
    tint=f"""
float2 p=CutUV*{scale:.2f};
float detailFade=1.-saturate(max(length(ddx(p)),length(ddy(p)))*1.5);
float h=abs(frac(CutUV.y*29.)-.5);
float twill=sin((CutUV.x+CutUV.y*(h>.25?-.8:.8))*705.);
float weave=sin(p.x*3.14159)*cos(p.y*3.14159);
return Dye*(.965+.035*sin(CutUV.y*63.+sin(CutUV.x*39.)) + detailFade*(.085*weave+.048*twill));
"""
    finish.assign(P.MP_BASE_COLOR,finish.shader(-420,3,tint,uv,dye))
    depth=.065 if name in ("Linen","Ribbon","Facing") else .115
    normal=f"""
float2 p=CutUV*{scale:.2f};
float detailFade=1.-saturate(max(length(ddx(p)),length(ddy(p)))*1.5);
return normalize(float3({depth}*detailFade*sin(p*6.28318),1.));
"""
    finish.assign(P.MP_NORMAL,finish.shader(-180,3,normal,uv,dye))


def make(name,spec):
    old,rough,grain,_=spec
    g=Surface(name)
    uv=g.node("TextureCoordinate",-840,-250)
    dye=g.node("Constant3Vector",-840,-430,constant=u.LinearColor(*COLORS.get(name,old),1))
    if name in CLOTH:
        fabric(g,uv,dye,grain,name)
    else:
        g.assign(P.MP_BASE_COLOR,g.shader(-425,3,"""
float2 p=CutUV*45.;
float grain=.64*sin(p.x*2.9+cos(p.y*1.53))+.36*sin(p.y*3.5+p.x);
return Dye*(.96 + .09*grain+.07*sin(p.x*.229+sin(p.y*.863)));
""",uv,dye))
    roughness=max(rough,.46) if name in ("Calf","Ribbon","Hide") else rough
    g.assign(P.MP_ROUGHNESS,g.node("Constant",-330,70,r=roughness))
    if name in ("Brass","Horn"):
        g.assign(P.MP_METALLIC,g.node("Constant",-330,250,r=.77 if name=="Brass" else 0.))
    return g.save()
