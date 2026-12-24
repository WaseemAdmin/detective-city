# Gaslight Close · DC-019

The study stays on the same street as [Bell Close](../DC018/README.md) at `bad14e0`. The preserved level is `/Game/BellClose`, SHA-256 `7dc7de89e3fb758d986125e088be7d4b845850bae3df657f7402113e05119ff5`.

## Open the map

The saved map on Shadow is `C:\Hackathon\DC015\Unreal\Content\GaslightClose.umap`. Its SHA-256 is `1a228574260692afff03fb78cfbfcdec849859231ccace33c8b9f12952394c2e`. Use the prepared CityStudy project in PowerShell.

```powershell
$ue = Join-Path $env:USERPROFILE 'Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
$project = 'C:\Hackathon\DC015\Unreal\CityStudy.uproject'
& $ue $project /Game/GaslightClose -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -NoLiveCoding -NoSound -nop4
```

The camera follows an 11-second loop. Close the preview with Alt+F4. For the comparison view change only the map argument to `/Game/BellClose`. The project and saved packages stay on Shadow outside the repository.

## What changes in the picture

| [Visual reference C](../C.png) | [Bell Close opening](../DC018/Approach.png) |
| --- | --- |
| ![Reference street with reflected gaslight near the kerb, layered haze and a deep shop window](../C.png) | ![Bell Close street with open arch, a delivery on the left and a regular band of dark paving](../DC018/Approach.png) |

The reference puts its strongest amber reflections in small pools close to the right kerb. Individual lamps break into short streaks across the ripples. The shop window reveals several layers of brass, clocks and timber. Above the bridge, drifting smoke separates the rooflines. The prior view has a readable bell and arch, but the road is evenly dark and the upper windows repeat. Hold the camera route constant to judge those changes.

## Matched evidence

[GaslightClose.py](../../../tools/DC019/Art/GaslightClose.py) created a fresh level from the verified Bell Close map. The editor saved it and a separate UE 5.9 game process loaded it using Direct3D 12 and Shader Model 6. The four images below match the originals in `C:\Hackathon\DC015\GaslightCloseFrames` byte for byte.

| 1920 × 1080 view | SHA-256 prefix | What to inspect |
| --- | --- | --- |
| [Approach](Approach.png) | `2a56c60e0fe7` | Broken amber reflections cross the foreground setts. Three smoke plumes leave the bell silhouette clear. |
| [Threshold](Threshold.png) | `21f8a5d049f6` | Pendulums, a brass wheel and the small carriage clock read behind the glass. The wax S remains clear. |
| [Portrait](Portrait.png) | `3b97d2a4eeb7` | Both eyes remain readable beneath the hat brim. |
| [Second Approach](GreyCard.png) | `88a8e6e281f0` | Look at the left puddle near (495, 895) and the plume to the left of the tower. |

Compare 1920 × 1080 frames at the start of Approach, at six seconds for [Threshold](../DC018/Threshold.png) and at nine seconds for [Portrait](../DC018/Portrait.png). The camera samples the opening pose again under the filename `GreyCard.png`. The calibration card stays hidden. Look for expanding rings in the water and changing chimney wisps against stable masonry. Two stills can show a change in shape or position but cannot establish smooth playback.

### Measuring a moving surface

For each fixed-pose pair, sample every second pixel in both directions from (525, 780) through (1324, 1059), measured from the top left. The 56,000 samples cover the foreground roadway. Compute rounded image luma as 0.2126 R + 0.7152 G + 0.0722 B, then take the absolute difference at each pixel. This includes passing rain and temporal noise. Check the actual shapes in the images before attributing changes to ripples.

Median road luma rose from 48 to 53 and the 95th percentile from 74 to 81. Of 56,000 samples, 38 changed by at least 10 levels in Bell Close and 710 in Gaslight Close. Even on the bridge face (x = 831–1052, y = 302–339), median absolute difference rose from one to four levels. The counts therefore include background variation.

The smaller regions below use every pixel, including both endpoints. Count pixels whose luma changes by at least 10 between the two Approach exposures.

