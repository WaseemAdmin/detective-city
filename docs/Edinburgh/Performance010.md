# Clockmaker Street · DC-010 verification

Unity 6000.7.1f1, URP, Direct3D 11, GeForce GTX 1050 with 4 GB, Ultra at 1920 × 1080. The test project was isolated from the main Editor. The [plan](Plan010.md) and [architecture notes](../ARCHITECTURE.md#clockmaker-street--dc-010) explain the scope.

## What the camera and controller established

| Area | Evidence and limits |
| --- | --- |
| Detective | The [new face](Face010.png) has 37,672 vertices and 41,154 triangles. It follows the existing rig. The previous whole-body alternative lacked finger joints. The [hands](Hand010.png) now use 7,620 articulated vertices. The revised collar sits lower. Lapels, coat hems and skin still show simplified shapes. No expression animation. |
| Motion | The [silent Editor sample](Walk010.mp4) contains 465 H.264 frames at 30 fps. The capture logged the 1.485 m walk cycle and 3.134 m run cycle. Inspect the pull at 3 s, walking around 8 s and jogging near 13.3 s. The [ACCAD recordings and adaptations](../../game/Assets/StationStreet/BellLead/Credits.txt) drive the body. A human playtest is still needed to judge turning and foot slip. |
| Freight | Compare [start](Horse010.png), [pull](Pull010.png) and [stop](Stop010.png). Across 351 sampled poses, 410 sole vertices showed a maximum planted drift of 0.001 mm. The cart moved 2.720 m with 12 impacts, peak target lift of 138.2 mm and front/rear rotation of 318.05°/268.70°. This checks the sampled stance on this delivery. It cannot establish animal biomechanics or other gaits. |
| Navigation | The Editor controller reached the shop and incline, returned and visited both side boundaries. The parked cart blocked the player at z = 1.420 m with a 22 mm gap. The player recovered the lane. A person interrupting a moving cart remains untested. |
| Architecture | [Street](Street010.png), [bookseller](Facade010.png), [court](Court010.png), [window](Bay010.png) and [bend](Bend010.png). The grouped façade retained 44 openings and all 198,518 triangles. Eleven local sections replaced 162 source material slots with 50 renderers. These counts describe construction, not actual draw calls. |

The initial compile failed because Unity's installed Audio module was absent from the project manifest. Enabling the built-in module restored compilation. Independent BAND QA reviewed the changes and identified an undiscoverable mute preference. The authors added the current M state to the first nine seconds of help and the H overlay. The source recheck passed.

## Interactive verification

The original project entered Play Mode through `DetectiveCity.BellStudy.Play` with the GTX 1050. The Editor reported the existing `UnityEditor.Search.SearchDatabase.EnumerateAll` index exception. The scene continued running, loaded the portrait and both recordings, completed the delivery and emitted the audio diagnostic. No action was taken on the search index.

In the Editor and the non-batch Windows player the diagnostic recorded one active camera listener, both rain sources playing, the distant street source active, 12 hoof plays and mute off. The single `AudioListener.GetOutputData` read at delivery end returned zero in both applications. A separate Windows per-process peak meter sampled each session 80 times at roughly 20 ms intervals. Both returned 80 nonzero values, with peaks of 0.02954 in the Editor and 0.04266 in the player. This verifies signal in the audio sessions. It does not measure speaker volume or establish the perceived mix, exact acoustic alignment or mute persistence across launches. Manual mouse and keyboard feel remain untested in this pass.

The 63 changed Unity asset and source files matched the isolated final copy. The motion and audio credits were copied beside the local player. Retain this step when packaging future distributions.

## Windows player checks

The route uses eight stops, seed 8008 and wall-clock intervals between completed offscreen renders with one-pixel readback. Audio and interactive input are excluded. The 60 FPS average target and every interval over 22.22 ms are evaluated separately. CPU frame samples are available. GPU timing samples are unavailable, so a bottleneck cannot be assigned to the GPU from these results.

| Snapshot | Frames | Mean FPS | p95 ms | p99 ms | Slower than 45 FPS | Peak sampled texture bytes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Early live](Measurements010/PreGrouping.json) | 2,954 | 70.04 | 23.73 | 60.04 | 157 | 82,220,512 |
| [Grouped live](Measurements010/Realtime.json) | 3,392 | 81.27 | 15.07 | 20.62 | 26 | 90,609,088 |
| [Preview bake](Measurements010/base.json) | 3,479 | 83.23 | 14.50 | 16.07 | 10 | 92,640,748 |
| [Highest LOD](Measurements010/Lod0.json) | 4,135 | 98.98 | 12.39 | 13.26 | 0 | 92,640,748 |
| [Occlusion off](Measurements010/NoOcclusion.json) | 4,037 | 96.67 | 12.72 | 13.58 | 4 | 92,640,748 |
| [Streaming off](Measurements010/NoStreaming.json) | 4,156 | 99.43 | 12.07 | 13.13 | 0 | 92,640,748 |
| [Instancing off](Measurements010/NoInstancing.json) | 3,992 | 95.53 | 13.66 | 15.41 | 6 | 92,640,748 |
| [Final tailoring, live](Measurements010/Tailored.json) | 4,211 | 100.82 | 11.88 | 12.25 | 0 | 90,609,088 |

