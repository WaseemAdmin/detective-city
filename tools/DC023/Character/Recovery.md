# Daniel recovery • UE 5.9

**Desktop released the closed project for local work.** Use only the approved `/Game/Characters/Daniel` in `C:/Hackathon/DC023/Stage/DanielStage.uproject`. The released input is 156,203,821 bytes with SHA-256 `7a95c2a0b3151dd810429a54490638a1078c18ecf1fef65dce669189e30f3f1e`. Desktop retained a private backup outside Stage. The first interrupted login is historical. Never repeat Full Rig to check status.

## Saved assembly

**Do not rerun assembly or export.** The recovery already saved the UE Optimized High assembly. The editor reopened `/Game/MetaHumans/Daniel/BP_Daniel` and produced the private handoff. The current [verification record](../../../docs/Edinburgh/DC023/README.md#local-assembly-and-reopened-body) lists the output hashes, diagnostics and remaining checks.

- `local_input.py` checks the released package and prior records. Its recovery path expects the original unsaved build log and snapshot. The existing recovery marker and outputs prevent replay.
- `assemble_local.py` checks rig and texture prerequisites. It handles the observed Control Board and ARKit diagnostics separately and checks for generated output. Those exceptions do not establish facial animation quality.
- `export_rest.py` spawns the saved class, records bindings and compares skeletal landmarks before writing the private FBX.
- `measure_rest.py` checks skin weights and scale. `sections.py` calculates lengths and cross-section girths. Neither script verifies garment fit.

## Handoff responsibilities

| Owner | Action | Evidence required to proceed |
| --- | --- | --- |
| Desktop | Verified **Joints and Blend Shapes**, completed both texture downloads, saved and released DanielStage. | Coordinator confirmed the released package size and hash, project descriptor, first log and marker. |
| Art | Preserve the saved input privately and reopen locally on `/Engine/Maps/Entry` with `-dx12 -sm6`. Verify **Joints and Blend Shapes**, high-resolution texture sources, the approved face and groom, and local build readiness. | Stop on a missing prerequisite, changed identity or service prompt. Report the local finding without sending a request. |
| Art | Inspect existing output first. Verify any existing assembly before deciding whether a build is needed. Use the approved UE Optimized High path locally with the Full Rig intact. | Reopened blueprint, body, skeleton, face, groom and correct bindings. No overwrite of an unknown result. |
| Art → wardrobe | Export the actual rest body and [ten measurements](../../../docs/Edinburgh/DC023/README.md#private-fitting-handoff) to the private Stage/Handoff folder. | Verify scale, axes, rest pose, landmarks and the exact assembly revision. Start fitting only from that export. |
| Wardrobe → Art | Check seams, layers, weights and deformation on the real body. Return the fitted garments privately for local integration. | Reopen and verify the character, neutral portrait, full body and matched street view. Preserve CityStudy and Rain Court. |

Only Art may write to the isolated project. No agent network action, sign-in, service retry, download or upload. Do not execute `stage.py` or `daniel.py`. Do not replace Daniel with a preset or a reduced rig. Retain the first log and markers. Keep logs, account information, character data and exports private.

## Offline check

The following diagnostic compares the original interrupted session with its pre-rig snapshot. It cannot verify the later rig or authorize a launch.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/ThirdParty/Python3/3.13/Win64/python.exe' -B tools/DC023/Character/reconcile.py
```

`inspect()` verifies the original project descriptor, Daniel package, invocation marker and private log. `markers()` reports only fixed event labels and line numbers. Exit 0 confirms only the original snapshot. Exit 2 means the snapshot changed or is incomplete. A legitimate save after receiving DNA can cause this result. Never roll back Daniel, clear a marker or trigger a service to make the check pass.

The original log records save at 2881, rig invocation at 2932, device continuation at 2975 and six pending messages ending at 3063. It contains no successful rig save. `AutoRig.started` records client intent. No texture marker or optimized blueprint was present.

In the installed MetaHumanSDK cloud source, `MetaHumanARServiceRequest.cpp` lines 209–219 and 230–239 distinguish cache reuse from a POST carrying the payload. `MetaHumanServiceRequest.cpp` lines 356–360 dispatch the request. Lines 391–417 separate completion, acceptance for processing and denial. Lines 425–440 initiate authentication after denial and can automatically resend after sign-in. A login prompt alone proves neither remote acceptance nor the absence of an earlier transmission.

The [visible Entry command and memory check](../../../docs/Edinburgh/DC023/README.md#visible-editor-and-memory-check) document Desktop’s staging setup. On interruption preserve the latest saved data and inspect its state before any further action. A missing dialog or progress bar cannot establish completion.
