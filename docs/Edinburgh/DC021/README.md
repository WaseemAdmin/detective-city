# Clockmaker Court · DC-021

The study holds the [Watch Close camera](../DC020/README.md) still and concentrates on the 150 m² around the clockmaker’s window. The comparison starts with the stones beneath Daniel’s boots, follows the lamplight across the road and ends at the glass and timber on the right.

![Clockmaker Court from the matched camera, with wet paving and an illuminated watch shop](Hero.png)

## Open the map

The saved level is `C:\Hackathon\DC015\Unreal\Content\ClockmakerCourt.umap`. On Shadow, run this command in PowerShell.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' C:/Hackathon/DC015/Unreal/CityStudy.uproject /Game/ClockmakerCourt -game -windowed -ResX=1920 -ResY=1080 -ForceRes -dx12 -sm6 -NoLiveCoding -nop4 -NoSound
```

The fixed hero view opens automatically. Close with Alt+F4. In the prepared editor project, select `Court Joinery`, `Court Display` or `Court Lantern` in the Outliner to inspect each assembly. Each has a separate mesh with material slots. Individual gears and mouldings are part of their parent meshes.

## Verification

The saved map SHA-256 is `6ed0b7475b184c60086752b00897772ba3bacdbb1b9ea25555c6dded51c16c5b`. [ClockmakerCourt.py](../../../tools/DC021/Art/ClockmakerCourt.py) assembled a new level from Watch Close. In `C:\Hackathon\DC015\ClockmakerCourtFrames`, `Stage.log` line 3173 records the save. In a separate game process, `Capture.log` lines 974 and 1650–1661 confirm D3D12 SM6, the map load and GameModeBase. The inspection commands moved the running camera only. The saved camera retains its original pose.

| Native capture | Frame | Camera X, Y, Z in cm | Pitch, yaw | SHA-256 prefix |
| --- | --- | --- | --- | --- |
| [Hero](Hero.png) | 109 | −465, 85, 113 | −1.5°, 0° | `604bcdbe7801` |
| [Ground](Ground.png) | 164 | −217, 126, 56 | −22°, 13° | `de19f6ebdc2d` |
| [Shop](Shop.png) | 227 | 380, 338.1, 162.4 | 1°, 116° | `b65cdaf81245` |
| [Masonry](Masonry.png) | 282 | 635, 333, 268 | 24°, 44° | `9bb7129bf812` |

| Ground at the kerb | Oblique display | Stonework above the shop |
| --- | --- | --- |
| [![Broken amber highlights on the setts](Ground.png)](Ground.png) | [![Lantern and clock behind the window bars](Shop.png)](Shop.png) | [![Scanned masonry against window trim and downpipes](Masonry.png)](Masonry.png) |

Each PNG matches its original byte for byte. `Applied.json` records the actors, material slots and texture paths. `StageCommand.json` and `CaptureCommand.json` preserve the invocation and inspection sequence. The [runner](../../../tools/DC021/Art/run_court.py) checked all 67 manifest entries and 291 original project files. A separate comparison found no changes across 379 baseline files including earlier captures, source and reference images. From the repository root on Shadow, verify the existing evidence without launching the editor.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/ThirdParty/Python3/3.13/Win64/python.exe' -B tools/DC021/Art/run_court.py verify
```

QA verified 500 baseline files unchanged, the matched camera, the three independently editable shop assemblies and the nine saved texture references. A separate GPT-5/Codex reviewer checked the GPT-6 authors’ source, map hash, save and game-load logs and four captures read-only. Both reviews passed the visual study. No reviewer ran a second editor session.

### Visible limits

The right lamp breaks across the wet stone, but the courses are still more regular than in C. Some scanned lines cross the modelled joints. The oblique view reveals depth between the glazing and the display. A mullion hides part of the skeleton movement and the brightest lamps lose core detail. The [glass shader](../../../tools/DC021/Art/court_finishes.py) adds a view-dependent lantern glint. The shop also uses a 2.35 × 0.92 m non-shadowing rectangular light at 2830 K to spread warmth across the pavement. The static figures, left shelving and fixed camera remain from Watch Close.

