# Detective Muir · 1890 movement preview

DC-024 Option C uses the adult Detective Muir in a separate playable preview. The 1880 introduction is deferred. Keep the existing asset and script names.

## Desktop launch

Use the isolated project after Art has saved and verified `/Game/MuirWorkshop` with the map override `/Script/MuirPreview.MuirMode`. Retain `-Muir1890` to enable the adult character.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' 'C:/Hackathon/DC024/Stage/MuirPreview.uproject' /Game/MuirWorkshop -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -NoLiveCoding -NoSound -nop4 -Muir1890
```

W and S walk forward and backward. Release to stop. A and D turn. Move the mouse to look around. Tab switches between street and workshop starts. R resets the current area. Within 185 cm of the watch, F toggles inspection. Alt+F4 exits. Add `-MuirWorkshop` to start inside.

## Implementation

- `build.py` stages the descriptor and Source in the prepared DC024 copy. It builds MuirPreviewEditor with the installed Unreal 5.9 tools. No earlier map or project needs a change.
- `MuirMode.cpp` reads the controller and sweeps a 34 cm radius capsule against the level's MuirBlock actors. Street height follows the 4% grade and 1.5% crown. The camera uses a 13 cm obstacle probe and manual exposure bias −10. Tab transfers between two start points.
- `MuirPose.cpp` uses the private corrected `BP_DanielFit` and the installed Epic MetaHuman neutral walk loops. Travel after collision drives animation time. The clothing follows the body. Stopping returns to the corrected idle pose.
- `MuirChecks.cpp` drives the same travel function in both areas. Add `-MuirTest` to the launch arguments only for Art’s auto-exit test. It writes `Saved/MuirTest/route.csv` and requests Street, StreetWalk, StreetStop, StreetTurn, Workshop, RoomWalk, RoomStop and Watch PNGs. The separate test should use a fresh output directory.

## Verification and limits

The editor module compiled on Shadow. Staged sources matched and the private Fit blueprint retained SHA-256 prefix `a5d6c8117e5c`. With the engine's bundled Python, run `python.exe -B tools/DC024/Movement/check_motion.py` after the test. The script checks travel, left foot movement, both stops, a 90° turn and eight 1080p PNG headers. Use `--stage-only` before capture. The route validator rejected synthetic frozen-leg and missing-collision fixtures.

Use the reopened game log and images from Art's verification for observed results. Scripted travel bypasses physical input. Check keyboard focus, movement, garment seams, slipping, camera clearance and clue legibility in game. The turn uses actor yaw. There is no separate pivot animation, per-foot IK or stair traversal. Camera inspection uses a fixed close shot. The earlier fit review covered a single idle pose and left sleeve, collar, rigid shirt and boot contact limitations. No production character or performance acceptance is implied.
