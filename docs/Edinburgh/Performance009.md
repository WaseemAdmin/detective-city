# Clockmaker Street · DC-009 verification

22 December 2026 · Windows · Unity 6000.7.1f1 · URP

[Editor view](Street009.png) · [Windows live](Live009.png) · [Windows preview bake](Player009.png) · [Motion sample](Walk009.mp4) · [Frame data](Measurements009/) · [Implementation](../ARCHITECTURE.md#clockmaker-street--dc-009)

## What changed on the street

| Work package | Verification and limitations |
| --- | --- |
| Architecture | The [shop](Shop009.png), [market](Stall009.png) and [upper street](Uphill009.png) show arches, recessed shelving, carved surrounds and different roof lines. Six bays incorporate imported architectural details. Other facades and interiors still use modular geometry. The final revision lowers the book shelves under the fanlight and raises the rail behind the fruit seller. |
| Surface capture | Both Windows scenes reopened with 23/23 streaming scans, including ten new maps. Unity found matching colour and OpenGL normal maps on one Bricks096 material and one Wood080 material. Both suppliers and methods are documented in the [asset register](../StreetAssets.md#clockmaker-street--dc-009). Sandstone and weathered timber also carry packed occlusion, roughness and metal data with 1.5 m and 1.1 m tiles. |
| Detective | The [portrait](Face009.png) uses the original brows and stubble after a failed trial with angular extra hair strips. The coat has a finer weave, split tails and satchel motion. The [motion sample](Walk009.mp4) includes a walk, a look toward the shop and a short jog. Skin and facial detail are still simplified. |
| Delivery | The Clydesdale moves from [rest](Horse009.png) through [pull](Pull009.png) to [stop](Stop009.png). The rig advances 2.720 m, records 12 landings and rotates the front and rear wheels by 318.05° and 268.70°. Shoulder and hindquarter shaping and layered hair improve the silhouette. Leg feathering remains visibly striped. The controller's 141.9 mm peak lift and zero measured stance drift describe its targets. Rendered hoof slip still needs a close motion check. |
| Navigation | The [bend](Bend009.png) shifts the road up to 3.85 m. The Editor controller reached the shop, climbed the slope, [returned](Return009.png) and entered both existing passage stubs. The stopped cart blocked the detective near z = 1.420 m, with a 22 mm collision gap. The player regained the lane. Deliberately blocking and releasing the moving team remains unverified. |
| Street life | [Two people and one apple](Stall009.png) are visible at the 2.55 s sample. Six residents run authored routines. Their base faces repeat, the fruit is faceted and the player cannot buy goods. |
| Lighting | The overcast sky, fog, wet stone, lamp pools and camera grade are active in this study. At spawn, live lighting preserves the detective, horse and clock window more clearly. The preview lightmaps add shadow depth but obscure foreground detail. Keep live lighting for the visual review. |

A failed portrait test originally rendered only the wall and the customer vanished from the stall shot. Recalculating the temporary mesh bounds after each pose restored both close-ups. BAND's independent QA agent reviewed the corrections, scan checks, camera grade, final portrait and fabric, bookshop revision and stopped-cart test. The final Editor capture passed and the H.264 file contains 465 frames at 1920 × 1080, 30 fps, 15.5 seconds. Playback rate is independent of runtime performance.

## Final Windows measurements

The GTX 1050 reported 4,021 MiB to Unity. Each dedicated player rendered at 1920 × 1080 on Ultra with Direct3D 11. The same seed (8008), warmup circuit and eight landmarks were used throughout DC-009. A synchronous one-pixel readback follows every camera render. The figures include that wait and exclude normal display presentation. The 60 FPS target allows 16.67 ms per frame and the 45 FPS threshold allows 22.22 ms. The counts include individual slow intervals.

| Trial | Frames | Mean FPS | p95 ms | p99 ms | >16.67 ms | >22.22 ms | Adapter peak MiB |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| [Live](Measurements009/Realtime.json) | 4,525 | 108.38 | 11.04 | 11.66 | 1 | 0 | 906 |
| [Preview bake](Measurements009/base.json) | 4,098 | 98.12 | 12.92 | 14.19 | 11 | 2 | 876 |
| [Force LOD0](Measurements009/Lod0.json) | 4,091 | 98.00 | 12.09 | 13.61 | 13 | 3 | 833 |
| [Disable occlusion](Measurements009/NoOcclusion.json) | 4,257 | 102.01 | 11.82 | 12.81 | 7 | 4 | 827 |
| [Disable streaming](Measurements009/NoStreaming.json) | 4,197 | 100.50 | 12.54 | 14.39 | 7 | 3 | 699 |
| [Disable instancing](Measurements009/NoInstancing.json) | 4,132 | 98.92 | 12.75 | 14.65 | 21 | 9 | 737 |

### Five rendering checks

- **LOD** — With 39 groups at spawn, automatic detail drew 1,516,254 triangles versus 1,548,402 at highest detail. This saves 32,148 triangles. The timing difference is too small to attribute a speedup. Check for visual popping during a focused walk.
- **Occlusion** — Reload verified a 54,393-byte occlusion asset in the preview build. The native Editor counter read zero. Visibility, draws and triangles were identical across all eight landmarks with and without camera culling. No advantage was demonstrated.
- **Baked lighting** — The preview used two lightmaps on 212 of 225 renderers and 186 probes. The live build had no lightmaps or baked probes. The preview lost foreground detail and averaged fewer frames per second in these trials. This is a CPU preview at four texels per metre. A production bake remains untested.
- **Texture streaming** — The 23 maps reached mip zero at all landmarks with no pending loads. Peak texture memory was 72.29 MiB with streaming on or off in the preview and 70.35 MiB in the live build. The small scene did not demonstrate a saving.
- **GPU instancing** — The railings submitted 88 instances in one call. Spawn draws dropped from 926 to 665 with equal triangle counts. The count includes several passes. There was no clear frame-time improvement.

### GPU evidence and limits

Windows GPU Engine counters attributed 71.4–73.0% 3D usage to the standalone process in four samples during the no-streaming run. The editor in Play Mode registered 83.6–85.6% across four later samples. NVIDIA reported 96–98% whole-adapter load during the Editor samples. These are short windows. The memory column samples the entire adapter about once per second, including other processes. The Unity frame reports have no separate GPU timing samples. The measurements cannot isolate the bottleneck or predict focused Editor FPS. The original Editor logged an exception in `UnityEditor.Search.SearchDatabase.EnumerateAll` during startup. The delivery completed afterward. The Windows runs were free of that exception.

[Earlier trials](Measurements009/BeforeShelfRevision/) used the earlier bookshop and a different set of render batches. The same early live executable averaged 84.81 and 108.01 FPS in two runs. The slow first pass had 107 intervals above 22.22 ms, concentrated near seconds 0–4 and 24–30. Its repeat had zero. Do not assign that change to a graphics setting. The final live result trails [DC-008](Performance008.md) by 8.98 FPS with more actors and geometry and a modified route. Next, measure repeated focused runs near the return and spawn views, inspect actor and shadow costs, and check cart interruption before expanding.

### Reproduction

Use the [isolated Windows build steps](Performance008.md#build-reproduction) with fresh IDs. Both scenes were regenerated. `Bell009FinalLive` uses `-bellRealtime` with scene dependency hash `e91c6d39bc2e94e3a76b683ec187dd3a`. `Bell009FinalBake` uses `-bellPreviewBake` with hash `cd10538a840c1dff0727aefed883bbe4`. Both use `-bellFastDx11`. Run each player with `-batchmode -force-d3d11 -bellBenchmark -bellOffscreen -bellReport <new-directory>`. The last four trials add one of `-bellLod0`, `-bellNoOcclusion`, `-bellNoStreaming` or `-bellNoInstancing` to the preview player. Verify the eight landmarks, then recompute FPS from elapsed intervals and p95 by nearest rank in the matching CSV. The archived JSON omits the operating system and CPU description.