## What to compare

| [Reference C](../C.png) | [Watch Close](../DC020/Hero.png) |
| --- | --- |
| ![Reference street with uneven setts, small amber reflections and a deep timber shopfront](../C.png) | ![The matched camera before the material pass, looking past Daniel toward the watch shop and bridge](../DC020/Hero.png) |

At 1920 × 1080, the median brightness of the centre paving stayed at 59 on a 0–255 scale. The 95th percentile in the right reflection rose from 161 to 169, while the bridge remained at 117. These values describe the two frames. Rain and temporal sampling also affect individual pixels.

To reproduce the measurement, sample every second pixel along both axes from the upper left of each rectangle. Use rounded 0.2126 R + 0.7152 G + 0.0722 B. The paving region begins at (670, 700) and spans 390 × 260 pixels. The reflection begins at (1160, 810) and spans 330 × 200. The bridge begins at (675, 173) and spans 480 × 127. Use the zero-based sorted sample at the floor of 0.95 times the count for the 95th percentile.

## Measurements

The axes below use metres. CityStudy uses centimetres with positive X uphill, positive Y toward the shop and positive Z up.

| Feature | Measured or specified extent |
| --- | --- |
| Length | X −5.00 to +10.00 m |
| Width | Y −4.25 to +5.75 m |
| Road | Y −3.00 to +3.00 m, with a 4% uphill grade along its centre |
| Shop | The façade sits at Y +5.00 m. The extra 0.75 m includes the recessed display. |
| Matched camera | X −4.65, Y +0.85, Z +1.13 m, pitch −1.5°, zero yaw and roll, 54° vertical field of view at 1920 × 1080 |

The left stair, bridge and tower beyond the court provide depth cues. Check the tips of Daniel’s boots near (495, 940), the road at (766, 744) and the red seal at the right edge. Pixel coordinates start at the upper left of the native frame.

### Clearance and drainage

The design check sampled the inherited meshes against the paving triangles. The deepest intersections were 0.8 mm for Daniel’s boots, 5.4 mm for the wheels, 4.4 mm for the hooves and 6.7 mm for the workers. These are geometric measurements. A walking collision test would be needed to certify a playable path.

The delivery comes within 4.75 cm of the kerb. Between X 6.20 and 7.29 m, cross sections spaced 10 cm apart leave about 1.60 m between the workers and cart. Beside the seller, only about 62 cm remains to the pavement edge. Keep the door approach at X 0.50 m clear.

The street drops 60 cm toward the lower end of the court. Each half falls another 4.5 cm from crown to kerb. Across a 3.9 m runoff strip the longitudinal drop is 15.6 cm. A continuous level puddle would be implausible there. Check for broken highlights across a thin wet film and local pooling in the low joints.

### Shop construction

The [Blender export](../../../tools/DC021/Shop/build_shop.py) produces three independent assemblies. The table gives world-space extents read back from every vertex, in centimetres. Each file contains one mesh at the world origin. All three fit inside the court.

| Assembly | X range | Y range | Z range | Triangles | SHA-256 prefix |
| --- | --- | --- | --- | --- | --- |
| [Joinery](../../../tools/DC021/Shop/joinery.py) | 170.30–645.85 | 473.10–561.05 | 46.25–272.55 | 10,364 | `15ba996c8a58` |
| [Display](../../../tools/DC021/Shop/display.py) | 259.25–626.75 | 514.45–549.30 | 101.70–162.90 | 11,252 | `b13984e72fde` |
| [Lantern](../../../tools/DC021/Shop/lantern.py) | 304.90–333.90 | 517.70–546.70 | 205.60–268.90 | 3,852 | `fc272cc0a115` |

The outer shop pane is at Y 501.8 cm. The nearest point of the display assembly sits 12.65 cm farther inside. The case uses 4 mm panes. The [shop coordinates](../../../tools/DC021/Shop/shop.json) put the lamp inside the lantern at (319.4, 532.2, 221.4). An oblique view can show whether the glazing, movement and backboard separate in depth.

### Road construction

