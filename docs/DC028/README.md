# DC028 | Clockmaker Street environment benchmark

**Director review requested.** This is an isolated study of the existing 10 × 15 m neighborhood in 1890. The director selected environment reconstruction after the external Phase 0 review (about 3.8/10 overall). The DC028 target is 6/10 for the selected environment only. The two assessments have different scopes.

[Original C](../Edinburgh/C.png) · [Unchanged DC027](../Phase-00/Audit/RainLater.png) · [DC028 B](RainLater.png) · [Real-time movement video](https://raw.githubusercontent.com/WaseemAdmin/detective-city/main/docs/DC028/Gameplay.mp4) · [Implementation](../../tools/DC028/README.md)

![DC027 left, DC028 right, identical game camera](MatchedPair.png)

## Advisor review

**Independent verdict · 5.5/10 against a 6/10 environment target.** The investigation route passed. Wider reconstruction is on hold. At player height, check whether the shop lettering remains readable, the steps are clear and the wet road breaks up the lantern reflections as in C.

Each comparison shows DC027 on the left and DC028 B on the right. Both halves preserve the original pixels. Use the fixed camera above for the primary comparison. Texture loading at the ordinary camera capture remains unconfirmed.

[Third-person view](PlayLaterPair.png) · [Watchmaker facade](FacadePair.png) · [Road and drainage](RoadPair.png)

[References, installed tools and Shadow PC specifications](../Phase-00/REFERENCES_AND_TECH.md) · [Unreal plugin inventory](../Phase-00/Audit/UEPlugins.csv) · [Unreal executables](../Phase-00/Audit/UEExecutables.csv) · [DC027 review and recordings](../Phase-00/README.md) · [Production roadmap](../AAA_PRODUCTION_ROADMAP.md)

## What changed

| Part | Selection and evidence |
|---|---|
| Arch and facade | The former plain band gained a projecting ring of irregular stones, individual voussoirs, coping and rain staining. The stair entrance has deeper reveals, a recessed divided sash and a downpipe. These are custom Blender reconstructions with scanned surface detail. A complete period tenement kit was not acquired. [Stair detail](Stair.png) |
| Shop | Fitted timber pilasters, mouldings, brass fittings, raised panels and a fanlight give the retained display and doorway more depth. The interior, interaction and clocks are inherited. [Before](../Phase-00/GameplayScreenshots/Facade.png) · [After](Facade.png) |
| Street | Replaced the previous stone batches and polygonal pool ribbon with relief from Charlotte Baglioni's [Cobblestone Pavement](https://polyhaven.com/a/cobblestone_pavement) and Dimitrios Savva's [Rectangular Paving](https://polyhaven.com/a/rectangular_paving). The wet film follows height and local drainage. The iron grates and kerbs remain. Relief gain is estimated. [Before](../Phase-00/GameplayScreenshots/Road.png) · [After](Road.png) · [Threshold](Landing.png) |
| Lighting | Adapted Josh Dean's [Street Lamp 02](https://polyhaven.com/a/street_lamp_02) with separate glass, emissive elements and local lights. The base is an electric fixture adapted for a gas-light appearance. Period accuracy and photometry remain unverified. |
| Props | James Ray Cock's [Wooden Barrels 01](https://polyhaven.com/a/wooden_barrels_01) replaces the bright parcel stack. Foreground shelf blocks were reduced. Reusing the same cask still creates a conspicuous cluster. |
| Preserved | Daniel, the horse, carriage, pedestrians, controller, case, blocking volumes and previous maps. Their visual limitations remain visible. |

![Normal third-person camera in the selected build](PlayLater.png)

### Sourcing and limits

The [shared register](../../tools/DC028/Scans/coverage.json) covers 22 categories across general Fab, Quixel Megascans, Poly Haven, ambientCG and Sketchfab. The 110 entries comprise 82 carried references and 28 new or refreshed records. There were 62 blocked, 18 misses, 20 candidates, seven available in stock and three download groups. Counts are search outcomes. They do not measure artistry.

The selected Poly Haven and ambientCG inputs are recorded as CC0. Stock includes weathered timber, rock grain and leaking masks. See the register for creator credits and channel details. The private library retains originals and adapted binary assets. No purchase or new account agreement was required. A Fab listing marked free did not establish entitlement. Other records describe indexed pages only, unverified licenses, unavailable direct access, purchase flows and missing authenticated downloads. No account failure is inferred from catalog visibility alone.

## Verification

The editable world is `/Game/BenchmarkBSutherlandPassage` in the private MuirPreview project. The first map remains intact. Its missing distant pavement, Nanite moss fallback and foreground boxes prompted one correction. The three boundary rings matched at 401 exported positions and UVs each. The restored outer spans carry no collision. The selected map SHA-256 begins `649557f90575`. The original HighSutherlandPassage and controller DLL remain `6d53e1fea2d7` and `087e6b9a3818`.

The matched pair uses 1920 × 1080 DX12 SM6 gameplay on an RTX A4500 at (−465, 85, 113) cm, yaw 0°, pitch −1.5°, HFOV 84.342° and manual exposure bias −10. The diagnostic camera holds the opening pose at a fixed simulation step. C is artwork with an unknown lens. Close-ups use temporary camera positions. Only the side-by-side presentation joins images. The originals are native game captures.

The first matched profile sampled streaming in progress. The last 43 of 100 samples reached 100% requested data with zero pending before the matched screenshot. The early ordinary camera profile was still streaming. Residency at frame 462 (PlayLater above) is unconfirmed. Use RainLater for the main quality judgment. There is no separate per-angle residency measurement. Hardware ray tracing stayed off. The Virtual Shadow Map marking queue overflow recurred. No Nanite material fallback appeared in the five selected game logs.

The 100-frame matched window measured 24.67 ms median and 36.70 ms p95 frame time. GPU median was 11.15 ms. The ordinary camera window measured 26.75 ms median and 34.95 ms p95. Both include loading. The DC027 median of 17.37 ms was captured after residency settled. The samples cannot establish a sustained regression or improvement.

The separate [continuous recording](Gameplay.mp4) is silent, 37.7 seconds at 30 fps output on a 2400 × 1350 Windows capture surface. It retains engine warnings and uses simulated input. The [shop approach](Entry.png), [workshop](Workshop.png), [watch](Watch.png) and [return](Return.png) show the route from the native test. The video run rejected F at 877.38 cm and toggled inspection at 148.76 cm. Physical controls and oblique crossing stability are unverified.

[Art implementation](../../tools/DC028/Art/README.md) · [Road fitting](../../tools/DC028/Road/README.md) · [Media checksums](SHA256.txt)

The project files and private library are required to rebuild the scene. The workstation scripts also use the existing DC027 private27 and check_route modules. This publication does not include that unpublished implementation or the private source packages.

## Decision

**Independent visual reviews · 5.5/10.** Band QA and GPT-5.6 Luna each rated B below the target. QA noted that trim obscures the Sutherland lettering and measured weaker bright road highlights than in C. Luna saw better wet color and depth alongside repetitive paving, glossy saturated wood and uniform fog. The [team report](../../tools/DC028/README.md) records the measurement limits. No wider reconstruction has started.

**Desktop environment judgment · 5.3/10, below the proposed 6.** The new street reads better where the old black gutter polygons and bright boxes used to dominate. The fitted timber and arch show more depth. At player distance the barrels overlap the first treads, the road center loses broken highlights, and evenly repeated silhouettes and weak shadows still separate objects from the ground. A seam between the new flags and the retained entry paving remains visible. The far lane is continuous but lighter than the approach. Hold wider reconstruction for the director.

Band Gameplay verified 31 original blocking volumes, both jamb stops, the 34.78 m passage, watch handling and 35 movement trials. Camera framing at the hinge is still imperfect. A separate GPT-5.6 Luna code review requested stronger preflight and road evidence checks. The integrated checks now cover inherited manifests, serialized indices, source hashes and saved package bounds. A reported duplicate initialization was ruled out by the existing module guard and the successful B save. Desktop rehashed 272 manifest entries, 112 first-build entries and 2,361 protected records without a mismatch.
