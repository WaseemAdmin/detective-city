# DC031 | Living street implementation

[Advisor review](../../docs/DC031/README.md) · [Activity sequence contract](Activity/README.md) · [Source and license register](Scans/coverage.json)

Desktop coordinated the existing specialists after the Band Coordinator could not resume its conversation. Design produced the shared asset shortlist. Art was the sole Unreal map and content writer. Gameplay supplied the editor-side activity binding. Desktop handled isolation, evidence and publication. Independent QA assessed the reopened street.

## Workstation sequence

1. `isolate.py` verifies the DC030 manifests, then copies 1,355 files including Daniel’s selected blueprint and boot calibration. The original controller DLL, config and playable map stay available in the private project.
2. The Art scripts split the parked freight team and residents from the inherited market geometry. The rig and export code keep stationary points fixed and bake the limited idle motions. The editor saves the new map and packages under `/Game/DC031`. `Activity/activity.py` checks the clip and character skeleton, checks the fixed bones and loop seam, and creates the autoplaying Level Sequences.
3. `ambience.py` reuses the already credited CC0 rain loop as a localized actor in the saved street. `capture.py` captures the same three camera views for both levels. It uses the opening hold from the passage test and ends before traversal begins.
4. `record.py` records a single representative visible run. The controller’s test walks through the workshop, reads the watch and returns, then exercises the street at its running speed. The recording also profiles 900 frames during the traversal. `record_mix.cpp` uses installed Windows Core Audio process loopback to capture the Unreal process and its children. The microphone and other applications are outside the capture. The WAV and uncombined picture stay private. [Microsoft application loopback reference](https://learn.microsoft.com/en-us/samples/microsoft/windows-classic-samples/applicationloopbackaudio-sample/)
5. `publish_evidence.py` checks the decoded pixels of three lossless comparison layouts, verifies the video, and publishes one profile summary. The full logs, source packages, private measurements, intermediate images and backups stay on Shadow.

## Play on Shadow

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' 'C:/Hackathon/DC031/Stage/MuirPreview.uproject' /Game/LivingSutherlandPassage -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -Muir1890 -Muir030 -MuirSoles=C:/Hackathon/DC031/Stage/Saved/Motion/SolesB.json -NoLiveCoding -nop4
```

WASD moves, the mouse looks, Shift runs forward, F inspects the watch within range, and R resets the view. Public scripts document the private project workflow.
