# DC026 art integration

The corrected level is `/Game/ClockSutherlandPassage`. The English milestone report belongs to the Coordinator in [DC026](../README.md). These notes describe the private build and its audit trail. They add no assets to the repository.

## Reading the evidence

Resolve the following paths under `C:/Hackathon/DC026`. The game module keeps the DC025 log prefix. Match the level name in each log before comparing results.

| Map | Evidence under `Evidence/` | Use |
|---|---|---|
| DuskSutherlandPassage | First, FirstAngles, FirstHWRT, Run.log, Map.json | Retained first comparison. Street textures were still resolving. Prefer RainLater. |
| SettsSutherlandPassage | Final, FinalAngles, FinalHWRT, FinalRun.log, FinalMap.json | **Rejected**. StoneBed's axes were reversed. The movement sweeps passed even as the mesh crossed the workshop floor. |
| ClockSutherlandPassage | Aligned, AlignedAngles, AlignedHWRT, AlignedRun.log, AlignedMap.json | Axis repair only. Use Aligned/Street.png and RainLater.png for the comparison. |

The initial coordinates were in UE uphill/right/up centimetres. The reusable GLB writer takes Blender right/uphill/up metres. The corrected export swaps the first two axes for the bed and its normals, preserves UVs, and reverses the winding to keep the surface facing up. `Models/Packed/alignment.json` records the resulting bounds. The bed spans X −500 to 1000 and Y −300 to 300 cm. The two water extremes are Y −289.88 and 284.13. The crown and gutter stop well before the workshop doors at Y480.

## Build responsibilities

- `private_stage.py` isolates the DC025 project content, config, binary, descriptor and C++ source. It hashes the originals, copies and prior evidence. The verified source and DLL stay unchanged.
- `model.py` uses Blender and the existing mesh readers. `architecture.py` builds the stair, stone opening, belfry and receding rows. `drainage.py` shapes the verge, ironwork and irregular stones. The 16 distant tenements and stairs are scenery. The playable boundaries stay fixed.
- `stage.py` saves the first new map. `surveys.py` imports the [selected CC0 scans](../Scans/coverage.json) in separate colour and linear material channels. The two stone and slate surveys are tiled at 250 and 300 cm respectively. `model.py` fits copies of the gutter sections, couplings and outlets at 70% scale. `dusk.py` sets practical lights, distance fog and one duplicated stateless Niagara system. Shelter uses a bounded spawn region and travel limits. It does not simulate roof collision or water flow.
- `pack.py` and `seat.py` preserve the failed intermediate for audit. They tighten 970 stones outside protected patches, lower the drain tray, remove surviving curb caps and fit eleven shallow water surfaces to the bed. The surface adds the DC025 Poly Haven cobblestone_05 diffuse and DirectX normal alongside the existing roughness. The wet response still includes the inherited shader's simulated reflection term. The handheld camera and collision code are unchanged.
- `pack.py --align` computes and checks the axis repair using the Blender script arguments after `--`. `align.py` imports that mesh into a new copy, validates both slots, actor bounds and all 31 tagged blockers, then saves. The first and rejected maps are retained for comparison. The staging scripts require fresh destinations and are not update commands.
- `run.py` guards private offscreen engine invocations and hash checks. `capture.py` holds the opening camera and moves only camera actors for disposable angle checks. The native route runs separately. `verify.py` binds source and camera checks to the specific DC026 map and retains the DC025 C5200 freight reference. `profile.py` calculates median and nearest-rank p95 from 100 engine CSV samples per renderer setting. The fixed simulation step does not measure rendering speed. Inspect texture residency and capture readiness before interpreting the profiles.

## Desktop handoff