[surface.py](../../../tools/DC021/Surface/surface.py) copies the four street finishes for the court. [granite.py](../../../tools/DC021/Surface/granite.py) places the new paving texture in world coordinates and suppresses deep mortar lines in the scan where they would compete with the modelled joints. It estimates wear from edge slope and wheel tracks. Local height drives the wet film, which blends into the inherited finish over the inner 48 cm of the perimeter.

The darkening at Daniel’s feet uses a fixed mask centred at X −165, Y −47 cm. It would stay in place if the character moved. The material keeps the existing ripple and lamp calculations. It changes shading on the original stones without raising the paving or simulating flowing water.

## Baseline

The source revision is `cd4531a`. The preserved map is `/Game/WatchClose` with SHA-256 `22dbf7c6b67beb3aefc2c72fe90949a23da6b0757a0fa7a1e4513e872ae60429`. Use the corrected [Hero.png](../DC020/Hero.png) (`37b8fd6b4eb9`) for comparisons. The earlier capture in the parent folder on Shadow contains a visible default pawn.

The [DC-016 material record](../../../tools/DC016/Materials/materials.json) identifies the existing 2048 × 2048 cobblestone scan as `cobblestone_floor_02`. Its 2.4 m repeat comes from the earlier project’s tiling choice. Use the source record for each new scan to distinguish physical dimensions from chosen mapping scale.

## Source selection

**Used in the saved map.** Nine new texture assets are referenced by the saved materials. Poly Haven Cobblestone Pavement supplies colour, normal and roughness to the four `Court_*` paving finishes alongside the inherited stone. Weathered Planks supplies those three channels to `Wood_Claret`, `Wood_Faded` and `Wood_Oak`. [court_wall.py](../../../tools/DC021/Art/court_wall.py) binds Quixel Stone Wall `vmiibjkn` base colour, normal and ORM to `CourtAshlar` on the right façade, slot 8 of `StairStreet`. It flips the normal’s green channel once. The wall height map, Quixel cobblestone and ambientCG Bricks096 remain unused. Raw licensed files stay local.

The [search record](../../../tools/DC021/Scans/coverage.json) covers all 35 combinations. General Fab excludes Quixel. **Local** means one of five sets available on Shadow. The 19 unmarked links are candidates. The eight misses mean the search found no suitable result. Three blocked links identify listings that could not be inspected directly.

