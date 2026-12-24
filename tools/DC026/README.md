# DC-026 · Clockmaker Street in the rain

The comparison follows Detective Daniel Muir, age 23, on the same playable 10 × 15 m street in fictional Edinburgh in 1890. The aim is to see a narrow lane continue under the bridge, distinguish worn stone from standing water and find the watchmaker’s entrance by its light. This is a visual and movement study. It adds no story time.

## What stays fixed

The starting revision is `c2fb003b6ff75c96309be5e11bc7385983e41ef7`. Keep the [DC025 controls and investigation route](../DC025/Movement/README.md) and the original street, workshop, costume, watch marks and engraving. The art target is [C](../../docs/Edinburgh/C.png). The playable baseline is the warmed Street frame from the private DC025 project.

| Read-only input under `C:/Hackathon/DC025/Stage` | SHA-256 prefix |
|---|---|
| `Content/SutherlandPassage.umap` | `62e48186a970` |
| `Binaries/Win64/UnrealEditor-MuirPreview.dll` | `087e6b9a3818` |
| `Saved/MuirPassage-CD03E95342AC0A61B90EA0988C48A98D/Street.png` | `a8e0753936c5` |
| `Saved/MuirPassage-58D6E64743B0FD489DDBEEAD70D02431/route.csv` | `3556dfb2488e` |
| `Saved/MuirPassage-58D6E64743B0FD489DDBEEAD70D02431/run.csv` | `96af6211ce93` |

CD03 contains only the warmed 1920 × 1080 image. The matched camera in `MuirMode.cpp` and the DC025 route starts at (−465, 85, 113) cm with yaw 0°, pitch −1.5° and horizontal field of view 84.342°. The fixed opening view is separate from the moving shoulder camera. The earlier cold Street frame showed unfinished materials. Keep that failure separate from the comparison.

The DC025 warm log identifies an RTX A4500 using D3D12 SM6. It records auto exposure off by default, hardware ray tracing disabled in the project and a non-Nanite virtual shadow marking queue overflow. The capture warmup used fixed simulation steps. Those steps give no measurement of rendering speed.

## What to look for

| Area | Warmed DC025 | Check in the reopened build |
|---|---|---|
| View through the arch | A flat window grid closes the lane. Muir hides the foot of the stairs. | Look for a lit ascent on the left, a receding street and a bell silhouette. Move sideways to check separation of the near and far buildings. |
| Road and drainage | Setts repeat in rows and a black line runs along the curb. | At ground level, look for a shaped channel and broken pools in low spots. As the view moves, check that reflections shift and raised edges stay dull. Check boot contact. |
| Shop and weather | A bright strip over the windows leaves the entrance dark. | Check for amber light on the sill and timber, readable clock hands, a cool distant lane and moving streaks outdoors. Check the doorway for rain leaks. |

### Near-road comparison

The warm frame already has cool tones on the road. It lacks C’s range between dark joints and the brightest reflected light. The measurement below samples the same lower-center rectangle in each image, from 40% to 69% across and 78% to 96% down. It excludes most of the shop and Muir. It does not isolate a material or measure physical light.

| Frame | Sample count | 10th percentile | Median | 90th percentile | 99th percentile | Mean blue minus red |
|---|---:|---:|---:|---:|---:|---:|
| C, 1672 × 941 | 9,234 | 27.4 | 68.4 | 109.0 | 183.3 | 9.0 |
| DC025 CD03, 1920 × 1080 | 12,090 | 24.1 | 48.5 | 63.4 | 79.0 | 8.3 |
| DC026 First, frame 315, 1920 × 1080 | 12,090 | 20.9 | 46.4 | 61.9 | 77.6 | 7.5 |

Sample every third pixel on each axis, starting at the rounded lower bounds and excluding the rounded upper bounds. Sort 8-bit image luma (0.2126 R + 0.7152 G + 0.0722 B) and select the nearest zero-based index to each percentile fraction times the sample count. Use this as a check on contrast alongside the side and ground views. Lifting exposure across the whole street could raise these numbers without improving the water.

## Material and architectural references

