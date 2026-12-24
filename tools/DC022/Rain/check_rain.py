"""Offline checks with bundled Python -B and the installed SDK. Never starts UE."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from unittest.mock import MagicMock, patch

import emitter
import rain
import streaks


PLUGIN = Path("C:/Users/Shadow/Epic Games/UE_5.9/Engine/Plugins/FX/Niagara")
DXC = Path("C:/Program Files (x86)/Windows Kits/10/bin/10.0.26100.0/x64/dxc.exe")


def template():
    path = PLUGIN/"Content"/(rain.TEMPLATE.removeprefix("/Niagara/") + ".uasset")
    data = path.read_bytes()
    assert sha256(data).hexdigest() == "92083b890c19953dd776405e0753cd6b410c9ecae95ae07deaa9411eedcaf1da"
    for token in ("NiagaraSpriteRendererProperties", "NiagaraStatelessModule_ShapeLocation",
                  "NiagaraStatelessModule_AddVelocity", "NiagaraStatelessModule_InitializeParticle",
                  "NiagaraStatelessModule_SolveVelocitiesAndForces"):
        assert token.encode() in data
    print("Installed template SHA and module names matched")


def geometry():
    for signs, speed, life in product(product((-1, 1), repeat=3), emitter.VELOCITY, emitter.LIFE):
        x, y, z = [o+s*d/2 for o, s, d in zip(emitter.ORIGIN, signs, emitter.BOX)]
        for age in (0., life):
            u, v, w = [o+vel*age for o, vel in zip((x,y,z), speed)]
            assert -500 < u < 1000 and -425 < v < 575
            assert -950 < w-emitter.ORIGIN[2] < 74
        assert w < .04*u-.015*abs(v)
    print("Ballistic corners clear grade before expiry and stay inside X/Y bounds")


def compile_pixels():
    source = ("float3 Tint(float3 DcWorld){" + streaks.COLOR +
              "}\nfloat Alpha(float3 DcWorld,float DcDepth,float2 DcUV){" + streaks.OPACITY +
              "}\nfloat4 main(float3 p:TEXCOORD0,float2 uv:TEXCOORD1,float d:TEXCOORD2):SV_Target"
              "{return float4(Tint(p),Alpha(p,d,uv));}")
    with TemporaryDirectory(dir=rain.HERE) as tmp:
        path = Path(tmp)/"test.hlsl"
        path.write_text(source, encoding="utf-8")
        subprocess.run([DXC, "-WX", "-E", "main", "-T", "ps_6_0", "-Fo",
                        path.with_suffix(".dxil"), path], check=True)
    print("DXC ps_6_0 opacity and lighting compiled with warnings as errors")


def stage_guard():
    ue, actors, part = MagicMock(), MagicMock(), MagicMock()
    lib = ue.EditorAssetLibrary
    lib.does_directory_exist.return_value = False
    ue.NiagaraSystem = MagicMock
    level = ue.get_editor_subsystem.return_value.get_current_level.return_value
    level.get_path_name.return_value = "/Game/ClockmakerCourt.ClockmakerCourt:PersistentLevel"
    with patch.dict(sys.modules, {"unreal": ue}):
        try:
            rain.stage_rain(actors)
        except RuntimeError as err:
            assert "persistent level" in str(err)
        else:
            raise AssertionError("Prior map accepted")
        lib.load_asset.assert_not_called()
        level.get_path_name.return_value = rain.LEVEL
        part.get_material.return_value.get_path_name.return_value = rain.LEGACY
        part.is_visible.return_value = False
        paths = []
        for i in range(577):
            actor = MagicMock()
            actor.get_path_name.return_value = rain.LEVEL + f".Actor{i}"
            actor.get_actor_label.return_value = f"UpperClose_Rain_{i:03d}"
            actor.get_component_by_class.return_value = part
            paths.append(actor)
        actors.get_all_level_actors.return_value = paths
        with patch.object(rain, "_build", return_value=(None, None, {})):
            with patch.object(rain, "_place", side_effect=RuntimeError("binding")):
                try:
                    rain.stage_rain(actors)
                except RuntimeError as err:
                    assert str(err) == "binding"
                else:
                    raise AssertionError("Failed component was accepted")
                part.set_visibility.assert_not_called()
            with patch.object(rain, "_place") as place:
                place.return_value.get_path_name.return_value = "mock component"
                result = json.loads(json.dumps(rain.stage_rain(actors)))
                assert result["legacy_hidden"] == part.set_visibility.call_count == 577
    print("Mock map rejection, binding failure and post-binding suppression passed")


if __name__ == "__main__":
    template()
    geometry()
    compile_pixels()
    stage_guard()
