# DC028 · Clockmaker Street environment benchmark

**Candidate B scored 5.5/10 against the 6/10 visual target. The measured route and frozen evidence passed.** The benchmark covers the existing 10 × 15 m street in fictional Edinburgh, 1890, with Detective Daniel Muir in frame. B restores the uphill road, gives the arch more depth and shows a distinct light source inside the stair lantern. In ordinary play, repeated casks obscure the bottom steps, the new trim masks the Sutherland lettering and Muir's boots lack convincing contact shadows. Wet joints read well near the grate, but the lane lacks the broken amber reflections in [C](../../docs/Edinburgh/C.png).

## Independent verdict

GPT-6 Codex QA reported the visual score on Work #79, comment `5937b74a`, after reviewing the ordinary view, matched pair and details. In the matched center-road region, QA measured 99th-percentile image luma of 77.7 in B, 80.7 in DC027 and 183.3 in C on a 0–255 scale. This describes the brightest part of that image region. It cannot isolate material response from lighting or exposure.

QA traced 24 road and prop inputs to the source register and checked the art bindings separately from the movement validator. GPT-5.6 Luna passed the independent code review with coverage limits and reported no blocking source defect. Physical input, foot contact, texture residency at frame 462 and sustained performance remain open. The benchmark stops at B. Director acceptance and publication are separate decisions.

## Selected build for Desktop