| Region | Top left to bottom right | Pixels sampled | Bell Close changes | Gaslight Close changes |
| --- | --- | ---: | ---: | ---: |
| Right kerb | (1210, 885) to (1430, 1020) | 30,056 | 134 | 490 |
| Left side | (362, 831) to (559, 965) | 26,730 | 1 | 947 |
| Middle distance | (1010, 707) to (1162, 767) | 9,333 | 26 | 259 |
| Left chimney plume | (728, 52) to (780, 130) | 4,187 | 0 | 1,251 |

QA checked local brightness drift separately. Eight 8 × 8 blocks in the left puddle and twenty in the left plume changed by more than eight luma levels beyond local drift. The corresponding Bell Close regions and adjacent control road had zero such blocks. The curved bands on the reflected light are subtle. The smoke changes shape more visibly.

## Water and light

[road.py](../../../tools/DC019/Road/road.py) checks for the copied level, the existing paving mesh and its four expected material slots before applying new finishes. The lamp calculation uses the four street positions, including the post moved from X = 690 to X = 1815 cm in Bell Close, and both [bridge lantern centres](../../../tools/DC018/Bridge/lights.json).

[sett_optics.py](../../../tools/DC019/Road/sett_optics.py) keeps the original stone coordinates and samples the roughness map again at a rotated, larger scale. Six irregular basins and two staggered sets of expanding rings vary the apparent wetness. The shader fades out impacts under the arch. It combines changes in surface normals and roughness with approximate highlights for the sky and lamps. The paving geometry stays fixed.

## Frontages and watchmaker’s display

[frontage.py](../../../tools/DC019/Frontage/frontage.py) uses the [Bell Close stone tools](../../../tools/DC018/Bridge/quarry.py) to model seven window surrounds, four iron guards, three drainpipes, aged timber and iron scrollwork. [shop_display.py](../../../tools/DC019/Frontage/shop_display.py) adds brass trim, pendulums, a handled carriage clock and a wheel on a stand behind the window.

The [Blender export](../../../tools/DC019/Frontage/Frontage.glb) (`e72d506f97d7`) contains 31,716 triangles in one mesh with 12 material slots. The [placement checks](../../../tools/DC019/Frontage/check_frontage.py) compare the geometry with the street, delivery cart and bridge. A separate triangle check found the nearest fitting 1.31 m beyond the edge of the 6 m road. The larger faces retain about 539 pixels per metre at 2K, consistent with the earlier masonry.

[casework.py](../../../tools/DC019/Art/casework.py) assigns the frontage materials and adds glass and a panelled recess to the display. [vapour.py](../../../tools/DC019/Art/vapour.py) places three smoke plumes and two layers of mist on translucent planes. The lights and glass change only in the new level. The cart and residents remain static and the distant windows still repeat.

## Review and limits

Band QA passed the saved map, matched views and preservation checks. The [verification runner](../../../tools/DC019/Art/run_gaslight.py) checked all 203 earlier packages and the 43 entries in `SHA256.txt` (prefix `df71a793bb8c`). A separate comparison found all 385 recorded baseline files unchanged. To repeat the read-only verification from the repository root, run

```powershell
$python = Join-Path $env:USERPROFILE 'Epic Games\UE_5.9\Engine\Binaries\ThirdParty\Python3\3.13\Win64\python.exe'
& $python -B tools/DC019/Art/run_gaslight.py verify
```

The independent GPT-5/Codex reviewer examined the GPT-6 team’s source, logs and images. The reviewer confirmed the isolation safeguards and visible composition but withheld overall acceptance pending continuous motion evidence and a performance check on the GTX 1050 with 4 GB of VRAM. The fixed-pose captures on the RTX A4500 establish changes between samples. Smoothness, frame times and peak VRAM remain unverified.

`Stage.log` records the save at line 2992 and retained import references during editor shutdown. `Capture.log` records the new level load at line 1650. Queries at lines 1857–1867 report TSR and Lumen GI and reflections. Hardware ray tracing stayed off. The non-Nanite virtual shadow map marking queue still overflowed at line 1710. Driver limits on async batching and 16-bit TSR arithmetic persisted at lines 1032–1033.
