# Detective Muir · 1890 movement preview

DC-024 Option C uses the adult Detective Muir in a separate playable preview. The 1880 introduction is deferred. Keep the existing asset and script names.

## Desktop launch

Use the isolated project after Art has saved and verified `/Game/MuirWorkshop` with the map override `/Script/MuirPreview.MuirMode`. Retain `-Muir1890` to enable the adult character.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' 'C:/Hackathon/DC024/Stage/MuirPreview.uproject' /Game/MuirWorkshop -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -NoLiveCoding -NoSound -nop4 -Muir1890
```

W and S walk forward and backward relative to the camera. A and D strafe left and right without turning. Only the mouse changes yaw and pitch during movement. Diagonals keep the same speed as straight travel. Opposing keys cancel on their axis. Release to brake. Tab switches between street and workshop starts. R resets the current area. Within 185 cm of the watch, F toggles inspection. Alt+F4 exits. Add `-MuirWorkshop` to start inside.

## Implementation

- `build.py` stages the descriptor and Source in the prepared DC024 copy. It builds MuirPreviewEditor with the installed Unreal 5.9 tools. No earlier map or project needs a change.
- `MuirMode.cpp` reads the controller and sweeps a 34 cm radius capsule against the level's MuirBlock actors. Street height follows the 4% grade and 1.5% crown. The camera uses a 13 cm obstacle probe and manual exposure bias −10. Tab transfers between two start points.
- `MuirPose.cpp` uses the private corrected `BP_DanielFit` and the installed Epic MetaHuman neutral walk loops. Pure strafes select lateral loops. Diagonals use the forward or backward loop. Travel after collision drives animation time. The clothing follows the body. Stopping returns to the corrected idle pose.
- `MuirChecks.cpp` drives the collision route, checks camera clearance and sends F and S through the player controller. The original `-MuirTest` uses the fixed `Saved/MuirTest` folder. Preserve that evidence.
- `MuirControls.cpp` adds controller input trials after the route. For isolated verification append `-MuirControlsTest -RenderOffscreen -unattended -NoAnalytics -nosplash` to the Desktop command with a unique `-abslog` path. The game exits automatically. Read the log for `DC024 output=`, each `DC024 input=` result and `DC024 test=PASS`. Each run writes a fresh `Saved/MuirControls-<GUID>` folder with `route.csv`, `inputs.csv`, eight route images and two strafe images.

## Verification and limits

The editor module compiled on Shadow. Staged sources matched and the private Fit blueprint retained SHA-256 prefix `a5d6c8117e5c`. With the engine's bundled Python, run `python.exe -B tools/DC024/Movement/check_motion.py` after the test. The script checks travel, left foot movement, both stops, a 90° turn and eight 1080p PNG headers. Use `--stage-only` before capture. The route validator rejected synthetic frozen-leg and missing-collision fixtures.

The controls correction on base `2468b75` passed 15 controller trials in UE 5.9 D3D12 SM6. The private Stage run `Saved/MuirControls-55F7A48C484AEDD84ADEEABF87569224` used DLL SHA-256 prefix `0c9ba0a7be0e`. A and D measured zero yaw. Forward and backward diagonals peaked at 142 and 93 cm/s respectively. WS and AD measured zero travel. Mouse input changed yaw to 6.297° and pitch to −3.481°. W then moved 77.84 cm along the new heading. R, Tab, workshop strafe, both collision stops, pitch clearance and F range, open, close and resume passed. The controller trials inject Unreal input events. Desktop still needs to check physical mouse capture and keyboard focus.

The turn uses actor yaw. There is no separate pivot animation, per-foot IK or stair traversal. Camera inspection uses a fixed close shot. Boot sliding and the earlier sleeve, collar and shirt limitations remain possible. No production character or performance acceptance is implied.