The final live retest rebuilt the Windows player as `Bell010Tailored` against the same saved static live scene. The revised runtime neckline adds 924 rendered triangles at each stop. The draw counts match the earlier grouped live run. Timing varied enough that the last result should be treated as one observation. The improvement cannot be attributed to tailoring. The last player sampled an adapter-wide peak of 625 MiB through NVIDIA telemetry, including other processes. Short peaks may be missed.

The first live player predates the new portrait, gait, sound assets and grouping. Between that run and the grouped live run the average fell from 502.8 to 393.4 draws per frame, with 900 to 627 draws on the return and 820 to 693 at spawn. At the return, triangle counts increased from 1,844,072 to 1,921,184. These observations include changed content and machine load. They do not isolate a speedup attributable to a single code change. The [DC-009 live run](Performance009.md) averaged 108.38 FPS with zero intervals slower than 45 FPS.

## Five rendering checks

* **LOD.** The 39 groups saved 31,668 triangles at spawn compared with forcing the highest detail. That forced run had shorter frame times. This comparison establishes the geometry reduction only.
* **Occlusion.** The preview scene saved 58,980 bytes of occlusion data. Toggling camera occlusion produced identical draw, triangle and visible static renderer counts at all eight stops. No culling gain is evident on this route.
* **Baked lighting.** The preview used two lightmaps, 237 mapped renderers and 186 baked probes. Compare [live](Live010.png) with the [preview bake](Player010.png). The bake darkens the windows, lead and horse. Keep live lighting for the review. The preview used 4 texels per metre and 8 direct, 16 indirect and 8 environment samples.
* **Texture streaming.** Each benchmark logged 23 scans. The preview runs with streaming on and off both peaked at 92,640,748 sampled texture bytes with zero pending requests at all stops. This does not demonstrate a memory saving. These counters cover textures, not total VRAM.
* **GPU instancing.** At spawn, instancing reduced draws from 954 to 693 with the same triangle count. The player reported 88 railing instances in one instanced submission. Differences in elapsed time across single passes can also reflect warm-up and other system activity.

## Reproduction

Follow the [isolated build procedure](Performance008.md#build-reproduction). The grouped live player used `Bell010FinalLive`, `-bellRealtime` and scene hash `b466dea2a538e631302794f9ddf95ec2`. The comparison used `Bell010FinalBake`, `-bellPreviewBake` and scene hash `ba03820ed5531568d57ccb08d2698948`. Both used `-bellFastDx11`. These paired tests precede the last neckline adjustment.

Run each player with `-batchmode -force-d3d11 -bellBenchmark -bellOffscreen -bellReport <fresh-directory>`. In the preview player add one switch per subsequent run, in order, `-bellLod0`, `-bellNoOcclusion`, `-bellNoStreaming` and `-bellNoInstancing`. The [frame intervals and reports](Measurements010/) omit OS and CPU identifying fields. Each report was checked against its CSV for sample count, eight stops, mean FPS, nearest-rank p95 and the slow-frame count.
