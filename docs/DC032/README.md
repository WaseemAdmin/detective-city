# DC032 | Andrew Sutherland's workshop

[Reference C](../Edinburgh/C.png) · [Workshop references and licenses](References.md) · [Implementation](../../tools/DC032/Art/README.md) · [Final integration backlog](IntegrationBacklog.md)

The director asked for a more convincing 1890 watchmaker's room in the retained DC031 street. The corrected Unreal map is `/Game/WorkshopFinishSutherlandPassage` in `C:/Hackathon/DC032/Stage/MuirPreview.uproject`. The map file is `Content/WorkshopFinishSutherlandPassage.umap` in that project.

## Gameplay evidence

![Third-person workshop comparison from the same Unreal gameplay camera. DC031 is on the left and DC032 is on the right.](WorkshopPair.png)

| View | Evidence |
| --- | --- |
| Entrance and threshold | [Matched approach and doorway](ThresholdPair.png) |
| Workbench and materials | [Matched oblique views of the worktop, tools, floor and wall](WorkbenchPair.png) |
| Cabinets and clocks | [Matched cabinet and shelves](CabinetPair.png) · [Player approach with wall clock and cased shelf clock](BenchPair.png) |
| Inspect the watch | [Matched F interaction showing the MUIR engraving and rim marks](WatchPair.png) |
| Entry, inspection and street return | [Continuous gameplay recording](Gameplay.mp4?raw=1) |

The route views use the original third-person camera and its actual F inspection. The workbench and cabinet details use fixed cameras in the same running Unreal level. All six 1920 × 1080 pairs place DC031 on the left and the corrected DC032 on the right, with the original pixels preserved.

A fixed-step input test completed the same 1,128 samples in each build. It stopped against both jambs, crossed the entrance twice, opened and closed inspection near the bench, and returned to the street. The minimum capsule margin through the tested opening was 39 cm in both directions. The sequence uses real movement, mouse input and F through the normal controller.

The 36.93-second recording shows one continuous run of that controller in the selected map. It uses 1080p Unreal viewport frames sampled every other update and encoded at 15 fps. Four screenshot conflicts hold the preceding frame for one video tick each. The clip has no audio track. Earlier live capture attempts produced renderer startup crashes or held pictures. The playable rain actor and its original audio remain available in the reopened game.

## Workshop changes

The floor uses 196 staggered boards with narrow joints, paired nail heads and scan detail along the board grain. A limewashed finish introduces a plaster surface over parts of the original masonry. Selected ceiling members have a rougher timber finish. The preserved doorway, glazing, structural joinery and furniture fit the original room proportions.

The bench keeps the work lamp, inspection pad, watch and lens. A small watchmaker's turn, gravers and a parts tray occupy the working end away from the inspection view. Cased clocks and varied, unmarked stock replace rows of identical tins. The new props are fixed and decorative. The new finish graphs use licensed color, normal and roughness textures with authored local wear. The street and room keep their existing light actors and software Lumen and Virtual Shadow Map settings.

The selected DC031 map and protected packages were checked against Stage before and after the edit. The copy initially lost the horse's level-specific animation binding. The repaired map uses two local sequences that bind to the copied components with the inherited clips, timing and player settings. The original sequences, calibrated Daniel controller, spatial rain and 31 dedicated blockers were preserved. The first map copy and its diagnostics remain on Shadow.

The first native workshop run exposed a dark floor, recurring black patches in the plaster and a smooth worktop that lost its grain. A separate [material correction](../../tools/DC032/Art/Correction/README.md) restored the inherited bench oak and revised the board and plaster shaders. The saved map audit checked 1,578 actors and 80 lighting, atmosphere and camera records. The watch, lens and new geometry use the same placement and collision state.

Story checked scenes 14–19 and the earlier case record before the final integration. The open door is the art-test entrance. In the case, the front bolt is engaged and initial access is through the shared rear passage. The preserved MUIR watch is Daniel's watch in the inspection study. The missing watch in the case belongs to Mrs Bell. The new stock introduces no numbered tickets, distinctive markings or other evidence.

