# Clockmaker Street measurement record

## Findings

[Preview lightmaps](Player008.png) · [Live lighting](Live008.png) · [Editor at spawn](Street008.png) · [Frame samples and landmark reports](Measurements008/)

The preview player `ClydeE` completed the warmup and measurement circuits. Its measured pass averaged **110.29 FPS** over 4,581 frames. The 95th percentile was 11.04 ms and the slowest frame was 33.34 ms. Four frames exceeded 16.67 ms and three exceeded 22.22 ms. Mean throughput cleared the target in this test. A sustained 45 FPS floor and interactive window performance remain unverified.

| Single traversal | Frames | Mean FPS | p95 ms | p99 ms | Frames over 22.22 ms | Median draws |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| [Preview baseline](Measurements008/base.json) | 4,581 | 110.29 | 11.04 | 11.97 | 3 | 283 |
| [Force LOD 0](Measurements008/Lod0.json) | 4,408 | 106.10 | 11.77 | 13.21 | 6 | 289 |
| [Disable occlusion](Measurements008/NoOcclusion.json) | 4,574 | 110.05 | 11.31 | 12.76 | 0 | 283 |
| [Disable streaming](Measurements008/NoStreaming.json) | 4,422 | 106.41 | 12.53 | 13.80 | 2 | 280 |
| [Disable instancing](Measurements008/NoInstancing.json) | 4,701 | 113.17 | 10.36 | 11.00 | 0 | 507 |
| [Live lighting](Measurements008/Realtime.json) | 4,876 | 117.36 | 10.31 | 11.16 | 2 | 281 |

Each report has a matching CSV. Frame counts, means, p95 times and slow-frame counts were cross-checked against the CSV intervals. The published JSON omits the host operating system and CPU identifiers. Each run used the same eight landmarks in the same order. Frame counts vary because each circuit used elapsed time.

- **LOD** — The study contains 37 groups. At the final spawn landmark, the automatic setting drew 1,032,252 triangles in 471 calls. Forcing the most detailed geometry drew 1,057,232 triangles in 489 calls. The automatic path saved 24,980 triangles and 18 calls there.
- **Occlusion** — The scene references a 47,528-byte occlusion asset. The native Editor counter read zero on reload. The enabled and disabled trials returned identical visibility, draw and triangle counts at all eight landmarks. There is no demonstrated reduction here. Repeat behind a solid corner in a larger district before budgeting any saving.
- **Streaming** — The scene reopened with 13 eligible scans. Unity reported 59,698,135 texture bytes (56.93 MiB) at peak in both runs. All 13 scans were resident at mip zero at the recorded landmarks. The toggle worked but no memory saving was observed in this small scene.
- **Instancing** — The application submitted 88 railing pieces in one instanced call. Disabling it increased the spawn draw count from 471 to 732 with the same triangle count. The change spans several rendering passes. The uninstanced run had a higher mean FPS in this trial. Fewer submissions did not establish a frame-time gain.
- **Lighting** — The preview used two lightmaps on 145 renderers and 186 baked probes. The live control `ClydeF` had zero lightmaps and zero baked probes. It preserved more detail on the horse, detective and shop interiors and had the highest measured throughput. Keep the live look for visual iteration. Revisit the bake after balancing the foreground and comparing the full profile under the same conditions.

The preview scene dependency hash was `772125951b5d459c6b87ce5123895d81`. The baseline player reported the dedicated GPU through D3D11. Whole-adapter sampling peaked at 742 MiB during this run. That includes other processes and can miss short peaks. Texture counters describe a different subset of allocations. GPU frame timing samples were unavailable. A missing timing is recorded as −1 in JSON and left empty in CSV.

## Test method

The test machine reports an NVIDIA GeForce GTX 1050 with 4,021 MiB of graphics memory through Unity 6000.7.1f1 on Direct3D 11. The quality tier is Ultra. Target 60 FPS at 1920 × 1080, with a 45 FPS lower threshold. A 60 FPS frame takes 16.67 ms. A 45 FPS frame takes 22.22 ms. Inspect slow frames as well as the mean.

