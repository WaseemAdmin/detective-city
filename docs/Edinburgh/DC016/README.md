# Old Town · DC-016

On 24 December 2026 the owner chose Unreal Engine 5.9 for all new Detective City development. This pass uses the existing CityStudy project on Shadow. The earlier investigation and comparison builds remain available separately. The engine decision does not depend on a benchmark result.

## Verified map

The corrected `/Game/OldTown` opened on Shadow in Unreal Engine 5.9 game mode with Direct3D 12 and Shader Model 6. The saved file is `Unreal\Content\OldTown.umap` under the local DC015 directory. Its SHA-256 is `8dd06009395e8fa10526cf90d28d3e32e2ffd19332c11e4eb1a76454ef3cd3aa`.

| Final 1920 × 1080 capture | SHA-256 prefix | Matched comparison |
| --- | --- | --- |
| [Approach](Final/Approach.png) | `6f17c903fc52` | Smaller cobbles continue uphill. Wet highlights break across the joints. A slight transition remains at the join. |
| [Threshold](Final/Threshold.png) | `efb22a32a377` | The wax seal and its embossed S remain centred and readable. |
| [Portrait](Final/Portrait.png) | `15f8fa83a612` | The left pavement is clear of the duplicate figure. Daniel’s eyes remain visible beneath his hat. |

## Open the camera route

Run this in PowerShell on the workstation with the prepared CityStudy project. The local project contains imported assets and saved maps outside the repository. A source checkout alone does not include them.

```powershell
$ue = Join-Path $env:USERPROFILE 'Epic Games\UE_5.9\Engine\Binaries\Win64\UnrealEditor.exe'
$project = 'C:\Hackathon\DC015\Unreal\CityStudy.uproject'
& $ue $project /Game/OldTown -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -NoLiveCoding -NoSound -nop4
```

The route loops automatically. Close the window with Alt+F4. For the earlier beauty view, use `/Game/MorningLightPaved` in the same command. The new map keeps Daniel stationary and moves the camera. The investigation controls belong to the separate prototype.

## Compare the three views

The [camera controller](../../../tools/DC015/Unreal/Source/CityStudy/StudyMode.cpp) uses centimetres in Unreal, with +X uphill, +Y to the right and +Z up. Each comparison uses a 1920 × 1080 image at the same pose. The last column lists what to inspect at native size.

| View | Route interval | Capture pose | Vertical FOV | Visual check |
| --- | --- | --- | --- | --- |
| Approach | 0–5 s | 0 s | 52° | Follow the road beyond the shop. Check the stone joints, broken wet reflections, building depth and clock silhouette. |
| Threshold | 5–8 s | 6 s | 52° | Read the closed sign and the raised S in the red wax. Check the clock faces through the glass. |
| Portrait | 8–11 s | 9 s | 28° | Look for both eyes beneath the brim, detail on the cheek and a continuous street behind Daniel. |

## Sources

