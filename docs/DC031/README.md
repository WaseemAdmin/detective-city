# DC031 | Life on Clockmaker Street

[Reference C](../Edinburgh/C.png) · [DC030 Daniel](../DC030/README.md) · [Implementation](../../tools/DC031/) · [Asset and license register](../../tools/DC031/Scans/coverage.json)

The director approved a living-world study in the existing 1890 street. It uses DC030 Daniel and the DC029 software-rendered environment. The isolated Unreal map is `/Game/LivingSutherlandPassage` within `C:/Hackathon/DC031/Stage/MuirPreview.uproject`.

**Playable study. Final artistic acceptance remains open.** The freight team has a clearer tied rein and more controlled surface response. The horse and residents have small independent motions. The size of that change at normal player distance remains modest.

![Matched street view, DC030 left and DC031 right](StreetPair.png)

[Horse and parked carriage](HorsePair.png) · [Residents near the bridge](ResidentsPair.png) · [60-second gameplay recording with game audio](https://raw.githubusercontent.com/WaseemAdmin/detective-city/main/docs/DC031/Gameplay.mp4)

The three pairs use matched 1920 × 1080 camera positions in the native game. Their halves match the decoded originals. The recording uses the live player camera and retains the engine warning and startup frames. The 2400 × 1350 capture surface was encoded at 30 fps. A process-only Windows capture supplied the game mix. FFmpeg repeated frames to maintain the output cadence.

## Asset decisions

The single shared search covered 45 catalog checks. The group found no verified professional draught-horse idle, period coachman or compatible seated take. Mint’s CC0 Clydesdale supplies the inherited draught anatomy. Grab3D’s CC0 Arabian has a weighted rig and an idle take, but its riding-horse proportions do not fit the parked freight team. The local ACCAD clips are human walks and runs under CC BY 3.0. They supply no horse performance.

The eligible rain source is _lynks’ CC0 [Soft Rain Loop](https://freesound.org/people/_lynks/sounds/595717/), already edited to a smooth mono loop in the project. Its history and the separate hoof recordings are documented in the [earlier audio register](../Edinburgh/Audio010.md).

The [Daily Life Mocap free sample](https://www.fab.com/listings/10fb2624-2007-479c-9dc2-a84e99202651) is a lead for standing or seated human rest. If your Epic account already holds the Fab entitlement, open the listing, download the UE package or 60 fps FBX and give Art the private file and license receipt. Clip, skeleton and reins fit remain unverified. The candidate runs using existing assets.

## What changed in the street

The parked cart and harness retain the position of the validated freight team. The project split the horse and resident meshes away from the cart, preserved the original wheel placement and added a rail and cleats at the reins’ existing ends. It refined short coat, mane, timber, canvas and tack response using copies of their materials. The foreground horse retains its draught silhouette.

The Clydesdale has a short ear reaction loop. Two workers turn their heads in separate beats while holding a document. The window reader shifts his attention between clocks. The stationary geometry and measured contact points stay fixed. Blender measured maximum local motion of 3.84 cm on the horse and 3.04 cm on the residents. These source measurements do not measure screen legibility or planted contact in Unreal.

The sequences contain no player tracks. Daniel keeps the DC030 blueprint, sole calibration and controller. The ambient SoundWave plays from an exterior source. A seated driver, a walking pedestrian, new faces and clothing, full horse breathing and weight shifts, and synchronized hoof impacts remain open. The limited set gives the existing tableaux some independent activity.

The reopened map resolved both skeletal tracks to their intended component and inherited actor parent. The ear and head rotations reached 16.1° and 9.1° respectively in the clip audit. The original controller uses the same 31 dedicated blockers. The five new rail fittings now persist as NoCollision after reload. The pre-correction map remains backed up on Shadow.

The first native render exposed a specific material failure. Cart import enabled Nanite with materials that lacked the required usage. Duplicating base materials also discarded texture and color overrides on the original instances. The repaired map disables Nanite on the imported cart and preserves all eleven source material parameter sets on the new instances. Matched game captures confirm color and texture returned. The old map, render settings and protected assets matched the recorded hashes.

## Gameplay and performance

The representative recording loaded calibrated DC030 Daniel, crossed both jambs on the original route, opened and closed the watch at 148.51 cm and returned to the street. The native run passed 35 control checks. The watch remains readable in the actual footage.

| 1080p gameplay on RTX A4500 | Result |
|---|---:|
| Traversal sample | 900 frames |
| Mean rate | 44.59 fps |
| Frame time median / p95 | 19.35 / 27.20 ms |
| GPU time median / p95 | 13.66 / 15.04 ms |
| Local graphics memory median | 4,263 MB |
| Frames above 33.33 ms | 14 |
| Fully streamed frames | 504 |

This short window includes asset streaming and automated screenshot capture. Its largest frame took 433.51 ms. One virtual shadow map marking overflow remained. Frame pacing above 30 fps in sustained manual play remains unverified. The earlier DC030 profile did not include live video and audio capture under the same conditions, so this run cannot isolate the new cast’s performance cost.

## Independent review and remaining limitations

Band Design accepted the corrected stills and noted subtler fetlock highlights and a clearer hoof edge. The separate visual reviewer confirmed the restored local surfaces and saw no obvious broken slots or added clipping, while judging the scene-level change modest. The dark left wall and cramped resident view still limit legibility against C. Small head and ear gestures are clearer in detail than from the ordinary follow camera. A larger cast upgrade requires a compatible draught rig and motions, differentiated period residents, and a seated driver who aligns with the reins. The current benchmark remains within the existing street.

[Measured results](Results.json) · [Media checksums](SHA256.txt)
