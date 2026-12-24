"""Offline check with bundled Python -B and the installed Windows SDK, no editor."""
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch

import surface


DXC = Path("C:/Program Files (x86)/Windows Kits/10/bin/10.0.26100.0/x64/dxc.exe")


def compile_pixels(tile):
    code = surface.CODE
    defs = {
        "UV": ("float2", "float3 DcWorld"),
        "GRAIN": ("float4", "float3 DcColor,float3 DcRelief,float DcRough,float DcMedian,float DcGain"),
        "FIELD": ("float4", "float3 DcWorld,float4 DcGrain,float DcWet"),
        "NORMAL": ("float3", "float3 DcOld,float4 DcField,float3 DcRelief"),
    }
    for key in ("ROUGHNESS", "ALBEDO", "LIGHT"):
        kind = "float" if key == "ROUGHNESS" else "float3"
        defs[key] = (kind, kind + " DcOld,float4 DcField,float4 DcGrain")
    source = ""
    for key, (kind, args) in defs.items():
        body = code["scan_uv"](tile) if key == "UV" else code[key]
        source += f"{kind} Test{key}({args}){{{body}}}\n"
    source += """
    float4 main(float3 p:TEXCOORD0,float3 n:TEXCOORD1,float4 a:TEXCOORD2):SV_Target {
        float2 uv = TestUV(p);
        float4 chip = TestGRAIN(a.rgb,n,a.a,.941,8.0);
        float4 field = TestFIELD(p,chip,.65);
        float3 c = TestALBEDO(a.rgb,field,chip)+TestLIGHT(a.rgb,field,chip);
        return float4(c+TestNORMAL(n,field,n),TestROUGHNESS(a.a,field,chip)+uv.x);
    }
    """
    with TemporaryDirectory(dir=surface.HERE) as tmp:
        path = Path(tmp)/"test.hlsl"
        path.write_text(source, encoding="utf-8")
        subprocess.run([DXC, "-WX", "-E", "main", "-T", "ps_6_0", "-Fo",
                        path.with_suffix(".dxil"), path], check=True)
    print("Seven expressions compiled with DXC ps_6_0 and warnings as errors")


def asset(path):
    obj = MagicMock()
    obj.get_path_name.return_value = path
    obj.get_name.return_value = path.split(".")[-1]
    return obj


def exercise(scans):
    ue, actors = MagicMock(), MagicMock()
    lib = ue.EditorAssetLibrary
    ue.Material = ue.Texture2D = MagicMock
    lib.does_directory_exist.return_value = False
    lib.list_assets.side_effect = lambda folder, **kw: [folder + "/Mock.Mock"]
    lib.load_asset.side_effect = asset
    lib.duplicate_asset.side_effect = lambda src, dst: asset(dst + "." + dst.split("/")[-1])
    road = asset(surface.LEVEL + ".Road")
    road.get_actor_label.return_value = "Worn granite courses"
    actors.get_all_level_actors.return_value = [road]
    part = road.get_component_by_class.return_value
    part.get_editor_property.return_value = asset(surface.ROAD["_COURSES"])
    slots = [asset(surface.BASE + f"/Wet_{k}.Wet_{k}") for k in ("Rain","Basalt","Damp","Water")]
    part.get_material.side_effect = slots.__getitem__
    part.set_material.side_effect = slots.__setitem__
    part.get_num_materials.return_value = len(slots)
    subsystem = ue.get_editor_subsystem.return_value
    with patch.dict(sys.modules, {"unreal": ue}):
        subsystem.get_current_level.return_value = asset("/Game/WatchClose.WatchClose:PersistentLevel")
        try:
            surface.apply_court(actors, scans)
        except RuntimeError as err:
            assert "active ClockmakerCourt" in str(err)
        else:
            raise AssertionError("Accepted old map")
        lib.duplicate_asset.assert_not_called()
        subsystem.get_current_level.return_value = asset(surface.LEVEL)
        report = surface.apply_court(actors, scans)
    assert len(report["slots"]) == len(slots) == part.set_material.call_count == 4
    assert all(m.get_path_name().startswith(surface.DEST+"/") for m in slots)
    assert ue.MaterialEditingLibrary.connect_material_property.call_count == 16
    assert lib.duplicate_asset.call_count == 4
    print("Mock map guard, four slot overrides and 16 output connections", report["paving"], report["tile_m"])


if __name__ == "__main__":
    metadata = surface.HERE.parent / "Scans/scans.json"
    scans = json.loads(metadata.read_text(encoding="utf-8-sig"))
    if scans["paving"]:
        files = surface._verified_paths(scans["paving"])
        print("Verified local SHA-256", sorted(files))
        compile_pixels(scans["paving"]["tile_m"])
        exercise(scans)
    exercise({"paving": None})