| Category | General Fab | Quixel Megascans | Poly Haven | ambientCG | Sketchfab | Best fit for the court |
| --- | --- | --- | --- | --- | --- | --- |
| Road and setts | Miss | **Local** [Cobblestone](https://www.fab.com/listings/9cd1d969-e039-4f26-81bb-6314980d5476) | **Local** [Cobblestone Pavement](https://polyhaven.com/a/cobblestone_pavement) | [Paving Stones 151](https://ambientcg.com/view?id=PavingStones151) | [Granite paving](https://sketchfab.com/3d-models/granite-parkway-paving-c8386177175e4e94a7362a6baa437d69) | The 2.5 m Poly Haven tile repeats less often than the 1 m Quixel tile. |
| Wall masonry | Blocked [Undone brick](https://www.fab.com/listings/4c91ccce-946c-4f42-acc3-6da3443681a5) | **Local** [Stone Wall](https://www.fab.com/listings/4243507b-2396-4363-b618-d9473c242779) | [Old Stone Wall 03](https://polyhaven.com/uk/a/old_stone_wall_03) | **Local** [Bricks096](https://ambientcg.com/view?id=Bricks096) | [Undone brick](https://sketchfab.com/3d-models/undone-brick-wall-8f03ab0869e64d618a05b478ff0ec243) | Quixel provides a measured 2.5 m repeat. |
| Timber | Miss | [Wooden Planks](https://www.fab.com/listings/3b30abfe-7cd3-40bf-b721-f377c06c83c9) | **Local** [Weathered Planks](https://polyhaven.com/a/weathered_planks) | [Planks 010](https://ambientcg.com/view?id=Planks010) | [Rotten plank](https://sketchfab.com/3d-models/wood-plank-rotten-2789f8f420f243a9a3e41e9f7f1933ee) | Map the 2 m grain along each board. |
| Shop window and glass | Miss | [Old Wooden Window](https://www.fab.com/listings/7456cb85-e79a-4f3c-8bb1-c1443f5723fc) | Miss | [Facade 010](https://ambientcg.com/view?id=Facade010) | [Painted windows](https://sketchfab.com/3d-models/old-painted-wooden-windows-c60a6fe181e1482d96f9412a20c4a390) | The 1.72 m Quixel opening exceeds the 1.175 m bay by 54.5 cm. Retain the fitted joinery. |
| Watch and display | [Pocket Watch](https://www.fab.com/listings/77bc8f3f-4fe6-4b9d-b472-fe52f489385b) | [Mansion clock](https://www.fab.com/listings/9e3c20e3-ff5e-4904-945a-fec86c4c271f) | [Pocket Watch](https://polyhaven.com/a/pocket_watch) | Miss | Blocked [Museum watch](https://sketchfab.com/3d-models/pocket-watch-f5f6785f33234709bc297ee27725d5d0) | The original display fits behind the glass. |
| Lantern and metal | Miss | [Wall lantern](https://www.fab.com/listings/d760c233-77a1-4a6f-aa2e-62d66a321e6a) | [Lantern 01](https://polyhaven.com/a/Lantern_01) | [Metal 013](https://ambientcg.com/view?id=Metal013) | [Police lantern](https://sketchfab.com/3d-models/police-lantern-victorian-7466d909ec8c49ea89ab19f09762dcd9) | The fitted lantern aligns with its interior mounting point. |
| Street props | Miss | [Wooden Barrel](https://www.fab.com/listings/e0ebc7b5-c4af-49b2-a4c3-10dbb390e6ea) | [Barrels 01](https://polyhaven.com/a/wooden_barrels_01) | Miss | Blocked [Barrel](https://sketchfab.com/3d-models/barrel-434aef09ddf242dc89680ed4927dcf3c) | Keep the grounded closed barrel. |

The [supplemental inventory](../../../tools/DC021/Scans/supplemental.json) records licences, attribution, access restrictions and checksums. Local availability alone does not establish that a scan was used in the saved map.

### Poly Haven

The [source manifest](../../../tools/DC021/Scans/scans.json) records the acquisition step. It includes direct download links, authors, provider checksums, local SHA-256 hashes and channel conventions. The six JPEGs remain under `D:\Hackathon\Assets\DC021` on Shadow. No source packs are included here.

Charlotte Baglioni’s Cobblestone Pavement covers 2.5 × 2.5 m at 1,638.4 source pixels per metre. Dimitrios Savva photographed Weathered Planks and Dario Barresi processed it. The tile covers 2 × 2 m at 2,048 source pixels per metre.

Both sets use the [Poly Haven CC0 licence](https://polyhaven.com/license). Poly Haven [describes photographic capture](https://docs.polyhaven.com/en/faq). The individual records leave the choice of photogrammetry or photometric stereo unspecified.

Each set contains 4096 × 4096 diffuse colour, DirectX tangent-space normals and separate roughness. Read colour as sRGB and the other maps as linear data. The normal already uses negative Y. Roughness is in red. All six file sizes, dimensions and hashes matched the manifest, totalling 57,472,774 bytes. These measurements describe the source files. Texture streaming and material mapping determine how much detail reaches the screen.

### Fab and Quixel Megascans

The first search found free listings without a matching local copy. On 24 December 2026 the owner confirmed acceptance of the Fab EULA and supplied two private 4K Unreal packages. The wall in that delivery has a different listing ID from the sandstone considered earlier. Keep the packages and extracted source files out of the repository. The Poly Haven CC0 terms apply only to the Poly Haven assets.

Both archive hashes matched the supplemental inventory. Stone Wall `vmiibjkn` has SHA-256 prefix `55f4dd9ad885` and Cobblestone `tbjjai0s` has `a79ce4090a89`. The [earlier wall candidate](https://www.fab.com/listings/e29f62c8-1aee-48e9-94fa-0a2b8fe4e05e) measures 4 × 1 m and remained a candidate only.

Both supplied archives contain 4096 × 4096 base colour, normal, packed ORM and height PNGs. Base colour uses sRGB. ORM stores ambient occlusion, roughness and metallic in the red, green and blue channels respectively. Read ORM and height as linear data.

The normal convention depends on the source. Comparing the green channel with the downward height gradient gave positive correlations of 0.71 on the wall and 0.78 on the cobbles. That indicates OpenGL +Y in these raw Quixel PNGs. Invert green once for a direct Unreal texture import. Check for an existing conversion if using an intermediate importer. The Poly Haven files above already use DirectX normals.

### ambientCG and Sketchfab

ambientCG lists Bricks096 as surface photogrammetry under [CC0 1.0](https://docs.ambientcg.com/license/). All three local 2048 × 1024 files matched their hashes. The source lists no usable physical dimensions. A 2.4 × 1.2 m tile would assume four 30 cm courses.

Sketchfab’s indexed listing credits pixel008 for the scanned Barrel under CC BY. Live access required JavaScript verification and the licence version remains unconfirmed. Reuse would require verifying the version and crediting the object, creator, source, licence and modifications. Virtual Museums of Małopolska lists the historic Pocket Watch as CC0. Its live listing was unavailable for verification. The scan method and scale remain uncertain. Neither model was acquired.

## Unreal graphics application matrix

The game session recorded these settings in `ClockmakerCourtFrames/Capture.log` at lines 585, 613, 1085 and 1863–1886. `Applied.json` identifies the level actors and camera overrides. A method selected by the renderer does not establish how much it contributed to a specific pixel.

| Technique | Observed in Clockmaker Court | Application or remaining check |
| --- | --- | --- |
| Nanite | `r.Nanite=1` globally. The importer disables it on the three new shop meshes. | Keep the glass and opaque parts together. No claim about Nanite draw counts. |
| Lumen GI and reflections | Both method queries returned 1. Mesh distance fields are enabled. | The window and road also use analytic glints. A rendering breakdown would be needed to isolate Lumen’s contribution. |
| Hardware ray tracing (HWRT) | The renderer reports `r.RayTracing=0`. | No hardware hit lighting was measured. |
| Virtual shadow maps (VSM) | Enabled. A non-Nanite marking queue overflow appears at line 1717. | Profile large casters before adjusting shadow budgets. The captures establish no frame-time or VRAM target. |
| Niagara | [Rain](../../../tools/DC017/Rain/rain.py) uses a time-driven translucent material on world-space paths. No Niagara system verified. | Consider particles for discrete splashes only if close views need them. |
| Volumetric fog and Sky Atmosphere | Both queries returned 1. The level contains ExponentialHeightFog, SkyAtmosphere and SkyLight. | Cool haze separates the arch and the tower without hiding the bell. |
| Material Layers and decals | The court blends wear, height and wetness in material graphs. No dedicated Material Layer asset or new decal was used. | Check for crossed joints before adding local stains. |
| Substrate | The runtime query returned 0. | The shop uses conventional translucent glass and surface materials. |
| Procedural Content Generation (PCG) | The occupants and architecture use authored placements. No PCG execution verified. | Keep the measured passage and door clearance. Larger-scale scattering is outside this court. |
| MetaHuman, Control Rig and Motion Matching | Daniel and the working figures are static mesh placements. No character system was exercised. | Revisit character shading, foot placement and locomotion when the street supports walking. |
| Temporal Super Resolution (TSR) | Anti-aliasing method 4 at 100% configured screen percentage. | Inspect fine glazing bars and rain during playback. Stills cannot show temporal stability. |
| Post Process Volume | The [hero camera](../../../tools/DC020/Hero/hero.py) uses manual exposure and bias −10. No Post Process Volume was found. | Camera exposure remained fixed across the four views. |
| Path Tracer | Ray tracing disabled. All four views use the game viewport. | No offline reference was rendered. |

The installed UE 5.9 sources under `Engine/Source/Runtime` define these query values in `Engine/Classes/Engine/EngineTypes.h` lines 451–487 and `Engine/Private/SceneView.cpp` lines 248–257 and 2171–2177. The hardware requirement for the Path Tracer is checked in `Renderer/Private/PathTracing.cpp` at line 3890.