## Independent review and performance

Design rated the corrected workshop **6.8/10**. Band QA and the separate visual reviewer rated it **6.6/10** against the **7/10** target. They saw clearer floor joints and grain, quieter walls and restored bench detail. Repeated pale floor scuffs, even plaster, an abrupt masonry boundary at the right wall, sparse shelving, simplified props and clipped lamp cores still reduce realism. Daniel's follow-camera silhouette also hides part of the worktop. Band QA verified that the two 1,128-sample traces match in movement, camera, blockers and inspection. The MUIR engraving and both rim marks remain readable. QA also verified 1,416 inherited files and both DC032 manifests.

| Shadow PC, 1920 × 1080, DX12 SM6 | Measured result |
| --- | ---: |
| Real-time sample | 900 frames, 515 at texture-streaming target |
| Mean rate | 43.11 fps |
| Frame time median / p95 | 20.23 / 26.82 ms |
| GPU time median / p95 | 13.83 / 15.61 ms |
| Local graphics memory median | 4,179 MB |
| Frames above 33.33 ms | 12 |

The RTX A4500 run included streaming, automated screenshots and a separate background Windows cook. Peak frame time was 445.87 ms and one Virtual Shadow Map marking overflow was logged. These results describe the sampled route with the installed configuration. A controlled DC031 performance comparison and sustained pacing in extended manual play remain open. The workstation reported Windows 11, 28 GB of RAM and Unreal Engine 5.9.0. The allocator exposed four CPU cores and eight threads on its AMD EPYC 7543P host.

## Windows Development packaging

The DC031 pilot built an SM5 archive and exited before loading the map when it was launched with SM6. The [DC032 packaging recipe](../../tools/DC032/Packaging/) sets DX12 as the default Windows RHI, targets `PCD3D_SM6` and cooks the approved workshop map. The map and boot calibration in the private packaging clone match the reviewed files by SHA-256. [Unreal Engine 5.9 Windows RHI settings](https://dev.epicgames.com/documentation/en-us/unreal-engine/windows-settings-in-the-unreal-engine-project-settings)

The Win64 Development cook processed 1,447 packages and wrote SM6 global and game shader libraries. Staging and archiving completed in a total build time of about 11 minutes 24 seconds. The package includes Daniel's dynamically loaded blueprint and locomotion clips. Its startup config selects calibrated Daniel and reads the staged calibration from the package content directory. [Unreal Engine 5.9 packaging documentation](https://dev.epicgames.com/documentation/unreal-engine/packaging-your-project?application_version=5.9)

The archived executable selected D3D12 SM6 and loaded `WorkshopFinishSutherlandPassage` with its default map, renderer and calibration settings. Zero Unreal Editor processes were running. The packaged route passed all 1,128 samples, verified both jamb stops and 31 blockers, opened F inspection at 152.14 cm, closed it and returned to the street. Both watch rim marks and the MUIR engraving are visible in the packaged screenshot.

The cooked asset registry contains `BellRainField` and the packaged audio mixer initialized. The offscreen process-loopback sample peaked at 1 on a 16-bit scale, so audible rain remains a manual check. One VSM queue overflow appeared in the route. The cook reported one inherited clothing Blueprint deprecation warning. The archive is private on Shadow. Clean-machine startup remains a release check.

## Play on Shadow

```powershell
& 'C:/Hackathon/DC032Standalone/Archive/Windows/MuirPreview.exe'
```

WASD moves, the mouse looks, Shift runs forward, and R resets the view. Walk uphill and turn right into the open workshop before the horse. Press F near the watch to open the inspection, then press F again to resume movement. Desktop verified the packaged launcher opened the selected level in a responsive Shadow window.

[Measured results](Results.json) · [Media checksums](SHA256.txt)