The selected world is `/Game/BenchmarkBSutherlandPassage` (SHA-256 `649557f90575578e68ca309e8a7b851eeddb2155f72180082b0b647529bf57d7`). Desktop owns interactive launch. The following PowerShell command is provided for that handoff.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' 'C:/Hackathon/DC028/Stage/MuirPreview.uproject' /Game/BenchmarkBSutherlandPassage -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -NoLiveCoding -NoSound -nop4 -Muir1890
```

Walk with WASD, look with the mouse, use either Shift to run forward and press R to recenter. Enter the shop on the right, turn left to the bench and use F to open and close the watch inspection.

## Baseline and comparison

Use source revision `a61a3aa` together with the private DC027 map `/Game/HighSutherlandPassage`. The local project and licensed originals stay outside the repository. Desktop created `C:/Hackathon/DC028/Stage/MuirPreview.uproject`. The coordinator checked the copied map and gameplay DLL against the expected SHA-256 prefixes `6d53e1fea2d7` and `087e6b9a3818`. The protection inventory is `C:/Hackathon/DC028/Protected.json` (`6aa875de87e4`). Preserve it for comparison after reopening.

| Existing image | SHA-256 prefix | What to compare in DC028 |
|---|---|---|
| [C](../../docs/Edinburgh/C.png) | `aa876959c07a` | Read the ascent through the arch, the lamp inside glass, the shop behind the timber frame and the broken reflections along the gutter. |
| [DC027 ordinary view](../../docs/Phase-00/GameplayScreenshots/PlayLater.png) | `b00ff1d39ef4` | Judge at player distance first. Check how the display, arch and foreground props read around Muir. |
| [DC027 settled view](../../docs/Phase-00/Audit/RainLater.png) | `25906249f668` | Match the previous game camera. Compare the height and relief of the arch, masonry wear, recessed openings and visibility of each lantern's light source. |
| [DC027 road](../../docs/Phase-00/GameplayScreenshots/Road.png) | `99aedd9617e5` | Look for abrupt black pools crossing the joints, exposed bedding, drainage at the grate and changes in stone height. |
| [DC027 shop](../../docs/Phase-00/GameplayScreenshots/Facade.png) | `2617a044e368` | Check the depth of the window reveals, glass, timber and display. Inspect pavement contact at the timber threshold. |

The [Phase 0 camera record](../../docs/Phase-00/CURRENT_PROJECT_STATUS.md) distinguishes the ordinary follow camera from the fixed comparison. For the latter, use 1920 × 1080 at (−465, 85, 113) cm, yaw 0°, pitch −1.5°, horizontal field of view 84.342° and manual exposure bias −10. Check the actual renderer, exposure and texture residency in each run. C is artwork with an unknown lens. Compare detail views separately and disclose any changes in angle.

## Integration boundary

Desktop owns `Stage` isolation and the `Road` module. Art is the sole Unreal writer. In the unsaved copy destined for `/Game/BenchmarkSutherlandPassage`, Art places `tools/DC028/Road` first on the Python import path and calls `street28.install()` once before saving. Record its returned dictionary with the map evidence.

Desktop's [installer](Road/street28.py) replaces two inherited components under a fresh `/Game/DC028Road` namespace. It leaves ShopRow and its `Slot_Flag` binding unchanged. In B, Art's filtered copy of ShopRow is Library and still binds `Slot_Flag` to WornFlags. The original Ascent kerb and drain bars keep their transforms. The coordinator checked both private GLBs against `C:/Hackathon/DC028/Road/Survey.json` by SHA-256 and triangle count and read the local bounds from each export. The table gives their intended placement in UE centimetres.

| Component | New mesh | SHA-256 prefix | Triangles | Intended footprint |
|---|---|---|---:|---|
| WornCourses | Setts28 | `4131bc23c3bc` | 800,000 | X −500 to 1000, Y −300 to 300 |
| CutBed | Flags28 | `d7c1b65a9b11` | 132,160 | X −402 to 424, absolute Y 318 to 438 |

Desktop reports 0.17–0.56 cm of clearance over the original flags. Inspect the edges for flicker and gaps in the reopened build. The new flags end 2 cm before the movement code starts blending the grade at Y440 cm to a floor height of 2 cm at Y480 cm. Check both crossing directions.

Design supplied the 250 cm cobblestone pavement and 200 cm rectangular paving sets. [Stock verification](Road/stock28.py) checks four channels per set. The [Blender survey](Road/survey28.py) scales the relief and lowers the road beneath the grates. The displacement amplitudes are authored. The material uses a height-dependent wetness mask to vary color, roughness and normal strength. Assess the visible result separately from the material settings.

## Sourcing and limits

The [source register](Scans/coverage.json) (`0bb2edf47df1`) records all five catalogs for each of 22 categories. Design cites 82 prior records and 28 new or refreshed records. The coordinator counted the following outcomes and checked the recorded digests of 36 stock files and 16 new files. A catalog record may describe a set of several files.

| Catalog | Blocked | No suitable match | Candidate | Stock | Downloaded |
|---|---:|---:|---:|---:|---:|
| Fab general | 21 | 1 | 0 | 0 | 0 |
| Quixel Megascans | 20 | 2 | 0 | 0 | 0 |
| Poly Haven | 0 | 7 | 6 | 6 | 3 |
| ambientCG | 0 | 7 | 14 | 1 | 0 |
| Sketchfab | 21 | 1 | 0 | 0 | 0 |

The 62 blocked records cover unavailable listing pages, unverified local entitlements, authentication requirements and purchase flows. They are excluded from completed searches. A listing marked free cannot establish a local grant. The 18 misses describe searches that found no qualifying result.

Design obtained three CC0 inputs from Poly Haven. Charlotte Baglioni's [Cobblestone Pavement](https://polyhaven.com/a/cobblestone_pavement) supplies the missing height image for the existing road set. Dimitrios Savva's [Rectangular Paving](https://polyhaven.com/a/rectangular_paving) supplies the four sidewalk channels. James Ray Cock's [Wooden Barrels 01](https://polyhaven.com/a/wooden_barrels_01) provides an eleven-file kit for a single fitted cask. The stock [Street Lamp 02](https://polyhaven.com/a/street_lamp_02) by Josh Dean has an electric bulb. Check the adapted light source and glass at player height. The register describes selections before integration. Actual bindings and visible use require the saved level and reopened captures.

## First build and decision

Desktop observed narrower joints, drainage and variable reflections in a disposable road-only test. The first integrated map is `/Game/BenchmarkSutherlandPassage` (`9a7dbfbcf132`). Preserve its evidence in `C:/Hackathon/DC028/Stage/Saved/Evidence`. The two game logs identify this world and Daniel. All 31 collision rows in `Map.json` (`729c110ce4fe`) match DC027. The 14 files in `Content/DC028Road` have aggregate SHA-256 `f662fdcd08b43147587f30f589bb9fc6097d7039334abc2be51264563d233a94`. Hash the ordinally sorted UTF-8 lines made from each Stage-relative path with forward slashes, one space, its lowercase SHA-256 and LF.

| First evidence | Observation |
|---|---|
| Street at frame 480 and RainLater at 533 (`22c96ecff5d3`) | The arch has more variation between stones. The stair lamp now shows a bright inner source. A dark horizontal band crosses the uphill lane near pixel (875, 554), between the figures and the cart. |
| Play at frame 407 and PlayLater at 462 (`84e28fa23ab8`) | The road has narrower joints than DC027. The striped parcel stack touches the silhouette of Muir’s bag. Bright repeating books compete with the new cask on the left. |
| Street.log and Normal.log | Both report the default material replacing BM_Moss because the Nanite usage flag is missing. Both report a virtual shadow map queue overflow. The logs do not establish which pixels the overflow affected. |

The original WornCourses mesh extends approximately from X −1502 to 4602 cm. Setts28 spans X −500 to 1000 cm. Replacing the complete component removed the exterior road at both ends. The visible uphill break warrants a check from the same camera after restoring the continuation.

## Corrective candidate and reopened views

The owner authorized one corrective candidate with separate `Stage/Saved/EvidenceB` outputs. The B precedes Sutherland because the unchanged native check in `MuirPassage.cpp` requires the suffix `SutherlandPassage`. Art bound a separate CopingMoss material, replaced the foreground clutter, called Desktop's `edges28.restore()` and recorded all three parts in `Map.json`. The original 14 road package hashes and the DLL matched the first build.

The [continuation meshes](Road/continuation28.py) cover X −1500 to −500 cm (West28) and 1000 to 4600 cm (Rise28 and Far28). The [edge installer](Road/edges28.py) uses the existing Setts28 material and disables collision. Include `Content/DC028Edges` in the candidate manifest. The coordinator verified the three GLB digests against the installer. After applying the planned offsets, all 401 paired positions and UVs at each join matched exactly, including the split at X 2785.306 cm. This checks exported geometry. Assess the rendered seam separately after import.

| Reopened PNGs under EvidenceB | Coordinator observations |
|---|---|
| Street, RainLater (`6ea597453b96`) | The black strip between the figures and the cart is gone. A lighter band remains farther up the lane. The arch shows deeper masonry courses. The left lantern has a bright source framed by dark panes. Several older lanterns still read as solid white. |
| Play, PlayLater (`7c04442ef280`) | Four similar casks cluster across the stair foot. The new shop projects farther into the view. Its trim hides much of the painted name. Ground contact under Muir and the cart remains weak. |
| Road, Depth | Compared with DC027 the joints are much narrower and the abrupt black pools are gone. Wet highlights collect at the grate. The center remains evenly lit and the distant street is sparse. |
| Facade, Stair | The timber frames have depth and clocks remain visible inside. The amber highlight on the center upright is intense. The upper sash sits back behind a projecting sill. The stair wall looks soft in this close view. |
| Landing, LandingSide | A straight color change separates the cooler rectangular paving from the inherited tan apron. Both views show the timber floor inside. These stills cannot establish whether the transition flickers in motion. |

The final Detail run captured Stair, Landing and LandingSide. That second landing angle brings the total to ten comparison images and fourteen route and sprint images. The early Street frame in the route folder is separate from the fixed comparison pair.

## Evidence and limits

The coordinator rehashed all 272 entries of `C:/Hackathon/DC028/Stage/Saved/EvidenceB/Manifest.json` (SHA-256 `5ab293545a9f10b42537f82f08ca25200911cc957164317ab5975e89fbd72f73`), all 112 entries of `First.json` and 2,361 entries of `C:/Hackathon/DC028/Protected.json`. All matched, including the exterior packages. The manifest includes the [integration record](Art/README.md), [road record](Road/README.md) and [isolation script](Stage/isolate.py) (`d5c590c7f660`). The source register, [route checker](Movement/check_benchmark.py) (`a039cb6c0e12`) and this guide are separate.

### Rendering and streaming

All five B game logs identify UE 5.9 D3D12 SM6 and the selected world. Each logged one virtual shadow map queue overflow. None logged a material compile error or missing Nanite usage flag. The profiles report Nanite, Lumen GI and reflections, volumetric fog and virtual shadow maps enabled, with hardware ray tracing off.

The coordinator recalculated median and nearest-rank p95 from the two 100-row CSV windows on the RTX A4500 at 1920 × 1080. The captures use a fixed simulation step. These short windows cannot establish sustained real-time performance.

| Sample window | Frame median / p95, ms | GPU median / p95, ms | Texture streaming |
|---|---:|---:|---|
| NormalProfile, 100 samples | 26.75 / 34.95 | 12.98 / 15.76 | 1.5911% desired data loaded throughout frames 267–366. Residency at Play frame 407 and PlayLater frame 462 is unknown. |
| StreetProfile, 100 samples | 24.67 / 36.70 | 11.15 / 16.47 | Only the last 43 consecutive samples reached 100% with zero pending data. |
| StreetProfile, last 43 samples | 22.46 / 27.08 | 10.95 / 11.78 | This subset precedes Street frame 480 and RainLater frame 533. |

Desktop owns the independent late real-time Normal view and `ListStreamingTextures` after the video. Those diagnostics are outside this freeze. Detail was the final agent run.

### Gameplay

The [offline checker](Movement/check_benchmark.py) uses the full manifest digest supplied by Art. Gameplay verified 17 protected inputs and 31 collision volumes. The `DC025 output=` line in B's `Run.log` selects `C:/Hackathon/DC028/Stage/Saved/MuirPassage-AA38891B4A3BE7208E0964913C10AEE2`. One actor walked 34.78 m across 1,606 samples. Both jambs stopped the actor at Y446 cm. All 60 inbound and 59 outbound crossing samples were visible through Y618. F rejected at 877.38 cm and opened and closed the watch at 150.32 cm. Gameplay confirmed MUIR and the two rim marks, followed by a stopped return to the street.

All 35 simulated run trials passed. Either Shift reached 320 cm/s forward and diagonally. Release and lateral travel measured 142 cm/s, reverse 93 cm/s. A 180° reversal braked over 40.20 cm in 0.260 s. Physical input, oblique entry and sole contact remain unverified. Threshold and Exit still crop the trailing boot. Near the hinge the camera boom contracted 33.67 cm in 17.74 ms. Straight interpolation between samples 853 and 854 crossed the probe margin by 1.03 cm. The sampled sweeps remained clear within precision.
