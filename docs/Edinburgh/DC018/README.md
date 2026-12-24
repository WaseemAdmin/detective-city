# Bell Close · DC-018

This study starts from [Rainy Close](../DC017/README.md) at `38d5120`. The source map is `/Game/RainyClose`, SHA-256 `44bc4162d352be5a297a54f353f90af5db1b23b81ed70186670d875e4a9572e0`. Shadow holds the prepared Unreal 5.9 project at `C:\Hackathon\DC015\Unreal\CityStudy.uproject`.

## Open the map

The saved level is `C:\Hackathon\DC015\Unreal\Content\BellClose.umap`, SHA-256 `7dc7de89e3fb758d986125e088be7d4b845850bae3df657f7402113e05119ff5`. Open the existing project on Shadow in PowerShell. No rebuild is needed.

```powershell
$ue = Join-Path $env:USERPROFILE 'Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
$project = 'C:\Hackathon\DC015\Unreal\CityStudy.uproject'
& $ue $project /Game/BellClose -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -NoLiveCoding -NoSound -nop4
```

The route loops automatically. Close with Alt+F4. For the prior view, change only the map argument to `/Game/RainyClose`. The project and saved packages remain on the workstation outside the repository.

## Matched captures

| View | Rainy Close | Bell Close · 1920 × 1080 | Finding |
| --- | --- | --- | --- |
| Approach | [Before](../DC017/Approach.png) | [After](Approach.png) · `267280e8bf3c` | About 69 pixels separate the clapper and coping at the start. The lantern picks out the landing, though the cart hides the first steps. |
| Threshold | [Before](../DC017/Threshold.png) | [After](Threshold.png) · `97045147650e` | The lit upstairs panes change the façade. The closed sign and red wax S remain readable. |
| Portrait | [Before](../DC017/Portrait.png) | [After](Portrait.png) · `6e5f14a25ce3` | Both eyes remain visible below the brim. |
| Second Approach | [Before](../DC017/GreyCard.png) | [After](GreyCard.png) · `307a61dd240f` | The camera repeats its opening pose with the card hidden. Compare the sky to the right of the bell for shifting streaks. |

Unreal saved the level and a separate game process reopened it. `C:\Hackathon\DC015\BellCloseFrames` contains the original PNGs, `Stage.log`, `Capture.log`, `originals.json` and the 66-entry `SHA256.txt` manifest (`ba9b1aa38a56`). The four images above match the capture files byte for byte. The [runner](../../../tools/DC018/Art/run_bell.py) verified 157 original Unreal packages. A separate comparison found all 313 recorded baseline files unchanged.

Run this read-only check from the checkout root to recheck the existing evidence.

```powershell
$python = Join-Path $env:USERPROFILE 'Epic Games\UE_5.9\Engine\Binaries\ThirdParty\Python3\3.13\Win64\python.exe'
& $python -B tools/DC018/Art/run_bell.py verify
```

## Reading the scene

In [Old Town Alleys](../C.png), the opening under the stone bridge frames the next stretch of wet road. The stair and its lamps draw the eye up the left wall. The bell still has a clear silhouette above the parapet. The brightest shop windows sit on the right. Compare these features with the [original uphill view](../DC017/Approach.png), then check [the seal](../DC017/Threshold.png) and [Daniel’s eyes](../DC017/Portrait.png) after the cuts.

The 11-second camera route samples Approach at 0 seconds, Threshold at 6 and Portrait at 9. The uphill camera move ends about 18 m before the bridge. This tests the sightline. It does not demonstrate walking under the arch or using the stair.

## Composition check

Unreal coordinates are centimetres. X increases uphill, Y points toward the watchmaker and the paving rises 4 cm per metre. The design reserves a 6 m roadway and at least 3.4 m of headroom across it. The bridge sits near X = 1340. The left delivery can hide the foot of the stair, so the upper treads and landing carry the silhouette.

