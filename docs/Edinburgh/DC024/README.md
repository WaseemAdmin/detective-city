# DC-024 · Detective Muir in Andrew Sutherland’s workshop

## Start the adult 1890 preview on Shadow

Use the installed editor and the local private project in PowerShell.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' 'C:/Hackathon/DC024/Stage/MuirPreview.uproject' /Game/MuirWorkshop -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -NoLiveCoding -NoSound -nop4 -Muir1890
```

Keep `-Muir1890`. Add `-MuirWorkshop` to begin inside. The test flag `-MuirTest` automatically exits and belongs only to verification.

| Input | Action |
| --- | --- |
| W / S | Walk forward or backward relative to the camera. Release to stop. |
| A / D | Walk left or right. Muir turns toward travel while the camera keeps its heading. |
| Mouse | Look around independently of Muir's facing direction. |
| + / − | Increase or decrease mouse sensitivity during this session. |
| Tab | Switch between the two areas, resetting position. |
| R | Reset the current area. |
| F | Within 185 cm of the watch, toggle the inspection camera. |
| Alt + F4 | Exit. |

From the workshop spawn, face the windows. Aim between the two seats to the right of the front door and approach the green mat. The inspection camera looks directly at the lid and lens. This is a fixed close-up. The lens does not follow the cursor. A rear opening leads into a short service passage with steps beyond the traversal boundary.

## Scope and provenance

The owner selected Option C. The adult preview is separate from the 1880 memory. Scene 1 in the [Arabic script](../Detective-City-The-Last-Bell-Expanded-AR.html) at origin/main `91b223e` and the local copy match blob `54f2405b17b1c4c1e5e789e2781a2e0f2fe09ba5`. The workspace began at `32d2675` and advanced to the owner's Option C direction at `7e1c4fc` during integration. No 1880 intro production, dialogue, fire, child portrayal or badge UI was added. The full name remains Daniel Muir and the saved Daniel asset names are unchanged.

DC-023 #54 passed the targeted idle correction. Sleeve gap, rigid shirt, rear collar edge and up to 1.01 cm of uphill boot penetration remained. That approval excluded movement, performance and final character quality.

The [source register](../../../tools/DC024/Scans/coverage.json) covers 17 categories across five sources. It records individual misses and access limits. The private Blender work uses CC0 [pocket watch](https://polyhaven.com/a/pocket_watch) by PierreB3D, [magnifying glass](https://polyhaven.com/a/magnifying_glass_01) by Nazar Borodavka at 40% scale, [stool](https://polyhaven.com/a/wooden_stool_01) by Kuutti Siitonen and [mantel clock](https://polyhaven.com/a/mantel_clock_01) by Rico Cilliers and Yann Kervran. The new pane uses the linear displacement map from [ambientCG Leaking018A](https://ambientcg.com/view?id=Leaking018A) as a static streak mask. Its roughness and normal files are unused. The outside Niagara actor uses the saved DC-022 system. The fit, animations, historical materials and maps remain on the workstation.

## Implementation

- [isolate.py](../../../tools/DC024/Art/isolate.py) creates and verifies a private content copy. Gameplay owns the [movement module](../../../tools/DC024/Movement/README.md), build and input routines.
- [model.py](../../../tools/DC024/Art/model.py) exports seven assemblies. [craft.py](../../../tools/DC024/Art/craft.py), [shop.py](../../../tools/DC024/Art/shop.py) and [workbench.py](../../../tools/DC024/Art/workbench.py) build original fitted geometry including clocks, front key, timber drawers, lamps, tools, lid lettering and paired marks. The workshop measures 8 × 10 m with separate exterior scenery.
- [integrate.py](../../../tools/DC024/Art/integrate.py) replaces the static actor and camera on a new copy of DanielStreetFit. [layout.py](../../../tools/DC024/Art/layout.py) places lights, exterior rain and 26 invisible swept-collision solids. [surfaces.py](../../../tools/DC024/Art/surfaces.py) assigns the existing court finishes and creates the window mask, enamel, baize and window glow. Lamp glow and pane streaks are authored approximations.
- [run.py](../../../tools/DC024/Art/run.py) stages once, then reopens via a bounded game test and checks protected hashes. Never rerun it over existing evidence.

## Corrected 1890 test

The single camera and input rebuild passed the auto-exit test using the saved map and UE 5.9 DX12 SM6. Desktop owns physical controls and live launch. No map changes were made for this retest.

| Check | Reopened result |
| --- | --- |
| Street | Walked 631.00 cm, stopped at X 466.00 against the preview boundary, then turned 90°. Left foot excursion was 71.82 cm. |
| Workshop | Travel along Y was 449.67 cm. The collision stop was Y 2570.33 near the regulator. Left foot excursion was 71.56 cm. |
| Stop | Both test axes had 0.00 cm final drift at recorded precision. |
| Camera at workshop spawn | Pitch +43° gave eye height 44 cm. Pitch −64° gave 214 cm. Both cleared the floor and lintel. |
| Inspection | Simulated controller F was rejected at 477.31 cm. At 159.65 cm it opened the close-up and closed it again. Simulated S moved the player back 55 cm. |

Under `C:/Hackathon/DC024`, see `Evidence/Corrected/Test.log` lines 1999–2012 and `Stage/Saved/MuirTest/route.csv`. The latter folder holds eight 1920 × 1080 frames. StreetWalk and RoomWalk show the walking pose. RoomStop shows the workbench, drawers and lamps. Watch shows MUIR and both adjacent rim marks. The DLL hash begins `85a02d4ce049` and `Evidence/Corrected/Proof.json` begins `79967855676a`. All 1,520 original and copy entries and 89 pre-correction entries matched. The test logged zero errors or material compilation failures. The graphics driver disabled async batching and 16-bit TSR arithmetic. A non-Nanite virtual shadow map queue overflow was logged at line 1832.

## Evidence and limits

The private level is `C:/Hackathon/DC024/Stage/Content/MuirWorkshop.umap`, SHA-256 `a568e9b764b3fbb5d869d9ebd7bc66f9f26b120399f2cdb8ca70ccc0aaa464e7`. The current game camera uses manual exposure bias −10. The street comparison uses (−465, 85, 113) cm at pitch −1.5°, yaw 0° and horizontal FOV 84.342°. Inspection uses (185, 2600, 121) cm at pitch −53°, yaw −90° and horizontal FOV 28°.

The first auto-exit test recorded a 90° turn, street travel 631.00 cm, workshop travel 449.69 cm and 0.00 cm final drift along the test axes. Its original eight screenshots, route, logs and build identity are preserved in `C:/Hackathon/DC024/Evidence/First`. That run forced the inspection state and did not verify camera clearance at the pitch limits. Treat it as historical evidence.

In the first native shots, Workshop and RoomWalk show two stools, front regulators and mantel clocks. Watch shows the MUIR cover, two small rim marks, the lens frame and a gear. StreetWalk and RoomWalk show a lifted foot and arm swing, along with a dark boot breakthrough at the trouser cuff and coat deformation. There are repeated shelf props and limited contact shadows. The windows are brighter and less weathered than [the target](../C.png). The runoff mask and exterior rain system are bound. The strength of rain on the glazing, the far clocks and the rear access route have no dedicated visual verification. The preview does not meet the final photorealism target.

Both areas use approximate collision boxes and a height function. The front door is closed. Switching areas uses Tab, and the rear stairs are scenery. The route covers two obstacle hits, not all obstacles. No physical keyboard test, packaged build, frame-time benchmark or production animation approval is claimed. A different-model review is pending Desktop. Stop at DC-024.
