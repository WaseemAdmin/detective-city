# Rainy Close · DC-017

The owner approved a rainy dusk pass for Clockmaker Street on 24 December 2026. This is a camera study in Unreal Engine 5.9. The corrected [Old Town](../DC016/README.md) remains the daylight comparison.

## Open the selected map

The selected map is `C:\Hackathon\DC015\Unreal\Content\RainyClose.umap`, SHA-256 `44bc4162d352be5a297a54f353f90af5db1b23b81ed70186670d875e4a9572e0`. Use the prepared CityStudy project on Shadow. The local project and imported assets live outside the source checkout.

```powershell
$ue = Join-Path $env:USERPROFILE 'Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
$project = 'C:\Hackathon\DC015\Unreal\CityStudy.uproject'
& $ue $project /Game/RainyClose -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -NoLiveCoding -NoSound -nop4
```

Close the looping preview with Alt+F4. For the daylight comparison, change only the map argument to `/Game/OldTown`.

## Selected evidence

The final staging log records the successful save. A separate Unreal 5.9 process reopened the map with Direct3D 12 and Shader Model 6. The PNGs below match the originals in `C:\Hackathon\DC015\RainyCloseFrames\Final` byte for byte. The same folder contains `Stage.log`, `Capture.log` and `SHA256.txt`.

| 1920 × 1080 frame | SHA-256 prefix | Observation |
| --- | --- | --- |
| [Approach](Approach.png) | `dcfe114f5d0e` | Blue and amber reflections break across individual setts. Light behind the bell separates its silhouette from the tower. |
| [Threshold](Threshold.png) | `81270e0abec5` | The closed sign and raised S on the red seal are clear of Daniel and the rain. |
| [Portrait](Portrait.png) | `af9ab3d4a2c1` | Both eyes remain visible below the brim. |
| [Approach again](GreyCard.png) | `dd0f99523bda` | A new streak crosses the sky to the right of the bell. The calibration card stays hidden. |

**Rain check.** The two Approach samples use the same camera pose about 15 seconds apart. At x = 1060 and y = 99–121, image luma rose from 66–69 to 82–90 along a thin streak. Ten pixels either side, the sky stayed within 66–69. QA also identified a new diagonal above the bell and a fading streak nearby. This supports movement between samples. Smoothness across the full loop still needs live observation.

**Review.** Band QA checked both manifests, all 49 retained first-pass assets and the matched images. An independent GPT-5/Codex reviewer checked the source and captures against the GPT-6 authors’ work. Both passed this camera study. The reviewer reported the GPT-5 family and could not inspect the exact configured ID, `gpt-5.6-luna`.

The street remains straighter and less crowded than the concept. Pools of lamplight are subtler. The wet highlights approximate reflections from the sky and four lamps using the viewing direction. The residents, horse and cart are static. Frame times and VRAM use remain unmeasured.

## What to look for

[Clockmaker Street](../A.png) sets the composition. Look uphill between the shopfronts. The delivery on the left balances the watchmaker’s window on the right, with a bell above the distant roofs. Uneven stone joints break the reflected light into short patches. In the [daylight capture](../DC016/Final/Approach.png), direct sun creates a long, bright stripe down the road.

[Old Town Alleys](../C.png) sets the lighting. The nearest stonework holds its texture while the upper storeys fade into blue-grey mist. Gas lamps pick out small areas of pavement and warm timber. The red wax seal and Daniel’s eyes must remain visible through the rain. Both reference images are concept art.

## Camera and comparisons

The [CityStudy camera](../../../tools/DC015/Unreal/Source/CityStudy/StudyMode.cpp) moves automatically. Daniel stays at the shop. The route loops every 11 seconds. The capture mode holds each sampled pose still, so its elapsed time differs from the loop.

| View | Loop time | Sample pose | Vertical field of view | Daylight baseline |
| --- | --- | --- | --- | --- |
| Approach | 0–5 s | 0 s | 52° | [Road and skyline](../DC016/Final/Approach.png) |
| Threshold | 5–8 s | 6 s | 52° | [Shop and wax seal](../DC016/Final/Threshold.png) |
| Portrait | 8–11 s | 9 s | 28° | [Daniel beneath the brim](../DC016/Final/Portrait.png) |

For the rain check, compare two exposures of one pose against a dark wall or window. Look for individual streaks changing position while the surrounding masonry stays aligned. A different file hash alone cannot distinguish rain from temporal rendering noise.

## First capture on Shadow

The first Rainy Close package has SHA-256 `1ab968b01c807b37f3bcc7199a7415bb4ca8c45f6eb00882394ca7736bda90c3`. Its staging log records 577 rain paths, 200 shop and street fittings, and one delivery group. A separate Unreal 5.9 game process loaded the saved level with Direct3D 12 and Shader Model 6. The four 1920 × 1080 frames are under `C:\Hackathon\DC015\RainyCloseFrames`.