At 1920 × 1080, the 52° vertical field of view gives a focal length of about 1107 pixels. Project the top of the parapet and bottom of the bell from both ends of the moving shot. The bell sits at X = 6330. Its illuminated backing is 115 cm farther away. A 6.6 m parapet at X = 1180 would cover about 12 pixels of the clapper just before the cut. The 6 m limit leaves about 25 pixels of clearance in projection. The regular Approach screenshot only shows the start pose.

The projection follows the installed Unreal 5.9 implementation in `Engine/Source/Runtime/Core/Public/Math/PerspectiveMatrix.h`, lines 136–139. The focal length is half the image height divided by the tangent of half the vertical field of view.

## Blender bridge

The original [bridge generator](../../../tools/DC018/Bridge/bridge.py) builds two open vaults. A ring of 27 wedge-shaped stones carries the road arch. The [stair and ironwork](../../../tools/DC018/Bridge/fittings.py) add 19 treads, a landing, a rail, a gate and two wall lanterns. The [lamp positions](../../../tools/DC018/Bridge/lights.json) locate the glass centres in Unreal centimetres.

[Bridge.glb](../../../tools/DC018/Bridge/Bridge.glb) was exported from Blender 5.3.1 as one static mesh with 33,376 triangles and 11 material slots. Its SHA-256 is `550422d59bd129624693bd27366fd2e4f130519d7509498a628c38894a60b6a2`. Import at the world origin with no additional rotation or scaling. The file carries geometry and UVs. The engine provides the finishes.

| Geometry check | Result before Unreal import |
| --- | --- |
| Open road | The [export test](../../../tools/DC018/Bridge/verify_bridge.py) includes whole triangles touching the 6 m road, giving a conservative 3.47 m minimum. Clipping those triangles to the road edges gives 3.548 m above the nominal 4% grade. |
| Clapper visibility | Projecting the exported stonework gives at least 69.3, 51.7 and 25.4 pixels below the clapper at the start, middle and end of Approach. |
| Stone texture scale | The 2048-pixel stone scan covers 3.8 m per tile. The UV-to-surface area ratio of 13,328 stone and coping triangles of at least 50 cm² gave 538.92–538.98 pixels per metre. |

[quarry.py](../../../tools/DC018/Bridge/quarry.py) varies the edge bevels and shifts texture origins across the individual stones. Projecting each face onto perpendicular unit axes keeps the masonry scale consistent on the underside of the arch. The installed Blender exporter reads face-corner UVs and inverts V in `5.3/scripts/addons_core/io_scene_gltf2/blender/exp/primitive_extract.py`, lines 1512–1522. Checking the exported UVs catches scale errors before applying the [existing masonry scan](../../../tools/DC016/Materials/materials.json).

## Shelter and façade detail

The [details module](../../../tools/DC018/Details/details.py) tests the full width of each tilted rain path. Testing only the centre would miss eight overlaps with the shelter margin. The calculation uses transformed mesh bounds, including components with collision disabled. In the installed engine, see `Source/Runtime/Engine/Private/Actor.cpp` lines 5434–5439 and `Source/Runtime/Engine/Private/Components/StaticMeshComponent.cpp` lines 667–675.

The staging log at lines 3408–3409 confirms the prediction across all 577 paths. The script shortened 48 from below, hid 10 short remnants and left 519 unchanged. It found no rain path entering the vault. The retained sections still sample world height and time, so the drop pattern keeps its phase. A 30 cm margin at each face can leave a narrow dry strip beyond the stone.

The module varies shutter angles, lit panes and chimney heights. Its 105 fittings use eight existing materials and disable collision and shadow casting. This avoids extra small shadow casters, although the fittings still add actors and drawing work. The closest new fitting along the approach remains more than 1.4 m outside the carriageway.

## Renderer checks

