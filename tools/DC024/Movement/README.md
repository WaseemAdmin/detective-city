# Detective Muir · 1890 movement preview

DC-024 Option C uses the adult Detective Muir in a separate playable preview. The 1880 introduction is deferred. Keep the existing asset and script names.

## Desktop launch

Use the isolated project after Art has saved and verified `/Game/MuirWorkshop` with the map override `/Script/MuirPreview.MuirMode`. Retain `-Muir1890` to enable the adult character.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' 'C:/Hackathon/DC024/Stage/MuirPreview.uproject' /Game/MuirWorkshop -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -NoLiveCoding -NoSound -nop4 -Muir1890
```

W and S walk forward and backward relative to the camera. A and D move left and right, turning Detective Muir into his path while the camera keeps its heading. Only the mouse controls the view during movement. Diagonals keep the same speed as straight travel. Opposing keys cancel on their axis. Release to brake. Tab switches between street and workshop starts. R resets the current area. Within 185 cm of the watch, F toggles inspection. Alt+F4 exits. Add `-MuirWorkshop` to start inside.

Press `=` or numpad `+` to raise sensitivity and `-` or numpad `-` to lower it. The on-screen percentage starts at 100% (0.10 degrees per raw count). Each press adjusts it by 20 percentage points within 40–240%. Changes last for the session, including resets and area switches.

## Implementation

- `build.py` stages the descriptor and Source in the prepared DC024 copy. It builds MuirPreviewEditor with the installed Unreal 5.9 tools. No earlier map or project needs a change.
- `MuirMode.cpp` reads the controller and sweeps a 34 cm radius capsule against the level's MuirBlock actors. Street height follows the 4% grade and 1.5% crown. The camera uses a 13 cm obstacle probe and manual exposure bias −10. Tab transfers between two start points.
- `MuirMode.cpp` reads raw Unreal mouse counts before the configured axis scaling. `Look` accumulates angular displacement and applies an exponential filter with a 12 ms time constant. Only the filter depends on frame time. `Travel` turns the body toward actual motion after collision, with a 640°/s limit and eased settling. Backward movement keeps the body facing opposite its path. Above 100° of facing error, the actor brakes on its old path and pivots. New travel starts after stopping and turning to within 70° of the target. R and Tab end input processing on the reset frame.
- `MuirPose.cpp` uses the private corrected `BP_DanielFit` and installed Epic MetaHuman forward loop for A, D and forward movement. S and its diagonals keep the reverse loop. Distance after collision drives animation time. Clothing follows the body. `MuirGait.cpp` blends the three full-body poses with a 45 ms time constant. Each pose keeps its own playback time while weighted, so a brief interruption resumes the outgoing stride. Area resets go directly to the corrected idle pose.
- `MuirChecks.cpp` drives the collision route, checks camera clearance and sends F and S through the player controller. The original `-MuirTest` uses the fixed `Saved/MuirTest` folder. Preserve that evidence.
- `MuirControls.cpp` adds controller input trials after the route. For isolated verification append `-MuirControlsTest -RenderOffscreen -unattended -NoAnalytics -nosplash` to the Desktop command with a unique `-abslog` path. The game exits automatically. Read the log for `DC024 output=`, each `DC024 input=` result and `DC024 test=PASS`. Each run writes a fresh `Saved/MuirControls-<GUID>` folder. `MuirEvidence.cpp` records raw and scaled mouse values, camera angles, actor position, body yaw and eight component-space joints in `inputs.csv`. Six frames per direction at roughly 0.2 s intervals accompany the eight route images and `route.csv`.

- `MuirReversals.cpp` switches A directly to D and W to S to W through the player controller. It also presses R and Tab with W held and a simultaneous mouse impulse. The CSV labels are `PivotAD`, `WalkWSW`, `ResetHeld` and `TabHeld`.

## Verification and limits

The editor module compiled on Shadow. Staged sources matched and the private Fit blueprint retained SHA-256 prefix `a5d6c8117e5c`. With the engine's bundled Python, run `python.exe -B tools/DC024/Movement/check_motion.py` after the test. The script checks travel, left foot movement, both stops, a 90° turn and eight 1080p PNG headers. Use `--stage-only` before capture. The route validator rejected synthetic frozen-leg and missing-collision fixtures.

On base `34270d4`, the isolated UE 5.9 D3D12 SM6 run passed all 18 controller trials and the route. DLL SHA-256 prefix `611c8068fea1`. The log is `Stage/Saved/MuirInput-7b5a35a4d83848efab967e9272c7f6af.log`. Recheck this run with the bundled Python.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/ThirdParty/Python3/3.13/Win64/python.exe' -B tools/DC024/Movement/check_motion.py --controls C:/Hackathon/DC024/Stage/Saved/MuirControls-06D71C3946A741789E2A8F8441E9FCAF
```

The 600 × 240 count impulse produced scaled Unreal values 39.356 × 15.742. Default yaw and pitch changed by 60° and 24°, versus 6.297° and 2.519° in the previous run. The first 18.76 ms simulation step with input applied 47.43° yaw. The sampled response reached 90% by 32.9 ms of simulation. One sensitivity increase gave 72° and 28.8°. The decrease restored 100%. These measurements cover controller injection and camera transforms. Physical capture, device latency and keyboard focus need a Desktop check.

| Key | Actor displacement Y | Final body yaw | Camera yaw | Pelvis | Upper spine | Shoulders L/R | Hands L/R | Feet L/R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | −168.21 cm | −90° | 0° | 10.14 | 9.72 | 11.05 / 11.43 | 49.04 / 25.23 | 102.41 / 103.70 |
| D | +169.49 cm | +90° | 0° | 10.16 | 9.70 | 11.04 / 11.42 | 49.09 / 25.30 | 102.26 / 103.89 |

Joint values are maximum point separations in cm after 0.25 s, measured in mesh space to exclude actor travel and turning. Shoulder measurements use the upper-arm origins. A and D reached about 85° of body turn by the first captures and 89.9° by the second. W followed the 60° mouse heading. Diagonals, cancellation, backward walking, both collision stops, camera clearance, Tab, R and F rejection, inspection and return passed.

The direct A to D reversal held position for five samples. The first rightward step had body yaw +31.32° and camera yaw 0°. After one frame of S, W resumed from 0.46614 to 0.48251 s. Largest consecutive left and right foot changes across this switch were 2.85 and 3.94 cm. R and Tab restored exact start positions and angles despite W and simultaneous 120 × 80 mouse counts. Prior evidence and map hashes matched across 72 files.

The turn uses actor yaw. There is no separate pivot animation, per-foot IK or stair traversal. Camera inspection uses a fixed close shot. Boot sliding and the earlier sleeve, collar and shirt limitations remain possible. No production character or performance acceptance is implied.
