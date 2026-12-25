# DC032 workshop material correction

The v1 candidate at `4a02fc1d2b23` passed the ordinary route at frame 1128. Its F inspection shows MUIR and both rim marks. The first workbench hold also softens inherited clock cases. Mip residency was unavailable. The timed views show that declining texture detail at startup cannot account for all of the differences.

Matched 1920 × 1080 screenshots use 8-bit image luma for comparison. The table gives pixel rectangles as left, top, right, bottom. Samples are three pixels apart. Detail is the mean absolute luma change across two vertical pixels.

| Region | A mean / detail | B mean / detail |
| --- | ---: | ---: |
| Opening worktop (160,670,350,715) | 45.8 / 7.05 | 19.9 / 0.32 |
| Opening inherited clock (1120,175,1260,290) | 24.6 / 2.61 | 28.8 / 0.70 |
| Timed Workshop floor (250,790,532,935) | 38.9 / 3.46 | 10.5 / 0.94 |
| Timed Bench side cabinet (1550,534,1670,558) | 96.8 / 10.21 | 103.6 / 10.28 |

The correction uses a new level, `/Game/WorkshopFinishSutherlandPassage`, and private additive packages under `/Game/DC032Finish`.

- `finishes.py` projects the same 200 cm wood scan along each board's metre UVs. A second intact strip suppresses scan joints. All four pine slots use the same material so board variation comes from the grain and per-board UV offsets. Dull wear and linear normal data remain.
- The limewash keeps a low-contrast mineral texture inside the room. Its exterior response follows v1 through Y530, with a transition to the interior finish by Y550. This removes the periodic patches from the interior surface without relighting the room.
- `stage.py` restores the verified original `Wood_Oak` interface on the repair bench. It keeps the original meshes and other finishes, and binds the two copied activity players to the same named components using the preserved clips and timing. It checks actor, lighting, camera, rain and blocker state after reopening.
- `run.py` protects the two source levels, v1 manifest, native evidence and inherited files. It writes the correction manifest in `C:/Hackathon/DC032/Stage/Saved/Art032Finish` after closing the editor.

The [advisor review](../../../../docs/DC032/README.md) contains the final matched gameplay and detail views. The reopened route passed and the different-model source review found no blocking issue. The artistic scores remain below the acceptance target.