**Bell Close result.** The new capture reported D3D12 SM6 at 100% screen percentage. Runtime queries in `BellCloseFrames\Capture.log` lines 1854–1864 returned anti-aliasing method 4 (TSR), global illumination method 1 and reflection method 1 (Lumen). Lines 1723–1750 record Lumen lighting, fog scattering, reflection and TSR resources. Hardware ray tracing stayed off. The two driver warnings from the baseline recurred.

[BellClose.py](../../../tools/DC018/Art/BellClose.py) and [stair_clearance.py](../../../tools/DC018/Art/stair_clearance.py) moved the obstructing post and its light uphill to X = 1815. Left and right bridge lights use 2440 K and volumetric scattering scales of 2.15 and 1.65. This makes the stair easier to find without thickening the mist over the bell. The lights cast no shadows and may leak through geometry. The right lamps appear clustered. The inherited approximate wet highlights still use the former lamp position.

[arch_stone.py](../../../tools/DC018/Art/arch_stone.py) matches the eleven material slots and varies tint and roughness across damp stone, coping, treads, iron and oxide. The arch casts shadows. The new fittings, low-relief paving and 549 minor components skip shadow casting to limit work. This can reduce fine self-shadowing. The merged bridge uses ordinary geometry with Nanite disabled.

**Open performance risk.** The non-Nanite marking queue still overflowed at line 1707. The change did not eliminate the warning. No performance gain has been measured. A GPU profile of the same route would be needed to isolate expensive casters and assess the impact. No global setting, driver or dependency changed in this study.

### Rainy Close baseline

The baseline evidence is `C:\Hackathon\DC015\RainyCloseFrames\Final\Capture.log`. Source paths below are relative to the installed Unreal 5.9 `Engine` directory. These checks distinguish active render resources from settings alone.

| Question | Evidence on Shadow | Implication for the art |
| --- | --- | --- |
| How is indirect light handled? | The RTX A4500 used D3D12 and SM6 at 100% screen percentage. Mesh distance fields were enabled and hardware ray tracing was disabled. The log lists Lumen scene lighting and reflection resources at lines 1720 and 1732. | Keep the software tracing path. Inspect the underside of the arch for lost depth and the wet stones for unstable highlights. Resource allocation cannot identify which effect produced a particular highlight. |
| Is the rain readable against mist? | The log lists volumetric fog light scattering at lines 1725–1726. | Compare the tower outline and individual rain streaks at the same camera pose. Check the sheltered opening separately. |
| Is temporal reconstruction active? | The baseline lists TSR history and output at lines 1715 and 1753. The driver disables 16-bit TSR arithmetic and batched async command submission at lines 1032–1033. | Inspect the railings, fine stone joints and lantern edges for trails in motion. Still images cannot establish temporal stability or frame cost. |
| What does the shadow warning mean? | At line 1706 the non-Nanite virtual shadow map marking queue overflowed. Large page rectangles can exhaust the queue and force per-thread work. | Keep relief on the stone arch. Minimise redundant shadow casters before considering changes to project settings. A single warning gives no frame-time measurement or proof of a page shortage. |

### Installed source references

- `Source/Runtime/Engine/Classes/Components/LightComponentBase.h`, lines 119–121, defines how an individual lamp contributes to volumetric scattering.

- `Source/Runtime/Renderer/Private/Lumen/Lumen.cpp`, lines 235–249, checks distance-field support. `LumenReflections.cpp`, lines 779–794 in the same folder, checks the view, tracing data and reflection method.
- `Source/Runtime/Engine/Private/SceneView.cpp`, lines 248–257, defines the default anti-aliasing method and identifies possible overrides.
- `Shaders/Private/VirtualShadowMaps/VirtualShadowMapBuildPerPageDrawCommands.usf`, lines 331–363, shows the fallback when the marking queue fills. `Source/Runtime/Renderer/Private/VirtualShadowMaps/VirtualShadowMapCacheManager.cpp`, lines 1083–1086, distinguishes that warning from the page pool and visible instance limits.