| First capture | SHA-256 prefix | Purpose |
| --- | --- | --- |
| [Approach](FirstApproach.png) | `f92ceb3c997d` | Initial street view |
| `Threshold.png` | `4805038f0df1` | Door and red wax |
| `Portrait.png` | `d1b10f37c92d` | Daniel’s eyes |
| `GreyCard.png` | `13075b44aef3` | Second exposure at the Approach pose. The staging script removed the calibration tag to keep the card hidden. |

The owner approved one lighting and rain adjustment after reviewing this pass. The delivery and the seal read well. The street looked dry, the distant tower almost disappeared and the rain was faint.

For comparison, sample the same rectangles in each Approach capture. Coordinates start at the top left and include both endpoints. The values below are medians of rounded 8-bit image luma (0.2126 R + 0.7152 G + 0.0722 B).

| Area | Pixel range (x, y) | First pass | Selected |
| --- | --- | --- | --- |
| Central setts | (660, 730) to (1229, 1029) | 26, 95th percentile 44 | 50, 95th percentile 74 |
| Tower roof | (846, 140) to (859, 181) | 29 | 62 |
| Nearby sky | (890, 10) to (1039, 187) | 34 | 69 |
| Distant façade | (913, 264) to (928, 473) | 36 | 88 |

## Staging and preservation

[RainyClose.py](../../../tools/DC017/Art/RainyClose.py) verifies the CityStudy project and original Old Town hash before creating a separate level. [setts.py](../../../tools/DC017/Art/setts.py) builds irregular stone courses. [rainy_surfaces.py](../../../tools/DC017/Art/rainy_surfaces.py), [ironwork.py](../../../tools/DC017/Art/ironwork.py) and [gaslight.py](../../../tools/DC017/Art/gaslight.py) fit the paving, shop details, mist and lamps to that level.

The single finishing pass used [scatter.py](../../../tools/DC017/Art/scatter.py) to lift the masonry, light the recess behind the bell and strengthen individual streaks. [wet_light.py](../../../tools/DC017/Art/wet_light.py) concentrates reflected colour on the upward-facing stone crowns. Their broken highlights retain the joints without bringing back the daylight glare.

The backup in `RainyCloseFrames\First` includes the first map in `Content\RainyClose.umap`, its assets, source, logs and images. The [runner](../../../tools/DC017/Art/run_rainy.py) checked the backup and 102 original Unreal packages. An additional comparison found all 145 recorded baseline files unchanged. To verify the existing evidence from the repository root without launching Unreal, use only the read-only command below.

```powershell
$python = Join-Path $env:USERPROFILE 'Epic Games\UE_5.9\Engine\Binaries\ThirdParty\Python3\3.13\Win64\python.exe'
& $python -B tools/DC017/Art/run_rainy.py verify
```

## Rain and street life

[rain.py](../../../tools/DC017/Rain/rain.py) places thin, inclined meshes in world space. A shared translucent material uses height and time to move short streaks down each mesh. The paths differ in phase, speed and streak length. The material fades near the camera and gives passing drops a warmer tint near four lanterns.

The source check at `6b189f1da401` produced 577 paths with fall speeds of 4.9–8.6 m/s. Of these, 73 pass through a lamp’s tint region. At the heights of the seal and eyes, the nearest path centres clear the projected camera-to-subject lines in plan by 24.5 cm and 34.9 cm respectively. These are geometry checks. The fixed-camera comparison tests visibility in the renderer.

[build_delivery.py](../../../tools/DC017/Life/build_delivery.py) adapts the local DC-014 workshop export (`6e57b6193793`) for the left side of the street. The Clydesdale stands with a harnessed freight cart. The bookseller, clerk and courier share the pavement with shutters, crates and parcels. The [asset register](../../StreetAssets.md) records Mint’s Clydesdale and Grab3D’s Casual Man under CC0.

[life.py](../../../tools/DC017/Life/life.py) checks the project, active map and file hash before importing [Delivery.glb](../../../tools/DC017/Life/Delivery.glb) into a fresh folder. The file (`deeb8f44195f`) contains one mesh, 193,419 triangles, seven embedded images and no animation clips. The horse and people hold their poses.

## Baseline

The source checkout started at `3ea91d8`. The Shadow workstation holds the CityStudy project and imported assets separately under `C:\Hackathon\DC015\Unreal`. The original `Content\OldTown.umap` has SHA-256 `8dd06009395e8fa10526cf90d28d3e32e2ffd19332c11e4eb1a76454ef3cd3aa`. The local and repository copies of the camera source both start with SHA-256 `17a894507a9d`.

The [material register](../../../tools/DC016/Materials/materials.json) identifies the inherited masonry and cobblestone scans, their licence, texture channels and hashes. [Old Town’s source notes](../DC016/README.md#sources) trace the shop, street mesh and Daniel back to the earlier studies.
