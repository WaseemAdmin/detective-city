# DC025 · Detective Muir enters Sutherland’s shop

## Desktop launch

Use the isolated 1890 map after integration and verification. Keep the existing DC024 owner session separate.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' 'C:/Hackathon/DC025/Stage/MuirPreview.uproject' /Game/SutherlandPassage -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -NoLiveCoding -NoSound -nop4 -Muir1890
```

Walk uphill about 2 m, turn right toward the shop, cross the kerb and walk through the open doorway. Continue about 3 m past the entrance. Turn left, walk along the clear aisle and look back toward the windows. Approach the watch between the two seats. Press F within 185 cm on the workshop side of the bench. Press F again to return to the same position. Retrace the aisle and walk out through the same opening.

| Input | Effect |
|---|---|
| W/S | Walk forward or backward relative to the camera. Release to brake. |
| Either Shift + W, WA or WD | Run forward or diagonally. Release Shift while holding W to ease back to walking. Sideways and backward input alone stay at walking speed. |
| A/D | Walk left or right. Muir turns into his path independently of camera yaw. |
| Mouse | Look around. The default is 0.10° per raw count with a 12 ms exponential filter. |
| = or − | Increase or decrease sensitivity in 20 percentage point steps, from 40% to 240%. Numpad +/− also work. |
| R | Recenter the view behind Muir in place. |
| F | Toggle the fixed watch close-up. |
| Alt+F4 | Exit the focused window. |

Tab has no assigned action. The map uses a single street spawn and one continuous play area. There is no separate workshop start.

## Implementation

The module is derived from the verified DC024 movement source at `077cd61`. The project and script names remain compatible with the original private assets. The Stage contains its own binaries and content.

- `MuirMode.cpp` uses one 34 cm radius capsule with two sweep passes against tagged `MuirBlock` solids. Camera collision uses a 13 cm sphere. The shoulder offset narrows through the entrance. The boom and sole correction blend from street to workshop distances. The 1890 detective spawns once.
- `Ground` follows the road crown through Y300, the kerb to Y318, then the 4% pavement grade. The landing from Y440 to Y480 blends to a level floor at Z2. Coordinates are Unreal centimetres. The opening spans X−25 to X125 near Y480–550.
- `MuirPose.cpp` and `MuirGait.cpp` retain the private DC023 fit and installed MetaHuman full-body sequences, post-collision stride timing, crossfades and saved walk phases. A sharp turn brakes into a pivot. Backward travel keeps the reverse loop.
- `MuirMode.cpp` applies Shift only to positive net forward input. The normalized input keeps the same 320 cm/s run target on a diagonal. Acceleration and braking use 670 cm/s². The full-body pose blends to the installed `AS_MH_Neutral_Run_Loop_F` above the midpoint between walking and running speeds. The gait retains four samples for overlapping idle, reverse, walk and run transitions.
- The camera sweeps to the full target each frame. It immediately shortens to a closer hit and recovers along the current clear ray with exponential easing, capped at 300 cm/s and 10 cm per update. Matched and inspection views remain deliberate cuts.
- During a sprint reversal, `Travel` retains the last world-space travel direction until braking finishes. It includes pending mouse rotation when detecting a reversal, so smoothing cannot split a large turn into smaller steering inputs. After planting, the body turns into the new path before acceleration resumes.
- `MuirPassage.cpp` injects keys and mouse counts into the player controller. The first shot uses the DC024 street lens. The route then uses the gameplay camera and normal F inspection. It tries both jambs from outside, walks in, inspects, closes the view and walks out. There are no scripted position assignments during the route.
- `MuirEvidence.cpp` records per-frame simulation time, actor ID, feet, body yaw, contact actor, camera, inspection state and left foot motion. The camera and inspection captures are separate from physical input or performance measurements.

## Verification

Use the engine’s bundled Python. The stage script limits the build to two parallel actions. Art owns the isolated Content and Config copy and the only Unreal run.

```powershell
$python = 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/ThirdParty/Python3/3.13/Win64/python.exe'
& $python -B tools/DC025/Movement/build.py
& $python -B tools/DC025/Movement/check_passage.py --stage-only
```

For the finite reopened test Art appends `-MuirPassageTest -unattended -NoAnalytics -nosplash -corelimit=4` and a fresh `-abslog` path to the command above. Check the log for `DC025 output=`, the three F events and `DC025 test=PASS`. Pass the actual fresh folder path to the validator.

```powershell
& $python -B tools/DC025/Movement/check_passage.py 'C:/Hackathon/DC025/Stage/Saved/MuirPassage-<GUID>'
```

The validator checks one actor, bounded movement between frames, floor heights, two crossings, two distinct jamb hits, street and watch lenses, return to the street, foot excursion and ten distinct 1080p PNGs. Both crossings must keep Muir visible and unblocked from Y480 through Y618, including the folded leaves.

`check_camera.py` measures each recorded pivot-to-eye segment against the two jambs, fanlight and both folded leaves in the private `Evidence/Map.json`. It subtracts the 13 cm camera probe radius from the closest point distance. Consecutive eye positions also get a straight-line interpolation diagnostic. Fixed inspection and matched street shots are excluded from boom checks. Measurements cover the sampled views and collision proxies. Other yaw and pitch combinations, per-pixel occlusion, physical input focus, boot contact, garment fit and performance need separate verification.

## Run and camera test

The Shift correction uses the same isolated project and map. Append `-MuirRunTest -RenderOffscreen -unattended -NoAnalytics -nosplash -corelimit=4` and a unique `-abslog` path to the Desktop command for the finite test. This includes the passage test and continues from its street return. Read the log for `DC025 output=` and `DC025 test=PASS`.

`MuirRunChecks.cpp` exercises both Shifts through the player controller. It keeps W held during each Shift release and through the final mouse reversal. It checks observed key states, travel direction, body yaw, clip, speed and camera recovery. The folder contains `route.csv` for the walk, `run.csv` for the follow-on trials and `Run_01.png` through `Run_04.png` for visible strides. The key mask uses W=1, A=2, S=4, D=8, left Shift=16 and right Shift=32.

`check_run.py` compares the fixed-angle freight approach at step 4, Y45–120, against the preserved C5200 route. It validates camera extension and immediate retraction, measured XY speeds, diagonal components, the reversal and saved hashes. The local backup folders in `Stage/Saved` are `BeforeRun-cf0a40a` and `BeforePivot-05492336`. Each has a copy of the preceding binaries and source and a `hashes.csv` manifest. The first run evidence remains under `MuirPassage-46B565C64BF6D9AA4D9CC3BFA27D2F0C` with `MuirRun-d179b0616ea54500a034fa169edcbd93.log`.

## Original passage result before the Shift correction

The UE 5.9 D3D12 SM6 run in `Stage/Saved/MuirPassage-C5200EF043E8A5762F518BA26E0CC803` passed the controller route and offline checks. The matching log is `Evidence/Test.log`. SHA-256 prefixes are `a91c52a1edab` for the module, `62e48186a970` for the map and `b8ece87d3227` for the route. One actor traversed 34.92 m over 2,068 samples. Distinct jambs stopped the capsule at Y446. F was rejected at 877.38 cm and opened and closed the readable watch view at 149.46 cm. Movement resumed and ended on the street at Y−47.90.

| Y480–618 | Visible, unblocked samples | Capsule margin | Camera probe margin | Yaw / pitch |
|---|---:|---:|---:|---:|
| Inbound | 70 | 40.92 cm | 48.42 cm | +90° / −6° |
| Outbound | 73 | 40.23 cm | 51.30 cm | −90° / −6° |

The 70° oblique entry view was outside at Y341.10. Oblique crossings and pitch extremes remain unverified. In the interior aisle at Y830.22 the boom shortened against the right folded leaf. Recorded samples cleared within CSV precision. Linear interpolation between frames 1081 and 1082 would place the probe 0.52 cm inside that proxy. A camera pop remains possible there. Art reported unfinished materials in the first Street image. Its lens matched, but that image is unsuitable for visual acceptance.