The Editor route checks the clock shop, the uphill grade, the return journey and the two future district entrances. It samples movement directly. It cannot establish the Windows player's speed or test a physical mouse.

The original project entered Play Mode on the GTX 1050 and logged active Clydesdale animation and the railing submission. During Editor startup, `UnityEditor.Search.SearchDatabase.EnumerateAll` reported an `ArgumentOutOfRangeException` in search indexing. The horse continued updating after that exception. It remains an Editor issue to investigate separately. The six Windows player logs did not report that exception.

For the Windows test, build the dedicated study from an isolated project copy. The lightweight bake uses `-bellPreviewBake` with Progressive CPU, four texels per metre, eight direct samples, sixteen stored indirect samples (twelve requested), eight environment samples and non-directional output. This measures a preview configuration. The higher-resolution profile requires its own run. The GPU bake pilot was stopped under host memory pressure. An early CPU trial caught a scene reload with the default sky and was excluded.

### Build reproduction

1. Copy `Assets`, `Packages` and `ProjectSettings` from `game` into an empty `game/Builds/BellFinal008` project. Exclude any old `Assets/BellBakeGenerated` directory and its accompanying meta file. Use a licensed Unity 6000.7.1f1 Editor with the Windows target. Allow initial import to complete.
2. Run the Editor with `-projectPath <absolute-copy-path> -batchmode -quit -force-d3d11 -buildTarget Win64 -executeMethod DetectiveCity.BellPerformanceBuild.BuildWindows -bellFastDx11 -bellPreviewBake -bellBuildId CheckBaked`. Use a fresh ID for each build. To reproduce the live-lighting control, replace `-bellPreviewBake` with `-bellRealtime` and use `CheckLive`.
3. Launch the executable in the copy's `Builds/BellPerformance/<build-id>/<variant>` folder. Run one player at a time with the Editor closed. Assign a new output directory to each test.

The optional fast build is restricted to that isolated project path. The ordinary menu build retains its normal API selection. The first two-API attempt was stopped before packaging. The preview player used the same saved scene, selected D3D11 and filtered incompatible URP Lit ForwardLit combinations. The original build log listed 6,144 fragment variants across D3D11 and D3D12. The preview retained 1,536 D3D11 fragment variants and all 256 D3D11 vertex variants. The build log confirmed restoration of automatic graphics APIs. These are compilation counts. They do not measure the cost of a rendered frame.

Run the player with `-batchmode -force-d3d11 -bellBenchmark -bellOffscreen -bellReport <new-directory>`. The camera renders at 1920 × 1080. It saves one image before warmup. After settling, it follows a complete warmup circuit before timing a second circuit. The same route visits the street, incline, crossing and corner before returning to spawn. A one-pixel readback waits for the GPU on each frame. These measurements include the wait and omit normal window presentation. Use a focused run without `-batchmode` or `-bellOffscreen` for an interactive comparison.

## How to interpret each control

| Control | Comparison |
| --- | --- |
| `-bellLod0` | Force the highest level on all groups. Compare triangle counters and the same distant views. |
| `-bellNoOcclusion` | Keep the same baked data and disable camera occlusion. Compare visibility near the corner. |
| `-bellRealtime` at build time | Generate a separate player with live lighting. Compare lightmaps, probes and frame time. |
| `-bellNoStreaming` | Disable mip streaming. Compare texture memory and the resident levels on the source scans. |
| `-bellNoInstancing` | Submit the repeated railing pieces individually. Compare the submission log and draw counters. |

An unavailable counter is an unknown result. A successful call proves submission, while GPU event inspection is needed to establish what the driver actually drew. A single traversal per configuration can expose a regression. Small timing differences need repeated trials before changing the defaults.
