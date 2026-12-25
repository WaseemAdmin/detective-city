# DC028 · Benchmark B

GPT-6 Codex, a61a3aa and HighSutherlandPassage 6d53e1fea2d7. Reopened traversal passed. The street is a partial visual match to C. This is a timed environment study.

## Desktop preview

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' 'C:/Hackathon/DC028/Stage/MuirPreview.uproject' /Game/BenchmarkBSutherlandPassage -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -NoLiveCoding -NoSound -nop4 -Muir1890
```

WASD moves Detective Muir. Either Shift runs forward, including diagonals. Look with the mouse. R recentres. Enter on the right, turn left inside, face the bench and use F within 185 cm. Alt+F4 exits.

## Integration

- `private28.py` checks the copied map, DLL and prior matched view. Desktop provided the isolated project and road. `masonry.py` and `casement.py` build a second arch ring, weathered masonry, a recessed sash and layered timber framing. `model.py` exports the six fitted assemblies. `finishes28.py` combines stone and runoff, weathered planks, prop maps and translucent glass. The gas cores use emissive geometry with separate practical lights. Reflected highlights on the chimney are approximated.
- `stage.py` makes First, runs Desktop's street28.install once, binds the assemblies and adjusts spill. `props.py` filters complete groups from copies of Freight and ShopRow, retaining the two invisible stand-in slots. `candidate.py` clones First, binds the new Library and Haul, adds casks, enables Nanite usage on a separate CopingMoss material and runs Desktop's edges28.restore once. Map.json records West28, Rise28 and Far28 visual extensions and all 31 original solids. No controls changed.
- [Shared input register](../Scans/coverage.json) covers 22 categories and five catalogs. 62 blocked cells remain unverified. CC0 Poly Haven inputs include Josh Dean’s street_lamp_02 adapted for exposed mantles, James Ray Cock’s wooden_barrels_01 fitted to the freight area, Charlotte Baglioni’s cobblestone_pavement and Dimitrios Savva’s rectangular_paving on Desktop surfaces. Prior timber, rock and leak inputs remain in the private project. See Map.json for actual bindings. Intermediate exports alone do not prove use.

## Reopened evidence

Under C:/Hackathon/DC028/Stage/Saved, Evidence retains First 9a7dbfbcf132. EvidenceB holds B 649557f90575. `selected.py` uses `run.py` and `capture.py` to serialize the save and five finite UE5.9 D3D12 SM6 games. Detail ran last. `audit.py` checks world, profiles, diagnostics, 2,361 protected hashes and First before indexing B. Review Profile.json, Manifest.json and the individual command and log files.

- RainLater 6ea597453b96 at 1920 × 1080 matches DC027 camera 25906249f668. The dark gap between workers and cart disappears. Mean encoded Rec.709 luma at X853–895, Y544–562 rose from 47.3 to 81.9 of 255 versus First. A lighter distant band remains. The stair lamp now shows an inner source through dark glass. The casks replace bright parcels and blocky books. C still has better contact shadows, less repetition, brighter puddle reflections, more natural figures and a stronger skyline. Some old lamps still clip white.
- PlayLater shows the ordinary camera. Road shows the grate and puddles. Facade preserves the clocks and entry. Stair shows the sash. Landing and LandingSide retain a visible change of paving near the door with no obvious flicker in these two samples. Depth is soft. These diagnostic viewpoints cannot prove stability in motion.
- Street frames 480 and 533 bracket 0.221 s of fixed simulation. NS_DuskRain was active two frames before each shot. Rain streaks are visible. No isolated particle count or attribution test here.
- Configured TSR, Lumen GI and reflections, Nanite, virtual shadow maps, fog and atmosphere. Hardware tracing was disabled by project settings. Substrate was off. No material compile or missing Nanite usage warning in the five game logs. Each logged one non-Nanite VSM queue overflow. No asset-level Nanite visualisation.
- Two 100-frame CSV windows at fixed simulation step. Matched frame median/p95 24.67/36.70 ms and GPU 11.15/16.47 ms. Ordinary frame 26.75/34.95 ms and GPU 12.98/15.76 ms. Only the last 43 matched samples showed 100% desired data loaded. Normal frames 267–366 reported 1.59%. Residency at frame 462 is unknown. These windows include streaming and cannot establish sustained preview FPS.
- MuirPassage-AA38891B4A3BE7208E0964913C10AEE2 contains 14 captures and both CSVs from the sole MuirRunTest. One actor walked 34.78 m across 1,606 samples. Both jambs stopped at Y446. F rejected at 877.38 cm and toggled at 150.32 cm. Watch shows MUIR and both marks. The timber floor and return remain clear. 35 trials, ten stops and 864 run samples passed. A straight interpolation at the right hinge would overlap the camera margin by 1.03 cm. Sampled crossings at yaw ±90°, pitch −6° cleared by 47.41 cm. Physical keys, other angles, real-time streaming and independent signoff remain separate checks.
