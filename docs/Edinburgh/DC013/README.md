# Clockmaker Street · DC-013

23 December 2026 · Character and market comparison

[Before film](before-BellWalk.mp4) · [After film](after-BellWalk.mp4) · [Windows performance](Windows.json)

| View | DC-012 | DC-013 | What to inspect |
| --- | --- | --- | --- |
| Daniel | [Before](before-BellFace.png) | [After](after-BellFace.png) | Brow shading, stubble, collar, hat binding, woven cravat and strap buckle |
| At the fruit stall | [Before](before-BellExchange.png) | [After](after-BellExchange.png) | Upturned hand, fruit support, rounded shapes, apron and crate handle |
| Frame 241 | [Before](before-Cast241.png) | [After](after-Cast241.png) | Moving arms, glove silhouette, pockets and coat over the leading knee |

## Reproduction

The baseline uses game code from `07325ff`. The same cast camera sequence was added to the Editor recorder before changing the actors. Use Unity 6000.7.1f1 with graphics enabled on an isolated Windows copy of `game`. Invoke `-batchmode -quit -force-d3d11 -executeMethod DetectiveCity.BellStudy.Capture -bellWalk -bellCast` and set `-projectPath` to that copy. Save each run from its `Logs` folder separately before repeating. Without `-bellCast`, the existing horse and walk sequence remains available.

These silent clips are fixed-step Unity Editor camera renders. Each H.264 file contains 465 frames at 1920 × 1080, 30 frames per second and 15.5 seconds. The same camera positions, angles and fields of view were logged for 15 stills and five shared movie checkpoints. The hand close-up uses the baseline camera to the recorded precision. The additional revised frames 19 and 122 were inspected for lid closure and fruit contact. Only selected PNGs are tracked here.

| Frame | Shot | Camera position | Rotation | FOV |
| ---: | --- | --- | --- | ---: |
| 32 | Head turn | (0.709, 1.684, -1.733) | (4.30, 198.74, 0.00) | 23 |
| 75 | Apple handoff | (-1.440, 1.720, 7.690) | (3.47, 243.92, 0.00) | 28 |
| 154 | Standing | (1.890, 1.222, -0.270) | (4.74, 209.43, 0.00) | 38 |
| 241 | Walking | (2.495, 1.222, 1.710) | (4.74, 209.43, 0.00) | 38 |
| 397 | Jog | (2.595, 1.530, 1.379) | (1.40, 0.00, 0.00) | 52 |

## Art and motion

- `BellTailorHead` and `BellComplexion` use the existing [credited portrait and normal map](../../../game/Assets/StationStreet/BellLead/Source.txt). Eye gloss, eyelid closure, beard grain and shading under the brim are surface effects in head space. The face has no speech articulation or independent eye tracking.
- `BellTailorMotion` splits the glance between neck and head after gait sampling, adjusts arm relaxation and filters the satchel swing. The [credited ACCAD recordings](../../../game/Assets/StationStreet/BellLead/Credits.txt) still drive the stride. The leather surface follows the original finger weights.
- `BellTailorPattern`, `BellTailorFront`, `BellTailorBag` and `BellTailorCloth` build the cuffs, apron, turned collar, pockets, rolled hat brim, buckle and fabrics. The coat follows weighted joints. Fast turns can still expose cloth intersections.
- `BellTailorPortrait` updates the residents' surface normals and the seller's beard. `BellResidentsActor` rotates the grip toward the palm after reaching. `BellResidentsMarket` times the gesture and handoff. This is a scripted exchange without physical finger contact constraints.
- `BellArchitectureMarket` and `BellGeometry` use connected rings for smooth produce, with separate stems, leaves and crate handles. No new collision or case rules.

## Verification

BAND technical art, gameplay and design contributors proposed the eye treatment, gaze, work cuffs, leaf and crate hardware. Independent BAND QA passed the source and final corrections. The Editor route passed the shop, incline, return and two street stubs. The Windows build and the capture used identical copies of the sixteen changed source and shader files including metadata.

The real-time Windows player completed the eight-stop offscreen route on the GTX 1050 with Direct3D 11 at 1080p Ultra. The mean was **86.31 FPS** over 3,607 intervals. The 95th percentile was 13.58 ms. One interval exceeded 22.22 ms. Each interval includes a synchronous pixel readback. There were no GPU timing samples. This one run does not establish a speedup over DC-012 or measure interactive input latency, sound or web performance.

**Next milestone** — Check the moving coat, face, handoff and camera response during an interactive playtest. The residents still share a common head base. Distinct facial geometry and expressive facial rigs remain future work.
