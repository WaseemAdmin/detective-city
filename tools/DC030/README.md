# DC030 | Character test implementation

[Advisor review](../../docs/DC030/README.md) · [Wardrobe and neutral studio](Art/README.md) · [Sourcing register](Scans/coverage.json)

Desktop coordinated the existing specialists after the Band Coordinator could not resume its conversation. Technical Art authored the fitted clothing and was the sole editor writer. Design maintained the shared five-catalog source register. Gameplay prepared the optional character, gait and camera changes. Desktop owns the staged build, evidence and publication. QA assesses the results against the director’s criteria.

## Play on Shadow

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' 'C:/Hackathon/DC030/Stage/MuirPreview.uproject' /Game/LightingFinalSutherlandPassage -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -Muir1890 -Muir030 -MuirSoles=C:/Hackathon/DC030/Stage/Saved/Motion/SolesB.json -NoLiveCoding -NoSound -nop4
```

WASD moves, Shift runs forward, the mouse looks, F inspects the watch within range and R resets the view. The separately editable studio sits at `Content/DC030/DanielNeutral.umap`. These paths depend on the private workstation project.

## Private evidence sequence

1. `isolate.py` validates the DC029 manifests and copies its selected project into DC030 Stage. It checks every copy against the original and records the original file hashes for later preservation checks. Before the Art pass, its verification also confirmed that inherited Stage inputs still matched.
2. The [editor integration](Art/README.md) saves the character and the neutral comparison level under `/Game/DC030`. The stage's original street remains `/Game/LightingFinalSutherlandPassage`. The first import saved empty material slots. The recovery loaded each authored material, repaired the new skeletal mesh and checked all thirteen slots on the reopened actor.
3. `Motion/calibrate.py` measures material-tagged boot tread vertices inside each private FBX. It checks the reference bone bases and writes per-wardrobe calibration with heel and forefoot samples.
4. `build_motion.py` checks the expected Stage source before copying the reviewed C++ overlay and building the Unreal editor target. `-Muir030` selects Daniel’s candidate blueprint and movement presentation. Pass `-MuirSoles` with the matching private profile to enable calibrated sole contact. The default still loads the inherited blueprint.
5. `studio_capture.py` and `capture.py` reopen the game for neutral, dusk and ordinary third-person images. The dusk view uses only the opening portion of the passage test to hold Daniel at a reproducible pose. The neutral rear angle fell behind the backdrop and is omitted. Use the matched dusk rear view. `motion_evidence.py` runs the full passage and movement checks separately and records calibrated telemetry for both variants. `record.py` records only the game window at normal simulation speed.
6. `pair.py` verifies that the left and right halves match the decoded game PNGs. `performance.py` reports frame and GPU timings, memory, and residency without treating cold streaming and settled runs as equivalent.