The [source register](Scans/coverage.json) records twelve categories across five catalogs. It includes 25 new entries and 35 carried forward from DC024 and DC025. Of the 60 entries, 33 were blocked by access or unresolved rights (12 general Fab, 10 Quixel and 11 Sketchfab). These remain unverified. The other entries comprise 13 misses, nine candidates, two earlier downloads and three new downloads.

Design used Archibald Burns’s [Cowgate, 1871](https://www.nationalgalleries.org/art-and-artists/29874) for the narrow curb and stepped gables, and John Patrick’s [High Street, about 1890](https://www.nationalgalleries.org/art-and-artists/29868) for the spacing of chimneys and the spire. The photographs informed proportions only.

The three new Poly Haven assets are [CC0](https://polyhaven.com/license). They permit adaptations and require no attribution. The original files remain private in `C:/Hackathon/DC026/Scout`. All 11 files matched the provider checksums in the register. The following table describes the source files before integration.

| Asset | Creator | Input checked |
|---|---|---|
| [Stone Brick Wall 001](https://polyhaven.com/a/stone_brick_wall_001) | Dimitrios Savva and Rico Cilliers | 2.5 m repeat, 2K color, DirectX normal and roughness |
| [Roof Slates 02](https://polyhaven.com/a/roof_slates_02) | Rob Tuytel | 3 m repeat, 2K color, DirectX normal and roughness |
| [Modular Metal Gutter](https://polyhaven.com/a/modular_metal_gutter) | Maxim Domnin | 12 source meshes, 16,490 triangles in the full kit, 2K color, OpenGL normal and packed masks |

### Use in the first saved map

`Art/model.py` scales copies of gutter pieces to 70% in Blender and exports the assembled pipe as `Leader`. `Art/surveys.py` imports the nine maps, flips the gutter’s OpenGL green channel and reads scalar roughness from red for wall and slate. It darkens the metal to suggest painted iron. `Art/stage.py` records the resulting bindings in `Evidence/Map.json`. `LanternLane` binds SurveyWall and SurveySlate, `CloseSteps` binds SurveyWall and `Leader` binds RainIron. Side and Shop show the pipe against the masonry and Street shows the distant roofline. Both First logs warn that these materials lack the Nanite usage flag and may fall back to the default material. The bindings prove import and assignment only. Correct rendering of these scans remains unverified.

## First reopened comparison

The private evidence root is `C:/Hackathon/DC026/Evidence`. First used map hash `14d67d61cfac`. See `First/RainLater.png` (`579c2e6d9a4a`) for the settled view. At frame 276, `First/Street.png` still has visibly softer masonry, clothing and door grain. By frame 315 more detail resolves without moving the camera. The earlier automated route also captured an unfinished cold Street image.

The wall filling the arch in CD03 gives way to a lane with staggered rooflines and receding lamps. The bell still merges with part of the roof. `FirstAngles/Side.png` reveals the stair treads after a 110 cm lateral camera move. Muir and the striped awning obscure the bottom of the ascent in the opening view. `FirstAngles/Shop.png` shows legible clock hands, lit timber and a clear entrance. The figures remain stiff and the contact shadows are weak.

`FirstAngles/Ground.png` shows unusually broad dark joints, water crossing stone tops and brown triangular edges at the right gutter. The same defects remain in the settled frame. These observations prompted the single road correction. The brightest reflections lie mostly to the right of the sampled rectangle.

### First rain and shelter check

`Art/dusk.py` duplicates the earlier outdoor Niagara system as `/Game/DuskAssets/NS_DuskRain` with a 14 × 7.3 × 0.35 m spawn volume. The configured rate is 1,350 sprites per second with lifetimes of 0.974–1.02 s. These parameters describe the emitter. The debug image provided no reliable live particle count.

`First.log` reports the component active at frames 274 and 313. Streaks move against the books and the sky between frames 276 and 315 (0.271 simulated seconds apart). Texture streaming also changed during that interval. For a separate check, `FirstAngles.log` records Shop at frame 291, particle rendering disabled at 298 and DryShop at 316. Streaks visible in front of the shop visitor disappear while the clocks and lit doorway remain. That toggle affects all particles. The view from outside cannot rule out every leak under cover.

### First gameplay and timing evidence

The first offscreen `-MuirRunTest` run used the DC025 gameplay DLL and the DC026 world. `Art/verify.py` uses the DC026 source and collision records with the historic DC025 camera benchmark. See `Run.log` and `MuirPassage-C0592AA14CC8A8AD8477CDB4777039E6.txt`. The 34.83 m route recorded 1,911 samples, two distinct jamb stops at Y446, 59 visible inbound and 68 visible outbound crossing samples and the watch interaction. Both Shifts reached 320 cm/s and release returned to 142 cm/s. A simulated mouse reversal braked in 0.246 s. A line between two eye samples would penetrate the right hinge margin by 0.95 cm. The samples themselves were within 0.0005 cm of the limit.

In `First/Profile(20261224_204610).csv`, the 100 recorded frames after 143 deferred steps give a median frame time of 26.51 ms and a 95th percentile of 35.18 ms. GPU times were 13.04 and 15.20 ms respectively. These are native CSV counters from the opening view on the RTX A4500 at 1920 × 1080 output, five CPU cores and a fixed 144 Hz simulation step. The 95th percentile uses nearest rank. The renderer reported automatic screen percentage. Internal resolution was unconfirmed. Detail was still resolving later in this run, so these numbers cannot establish steady gameplay performance.

### Isolated hardware ray tracing comparison on First

The two runs used the same map, opening camera, output size, fixed simulation step and capture schedule. Each CSV contains 100 samples. `FirstProfile.json` identifies the CSVs and hashes. The game log confirms the renderer switch, and median resident ray tracing geometry increased from zero to 69.32 MB.

| First run | Frame median / p95 (ms) | GPU median / p95 (ms) | Frame 315 |
|---|---:|---:|---|
| Project default | 26.51 / 35.18 | 13.04 / 15.20 | Skin and stone detail visible |
| HWRT override | 29.90 / 35.77 | 10.98 / 13.35 | Muir’s head and hand appear white and unshaded. The shop jamb remains soft. |

Keep the project default for viewing. The HWRT image failed the character check. Streaming differed during profiling, so neither the lower GPU median nor the higher frame median isolates the cost of ray tracing. The screenshots do not establish a steady-state noise comparison.

Both logs report Lumen GI and reflections selected, Nanite and volumetric fog enabled, and a non-Nanite virtual shadow marking queue overflow. The default First CSV shows 0.094 MB of Nanite root data and a median of 239 shadow-depth draw calls. Median render-thread scopes were 0.075 ms for volumetric fog and 0.045 ms for stateless Niagara. These are aggregate counters and CPU timings. They cannot establish individual GPU costs, a specific Lumen reflection path or the fraction of meshes drawn with Nanite.

### Rejected road export

Do not launch `/Game/SettsSutherlandPassage` (`1c4eb3252c3f`). Despite the name, `Evidence/FinalMap.json` describes this rejected intermediate. The road covers part of the workshop floor in `Stage/Saved/MuirPassage-122C934F4E8717859115E4B655358CF8/Threshold.png`. The exported StoneBed joint mesh spans −5 to +10 m across the glTF X axis, while the adjacent TightSetts stones span approximately −3 to +3 m. The long and short horizontal axes were exchanged. The only approved repair to this export is to restore its orientation and verify the floor again.

## Selected build

Use the [default launch command](Art/README.md) for `/Game/ClockSutherlandPassage` (956fad148a48). The aligned bedding ends at Y300. The threshold capture confirms visible timber. AlignedRun.log identifies the world and output folder 48A55560. The recorded 2,004 samples cover 34.85 m, both jambs, two crossings, watch inspection and sprint release. QA verified 1,871 protected and 306 aligned records.

Material approval remains open. Five Dusk materials triggered Nanite fallback warnings and virtual shadow map overflow persists. Forced hardware ray tracing showed white skin and only 0.308% texture residency versus 100% on default. The short timing captures cannot isolate tracing cost. Review water edges and shadow stability in motion next.

## Controls

Use WASD to walk, either Shift with W or a forward diagonal to run, the mouse to look around and R to recenter. Turn right before the horse and enter the shop. Turn left inside, follow the aisle and look back toward the window. Approach the watch between the stools and press F to inspect. Press F again, then return to the street through the same door.

Check that the same detective moves continuously, both jambs stop him, the watch rejects a distant attempt and the view returns after inspection. Verify running, release and reversal through the player controller. Record physical keyboard and mouse testing separately.