- [OldTown.py](../../../tools/DC016/Art/OldTown.py) creates a map from the MorningLightPaved template. [block.py](../../../tools/DC016/Art/block.py) removes the old closure from the derived street geometry and varies the stone surfaces. [finishes.py](../../../tools/DC016/Art/finishes.py) builds materials for the wet paving, weathered masonry and street details. Both copies of the street use material overrides in the new level.
- The [period street module](../../../tools/DC016/Details/oldtown_details.py) extends the 4% grade to a cross street. Seven tenements vary in height and setback. Timber sashes, stone lintels, pitched roofs, chimney pots and a distant steeple give the eye a sequence of landmarks beyond the original street.
- The [DC-015 scene generator](../../../tools/DC015/Scene/clockmaker.py) produced the fixed street and Daniel from the earlier workshop export. The [paving profile](../../../tools/DC015/Scene/street.py) puts the bed 12 mm below the nominal crown. The input `Paved.glb` has SHA-256 `251ab4e7a8835e235f38fb5e4a7bbf7e396adadbab4ca9b31eb0efcfce20bda7`.
- The prior [Unreal staging script](../../../tools/DC015/Unreal/Paved.py) created the source assets and comparison maps. The baseline uses `MorningLightPaved`, which has additional lighting and geometry. Keep `StreetPaved` as a separate lighting control.
- The [material manifest](../../../tools/DC016/Materials/materials.json) identifies six existing 2048 × 2048 JPEGs by path and SHA-256. Poly Haven supplies [Cobblestone Floor 02](https://polyhaven.com/a/cobblestone_floor_02) and [Old Stone Wall 02](https://polyhaven.com/a/old_stone_wall_02) under [CC0](https://polyhaven.com/license). The recorded repeat widths of 2.4 m and 3.8 m are project settings. The colour images use sRGB. The OpenGL tangent normals and packed occlusion, roughness and metallic maps are linear data.
- The [street asset register](../../StreetAssets.md), [portrait sources](../../../game/Assets/StationStreet/BellLead/Source.txt) and [motion credits](../../../game/Assets/StationStreet/BellLead/Credits.txt) document earlier contributions to the fixed scene.

## Verification

The comparison baseline is `PavedFrames\MorningLightPaved` under the local DC015 directory. The old map has SHA-256 `899fec99ab95d9f95e71cdbe6f411e2b1c272127e251f21c34953d6f3d2d65d5`. The original approach ends at a blocked arch and the reverse view shows a flat panel behind Daniel.

The geometry check evaluated `continuation()` from revision `489f400ca10c` outside the editor. It returned 708 distinct placements with finite coordinates and positive dimensions. The six source texture hashes matched the manifest.

### First saved map

The UE 5.9 stage log records 21 material slots on both street actors, 708 placements and a successful level save. The game log records a Direct3D 12 launch with Shader Model 6. The original `OldTown.umap` has SHA-256 `70b5cc9a6d4affa5471e6be8c8b7d79fa042a3dd6e772d95b731c7279104855d`. The original runner had SHA-256 prefix `a917484c2a55`. The later terrace code was absent from this build.

The three first-pass PNGs below are byte-for-byte copies of the files directly under `OldTownFrames`. The camera poses match MorningLightPaved. The team checked the original comparison assets and images for changes.

| First pass | SHA-256 prefix | Observation |
| --- | --- | --- |
| [Approach](Approach.png) | `afac111c793a` | Wet highlights break across the joints. The flat obstruction gives way to a skyline, but the road texture stretches uphill. |
| [Threshold](Threshold.png) | `4331167ac085` | The raised S is visible in the red wax on the closed door. |
| [Portrait](Portrait.png) | `69639503b23b` | Both eyes are readable. The repeated block places a second Daniel on the left pavement near pixel (410, 670). |

### Correction and recovery

The [runner](../../../tools/DC016/Art/run_oldtown.py) at `01941ee61ecb` checked the initial map hash before calling [terrace.py](../../../tools/DC016/Art/terrace.py) at `d0b8da771645`. The correction masks Daniel’s skin and coat only on the downhill copy. It applies world-space paving coordinates to three upper street sections using the [material functions](../../../tools/DC016/Art/finishes.py) at `ae68148b380c`.

The first map is preserved at `OldTownFrames\Backup\OldTown_70b5cc9a6d4a.umap`. A live preview held the map open during the save. After the preview closed, the integrator recovered the completed Unreal package without running the refinement again. The failed replacement appears in `OldTownFrames\Final\Stage.log`. The subsequent successful load of the corrected level appears in `OldTownFrames\Final\Capture.log`.

The final PNGs above match the files in `OldTownFrames\Final` byte for byte. QA checked the map backup, original captures and 85 pre-existing baseline files. The final review used the same route as the initial captures. These checks cover the camera study only. They do not measure performance or verify a packaged game.
