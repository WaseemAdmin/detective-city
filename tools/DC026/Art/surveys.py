"""Private linear PBR imports. Derive colour, normals and roughness independently."""
import unreal as ue
from private_stage import ROOT,sha
from finishes import Finish, GRAPH, LIB, TOOLS, import_one

DEST="/Game/DuskAssets"
P=ue.MaterialProperty


def save(asset):
    if not asset.get_path_name().startswith(DEST+"/") or not LIB.save_loaded_asset(asset,False):
        raise ValueError(asset)


class Coating(Finish):
    def __init__(self,name):
        self.material=TOOLS.create_asset(name,DEST+"/Surface",ue.Material,ue.MaterialFactoryNew())
        if not self.material:
            raise ValueError(name)

    def finish(self):
        GRAPH.recompile_material(self.material)
        save(self.material)
        return self.material

    def scanned(self,folder,tint,tile,log):
        metal=folder=="modular_metal_gutter"
        path=ROOT/"Scout"/folder
        if metal:
            path=path/"textures"
        maps={}
        for channel,key in (("diff","color"),("nor_gl" if metal else "nor_dx","normal"),
                            ("arm" if metal else "rough","arm")):
            file=path/(folder+"_"+channel+"_2k.jpg")
            tex=import_one(file,DEST+"/Maps/"+folder+"/"+key,ue.Texture2D)
            if key!="color":
                mode=ue.TextureCompressionSettings
                tex.set_editor_property("compression_settings",mode.TC_NORMALMAP if key=="normal" else mode.TC_MASKS)
                tex.set_editor_property("srgb",False)
                if key=="normal":
                    tex.set_editor_property("flip_green_channel",metal)
            save(tex)
            maps[key]=tex
            log[str(file)]=dict(sha=sha(file),asset=tex.get_path_name())
        # The two scalar roughness scans have no AO. Sample only red on those.
        scale=1 if metal else 3.8/tile
        uv=self.node(ue.MaterialExpressionTextureCoordinate,-1280,0,u_tiling=scale,v_tiling=scale)
        sampler=ue.MaterialSamplerType
        nodes=[]
        for i,(tag,kind) in enumerate((("color",sampler.SAMPLERTYPE_COLOR),("normal",sampler.SAMPLERTYPE_NORMAL),
                                       ("arm",sampler.SAMPLERTYPE_MASKS))):
            sample=self.node(ue.MaterialExpressionTextureSample,-900,370*i-310,texture=maps[tag],sampler_type=kind)
            self.connect(uv,sample,"UVs")
            nodes.append(sample)
        col=self.node(ue.MaterialExpressionConstant3Vector,-615,-513,constant=ue.LinearColor(*tint,1))
        mul=self.node(ue.MaterialExpressionMultiply,-395,-319)
        self.connect(nodes[0],mul,"A","RGB")
        self.connect(col,mul,"B")
        self.output(mul,P.MP_BASE_COLOR)
        self.output(nodes[1],P.MP_NORMAL,"RGB")
        factor=self.node(ue.MaterialExpressionMultiply,-510,400,const_b=.48)
        bias=self.node(ue.MaterialExpressionAdd,-260,390,const_b=.17)
        self.connect(nodes[2],factor,"A","G" if metal else "R")
        self.connect(factor,bias,"A")
        self.output(bias,P.MP_ROUGHNESS)
        self.constant(.47 if metal else 0.,P.MP_METALLIC,80)
        return self.finish()

    def window(self):
        self.output(self.node(ue.MaterialExpressionConstant3Vector,-300,390,
                              constant=ue.LinearColor(696,328,113,1)),P.MP_EMISSIVE_COLOR)
        return self.solid((.39,.17,.047),.43,.34)


def materials(report):
    palette={}
    for path in LIB.list_assets("/Game/BellCloseAssets/Masonry",recursive=True,include_folder=False):
        asset=LIB.load_asset(path)
        palette[asset.get_name()]=asset
    for name,key,tint,size in (("SurveyWall","stone_brick_wall_001",(.60,.57,.53),2.5),
                                ("SurveySlate","roof_slates_02",(.58,.65,.76),3.0),
                                ("RainIron","modular_metal_gutter",(.117,.098,.081),1.)):
        palette[name]=Coating(name).scanned(key,tint,size,report)
    palette["AmberSash"]=Coating("AmberSash").window()
    palette["Shutter"]=Coating("Shutter").solid((.036,.048,.062),.245,.49)
    palette["Puddle"]=Coating("Puddle").solid((.021,.026,.032),.061,.59)
    return palette