Use the ordinary renderer after Desktop review. The command below is for interactive use by Desktop. The agent ran only finite, hidden verification sessions.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' 'C:/Hackathon/DC026/Stage/MuirPreview.uproject' /Game/ClockSutherlandPassage -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -NoLiveCoding -NoSound -nop4 -Muir1890
```

Walk uphill about 2 m, turn right, pass the doors and continue 3 m. Turn left, approach the bench and look back at the window. F toggles inspection from the workshop side within 185 cm. Retrace the same opening. Use WASD, either Shift with forward movement to run, mouse look, R to recenter and Alt+F4 to exit. See the [control reference](../../DC025/Movement/README.md).

### Observed on the reopened level

Revision `c2fb003`, GPT-6 Codex. Selected level SHA-256 `956fad148a4865f73e7685fc1e25d5677c20f26602b5afa9b3271980ab55528f`. DLL `087e6b9a3818`. Reopened with UE 5.9 D3D12 SM6. Evidence index is `Evidence/AlignedManifest.json`. All files remain private except these scripts and notes.

- In `Stage/Saved/MuirPassage-48A555604085A6899D766BACA9DA152C`, Entry, Threshold, Workshop and Exit show wood indoors with paving outside. Watch shows MUIR and both adjacent marks. The controller test rejected F at 877.38 cm and opened and closed inspection at 148.20 cm. The 2,004 samples cover 34.851 m with one actor. Both jamb stops were at Y446.00 cm. The 69 inward and 74 outward samples through Y618 had at least 40.66 cm capsule clearance. The tested camera crossed at yaw ±90° and pitch −6°. Other angles remain unverified. A straight chord between samples at the right hinge would overlap the camera margin by 0.58 cm. Sampled margins were within 0.0005 cm rounding.
- All 35 movement trials passed. Forward speed was 142 cm/s walking and 320 cm/s sprinting. Mouse reversal braked over 38.82 cm with no lateral drift at four decimals. The test injected input through the controller. Physical keys remain a Desktop check.
- `Evidence/Aligned/Street.png` (`ac30f67075ec`) and `RainLater.png` (`d5cfc3963079`) show moving rain, a visible lane, belfry and localized shop reflections. Frames 480 and 533 are 0.221 simulation seconds apart, 1.139 wall seconds between log traces. Both dumps report one active NS_DuskRain component. The lightweight emitter is set to 1,350/s with 0.974–1.02 s life. No per-particle count was returned. First setup logged an initialization error during asset duplication. Reopened runs showed active rain without that error.
- The side view reveals the stair foot hidden by Muir in Street. Ground shows shallower joints and distinct grates without the earlier brown wedges. Dark pools still have angular edges. Shop shows the interior and clocks through warm glazing. The center road luma percentiles at 10/50/90/99 by the shared method are 32.1/49.6/68.0/82.9. Highlights remain well below C. The horse, street figures, clothing contacts and some repeated paving remain visibly synthetic.

### Configured and measured

The Aligned logs show TSR 4, Lumen GI and reflections 1, VSM 1, volumetric fog 1, sky atmosphere 1, Nanite 1 and Substrate 0. Screen percentage 0 is automatic. Capture output was 1920 × 1080. The lane and leaders have Nanite enabled. Fourteen material usage warnings explicitly predict fallback on Nanite, including SurveyWall, SurveySlate and RainIron. Do not claim these scans rendered on every intended mesh. The VSM non-Nanite marking queue also overflowed.

The two `AlignedProfile.json` samples used the same A4500, matched camera, five-core launch limit, 240 Hz simulation step, offscreen output, uncapped rendering and frame window. Times below are milliseconds from the engine CSV before screenshots.

| Renderer | Frame median / p95 | GPU median / p95 | Requested texture data loaded |
|---|---|---|---|
| Project default | 15.92 / 18.45 | 10.62 / 11.44 | 100% |
| Process-only HWRT | 33.32 / 44.66 | 10.41 / 13.65 | 0.308% |

Hardware ray tracing and its shaders activated with 70.56 MB resident ray geometry. Muir's head and hand were white in both HWRT captures. Reject that mode for preview. Residency differs, so these numbers cannot isolate the cost of ray tracing. Cold starts may initially show incomplete materials. Independent different-model review is pending with Desktop and Coordinator.
