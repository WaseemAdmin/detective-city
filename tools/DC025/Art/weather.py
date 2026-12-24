"""Private overrides on copied street materials, leaving the measured pavement intact."""
from pathlib import Path
import runpy
import unreal as ue
from finishes import import_one, LIB
from isolate import STAGE, sha

TOOLS=Path(__file__).resolve().parents[2]
Graph=runpy.run_path(str(TOOLS/"DC019/Road/road.py"))["_WetGraph"]
DEST="/Game/PassageAssets"
P=ue.MaterialProperty
S=ue.MaterialSamplerType


def save(mat):
    ue.MaterialEditingLibrary.recompile_material(mat)
    if not LIB.save_loaded_asset(mat,False):
        raise RuntimeError(mat.get_path_name())
    return mat


def texture():
    path=STAGE/"Saved/DC025Scans/cobblestone_05/cobblestone_05_rough_2k.jpg"
    if sha(path)!="856a87df33a5cbd64b62e1899206c5494e98e70c7c0154c1422167c911fba6ae":
        raise RuntimeError("Unexpected surface")
    scan=import_one(path,DEST+"/Survey",ue.Texture2D)
    scan.set_editor_property("srgb",False)
    scan.set_editor_property("compression_settings",ue.TextureCompressionSettings.TC_MASKS)
    if not LIB.save_loaded_asset(scan,False):
        raise RuntimeError("Stone import")
    return scan


class Finish(Graph):
    def layer(self,prop,key,code,channels,row,**pins):
        old=self.edit.get_material_property_input_node(self.mat,prop)
        if old:
            pins["Original"]=(old,"")
        node,out=self._shader(key,code,channels,610,row,**pins)
        if not self.edit.connect_material_property(node,out,prop):
            raise RuntimeError(key)

    def granite(self,scan,wet):
        world=self._node("WorldPosition",-500,1840),""
        uv=self._shader("Survey 240cm","return float2(Pos.y,-Pos.x)/240.;",2,-250,1730,Pos=world)
        sample=self._sample(scan,S.SAMPLERTYPE_MASKS,uv,40,1640)[0],"R"
        self.layer(P.MP_ROUGHNESS,"Worn granite",
                   "return clamp(Original + (Detail-.718)*1.2 + Offset, .125, .87);",1,-520,
                   Detail=sample,Offset=(self._node("Constant",360,1870,r=.047 if wet else .112),""))
        self.layer(P.MP_BASE_COLOR,"Mineral variation",
                   "return Original*clamp(.90+(Detail-.718)*1.1,.64,1.3);",3,-900,Detail=sample)
        self.layer(P.MP_EMISSIVE_COLOR,"Break up the sky response",
                   "return Original * clamp(.57-(Detail-.718)*1.4,.15,.86);",3,300,Detail=sample)
        return save(self.mat)

    def rain(self):
        self.mat.set_editor_property("two_sided",True)
        tex=ue.load_asset("/Game/MuirWorkshopAssets/Runoff/Leaking018A_2K-PNG_Displacement")
        world=self._node("WorldPosition",-540,1210),""
        uv=self._shader("Gravity","return float2(Pos.x,-Pos.z)/164.;",2,-260,1250,Pos=world)
        mask=self._sample(tex,S.SAMPLERTYPE_MASKS,uv,10,1220)[0],"R"
        self.layer(P.MP_OPACITY,"Rain trails",
                   "return clamp(Original*.65 + Trail*7.2,.045,.58);",1,100,Trail=mask)
        self.layer(P.MP_EMISSIVE_COLOR,"Grazing light",
                   "return Original*.48 + float3(310,385,490)*saturate(Trail*11.);",3,-300,Trail=mask)
        return save(self.mat)


def finish_street(road,palette):
    scan=texture()
    for i in range(road.get_num_materials()):
        old=road.get_material(i)
        name=old.get_name()
        mat=LIB.duplicate_asset(old.get_path_name().split(".")[0],DEST+"/Stone/"+name)
        road.set_material(i,Finish(ue,mat).granite(scan,name in ("Court_Water","Court_Rain")))
    glass=LIB.duplicate_asset("/Game/ClockmakerCourtAssets/Finishes/Glass_Window",DEST+"/StreetGlass")
    palette["Slot_Glass_Display"]=Finish(ue,glass).rain()
