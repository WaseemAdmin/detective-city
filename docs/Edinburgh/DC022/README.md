# Rain Court · DC-022

Rain Court uses the same 10 × 15 m street outside the watchmaker’s shop as [Clockmaker Court](../DC021/README.md). The camera stays behind Daniel. Keeping its position fixed makes it possible to judge the size of the people and horse, how the paving meets their feet, and how the rain reads against dark and light surfaces.

![Reopened Rain Court with the bookstall on the left and a harnessed horse beside the clock shop](Hero.png)

The clearest change from the street is the left shelf. Dark leather and individual gilt bindings replace the bright blocks in the main view. The puddles interrupt the right-hand lamp reflection. The bell, steps, open arch, detective and red seal retain their positions. The scene still falls short of C in the stiffness of the figures, the regularity of the façades and the density of life beyond the arch.

## Launch on Shadow

The saved level is `C:\Hackathon\DC015\Unreal\Content\RainCourt.umap`, SHA-256 `4aabc525cb8230c4413460fb78c56c0c58a53469d537e7696a52ec0ef52ee2c2`. Open the existing project from PowerShell.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' C:/Hackathon/DC015/Unreal/CityStudy.uproject /Game/RainCourt -game -windowed -ResX=1920 -ResY=1080 -ForceRes -dx12 -sm6 -NoLiveCoding -nop4 -NoSound
```

The game window opens on a fixed camera. Use Alt+F4 to close that window. The separate investigation and earlier camera route are unchanged.

## Starting views

| [Edinburgh reference C](../C.png) | [Clockmaker Court](../DC021/Hero.png) |
| --- | --- |
| ![A detective approaching a crowded wet street with a horse and carriage beside a watch shop](../C.png) | ![The previous Unreal view with a left book stall, three residents and a cart facing downhill](../DC021/Hero.png) |

In C, the people have distinct silhouettes and the horse stands between visible shafts. The wet stones vary in size, wear and spacing. In the previous view the books repeat in broad bands, some scan seams cross the modelled joints, and the horse and figures hold rigid poses. Inspect the cart connections and book edges from the side as well as from the main camera.

## Matched view and court

The starting revision is `766ac3c`. The preserved map `/Game/ClockmakerCourt` has SHA-256 `6ed0b7475b184c60086752b00897772ba3bacdbb1b9ea25555c6dded51c16c5b`. Its 1920 × 1080 reference frame starts with `604bcdbe7801`.

| Measurement | Value |
| --- | --- |
| Camera position in Unreal centimetres | X −465, Y 85, Z 113 |
| Orientation and lens | Pitch −1.5°, zero yaw and roll, 54° vertical field of view |
| Court in metres | X −5.00 to +10.00 uphill, Y −4.25 to +5.75 toward the shop |
| Road profile | Six metres wide. The centre rises 4% uphill and falls 1.5% toward either kerb. |

## Reopened game views

The [capture sequence](../../../tools/DC022/Art/rain_evidence.py) takes the first three images from the same camera before moving it for inspection. Log times measure wall seconds since Unreal brought the level up for play. Frame numbers come from the game log.

| 1920 × 1080 PNG | Frame | Seconds | SHA-256 prefix | What to inspect |
| --- | ---: | ---: | --- | --- |
| [Hero](Hero.png) | 79 | 4.969 | `9a8f7a0037e6` | Matched framing and light on the right wheel track |
| [Rain later](RainLater.png) | 88 | 5.474 | `e2055e3c5a5a` | Same pose 0.505 s later |
| [Third sample](Niagara.png) | 100 | 6.044 | `9bd2c5f3ab12` | Streaks over the dark shelves. No legible particle counter in this image |
| [Floor](Floor.png) | 133 | 7.013 | `2683e52d6e17` | Broken highlights and joints. Some pool edges look abrupt |
| [Books](Books.png) | 161 | 7.802 | `df8b7f484211` | Varied bindings and the central encyclopedia run |
| [Cast](Cast.png) | 189 | 8.599 | `aba2edaf9f95` | The old bright book blocks remain visible behind the two men at the left edge |
| [Harness](Harness.png) | 217 | 9.445 | `4090c4397fd0` | Collar, bit, traces, shafts and hoof contact |

## Five-source search

The [source record](../../../tools/DC022/Scans/coverage.json) includes queries, creators, rights, access checks, measurements and file hashes. The scout ran 20 searches for people, horses, books and rain. **All five floor entries reuse the [DC-021 road checks](../../../tools/DC021/Scans/coverage.json)**. Each carries a `reused` field. The team rechecked the local files without repeating those searches. A miss means the search returned no qualifying result. A partial match supplies only part of the asset. A blocked listing requires access or rights that could not be verified. Candidates were inspected without acquiring files. Local items were already on Shadow.

| Category | General Fab | Quixel Megascans | Poly Haven | ambientCG | Sketchfab |
| --- | --- | --- | --- | --- | --- |
| Period people | [Victorian workers](https://www.fab.com/listings/833854f8-ad74-4588-818a-840cc7ac679d) · blocked | Miss | Miss | Miss | [1830s coat](https://sketchfab.com/3d-models/1830s-frock-coat-unbuttoned-bb2d52721c394447904afa41f70ca56c) · partial |
| Horse | [Horse](https://www.fab.com/listings/cf6a905e-4272-41a9-ba6a-56773a2069d6) · owner supplied | [Chestnut texture](https://www.fab.com/listings/b49e8a4c-287b-4bed-8b38-0b70b210c164?lang=en) · partial | [Horse head](https://polyhaven.com/a/horse_head) · partial | Miss | [Draft horse](https://sketchfab.com/3d-models/realistic-heavy-draft-horse-feathered-legs-5d405ae9ba7c4067aa8868b46a0f2610) · blocked |
| Books | [Leather book](https://www.fab.com/listings/30b7ac46-cbf2-42c0-b9ef-cc7eb110594c?lang=en) · candidate | [Historic book](https://www.fab.com/listings/8351d3fa-79e4-4860-aa4d-cbeb15561868?lang=en) · blocked | [Encyclopedia set](https://polyhaven.com/a/book_encyclopedia_set_01) · acquired | [Leather 007](https://ambientcg.com/view?id=Leather007) · partial | [Old Book](https://sketchfab.com/3d-models/old-book-84145cf4a3984ff59867f8abfe9138ad) · candidate |
| Floor | Miss | [Cobblestone](https://www.fab.com/listings/9cd1d969-e039-4f26-81bb-6314980d5476) · local | [Cobblestone Pavement](https://polyhaven.com/a/cobblestone_pavement) · local | [Paving Stones 151](https://ambientcg.com/view?id=PavingStones151) · candidate | [Granite paving](https://sketchfab.com/3d-models/granite-parkway-paving-c8386177175e4e94a7362a6baa437d69) · candidate |
| Niagara rain | [Rain VFX](https://www.fab.com/listings/c996b6a7-b9d8-4b5c-9c18-14f07ffaf054?lang=en) · blocked | Miss | Miss | Miss | Miss |

The Victorian workers and Niagara pack led to purchase or licence selection. The Sketchfab draft horse’s download and attribution requirements remained unresolved. The Quixel chestnut result is a 39 cm texture sample. The search record reflects the original access check. The owner subsequently supplied the general Fab horse under the approved Fab EULA.

## Acquired sources

**Books.** John Malcolm’s [Book Encyclopedia Set 01](https://polyhaven.com/a/book_encyclopedia_set_01) uses the [Poly Haven CC0 licence](https://polyhaven.com/license). The listed width is 0.6 m. The 20 volumes together measure 55.13 × 23.74 × 16.31 cm in the source geometry, with 67,306 triangles. The glTF, 2,547,932-byte buffer and six 2048 × 2048 texture maps matched the provider manifest. The source files stay under `D:\Hackathon\Assets\DC022\Books` on Shadow. The saved `Innes Second Hand Books` actor uses `Innes_Edition` and `Innes_Paper`. The middle shelf shows the [adapted set](Books.png).

**Horse.** The owner downloaded Kamilla Kraus’s [Horse](https://www.fab.com/listings/cf6a905e-4272-41a9-ba6a-56773a2069d6), listed as AI-generated, under the [Fab EULA](https://www.fab.com/eula). The supplied GLB contains 50,226,712 bytes with SHA-256 `8dcc2fad9704c0bddd6876b3c9224c6ab9c2f836d101656c619249551b166233`. Keep the model and all derivatives private.

### Horse selection

The team retained the [Mint Clydesdale](https://mint.gg/free-3d-models/clydesdale-horse), recorded as CC0 in the [asset register](../../StreetAssets.md). The Blender comparison used the same 2.158 m overall height for both horses. The Fab horse had 4K colour and normal maps, but its longer body and wider stance put the existing harness farther from the surface.

| Blender measurement | Mint Clydesdale | Owner-supplied Fab horse |
| --- | --- | --- |
| Body length × width | 2.428 × 0.754 m | 3.375 × 1.029 m |
| Body triangles | 19,770 | 475,352 |
| Bit to nearest surface | 2.6 cm | 6.0 cm |
| Girth to nearest surface | 2.4 cm | 6.9 cm |

Only three separated contact regions on the Fab model fell within 8.5 cm of the road profile in the test pose. That made four planted hooves difficult to reconcile with the shafts and harness. The comparison ran in memory. No Fab derivative was saved or imported. The [cast builder](../../../tools/DC022/Cast/build_cast.py) uses the existing Watch Market and Watch Detective meshes.

## What changed in the meshes

| Output | SHA-256 prefix | Triangles | Use |
| --- | --- | ---: | --- |
| RainSetts | `eb5567182d2d` | 374,852 | A copy of the paving with wear on 1,060 setts, varied joint openings and 11 shallow puddles |
| Innes | `66d79d01b452` | 118,130 | 394 individual bindings and 20 adapted encyclopedia volumes |
| RainTeam | `7218bf71dd57` | 204,083 | Residents, cart and horse with blinkers, lined collar, hames and buckles |
| RainLead | `d444c2d23769` | 102,054 | Daniel with a shaped coat back, folds and vent |

[Street construction](../../../tools/DC022/Street/courses.py) varies the stone lips and cuts recesses for water while protecting 195,843 vertices. The imported road includes the original approaches outside the court. The changes stay local to the court. [Book bindings](../../../tools/DC022/Street/bindings.py) vary the leather, corners and gilt. The new cases stand in front of the old rows. The [street importer](../../../tools/DC022/Street/street.py) uses the cover and paper colour maps from the six downloaded images and reuses the four existing Court paving materials. The Quixel paving remains unused.

The [cast importer](../../../tools/DC022/Cast/cast.py) reuses the `WatchClose Daniel` and `WatchClose_Market` actors. The latter holds both the [adapted residents](Cast.png) and the [harnessed Clydesdale](Harness.png). The [floor view](Floor.png) shows the `Worn granite courses` actor with Court_Damp, Court_Rain, Court_Water and Court_Basalt from Clockmaker Court. The map contains references to all four new meshes. The two imported book textures have references in the saved material files.

The [cast contact check](../../../tools/DC022/Cast/contacts.py) fits each support separately, with a maximum correction of 13.39 mm. A second calculation intersected low vertices with the triangles in the final RainSetts file using barycentric interpolation. The lowest points on four hooves, four tyres and six boots sat 0.8 mm into the surface, within 0.1 mm of the target. The remaining two shoes were checked against the footway grade. These figures describe the exported pose. They do not measure rig motion, collision or weight transfer.

## Reading the rain evidence

**Configured.** [The rain installer](../../../tools/DC022/Rain/rain.py) copied Unreal’s lightweight fountain template to `/Game/RainCourtAssets/Rain/NS_CourtRain` and bound `M_RainStreak`. The [stateless emitter](../../../tools/DC022/Rain/emitter.py) requests 760 velocity-aligned sprites per second across a 14 × 8.1 × 0.35 m box centred at (2.70, 0.28, 6.50) m. It sets downward speed to 7.35–8.64 m/s, lifetime to 0.974–1.02 s and length to 12–24 cm. The settings describe intended behaviour.

**Observed.** The [level script](../../../tools/DC022/Art/RainCourt.py) counted 577 inherited [mesh paths](../../../tools/DC017/Rain/rain.py), 567 initially visible and zero visible after binding Niagara. The game reopened in UE 5.9 D3D12 SM6 with GameModeBase. The world manager reported one running simulation. Two component dumps identified `NiagaraActor_0.NiagaraComponent0` with active `NS_CourtRain` at frames 77 and 86. Both dumps contained empty CPU emitter lists. The verifier therefore printed zero reported particles. These logs establish system activity only.

**Renderer.** CameraActor_3 retained 84.342° horizontal FOV and manual exposure bias −10. Runtime queries reported TSR 4, Lumen GI and reflections 1, volumetric fog 1, Sky Atmosphere 1, virtual shadow maps 1, Nanite 1 and Substrate 0. A project switch cannot show which meshes used Nanite. The non-Nanite shadow marking queue overflow warning recurred. The editor warned about setting auto-activation after construction. The two game dumps show that component active.

## Isolating the rain

**The moving streaks come from Niagara sprites.** In a separate [game session](../../../tools/DC022/Art/isolate_rain.py), the camera stayed locked and the simulation stayed active. Only sprite rendering changed. The log shows `fx.EnableNiagaraSpriteRendering` immediately before each capture. Reflections, chimney smoke and other animated materials kept running.

| Image | Game frame | Seconds | Sprite query frame and result | Active component frame | SHA-256 prefix |
| --- | ---: | ---: | --- | ---: | --- |
| [On A](OnA.png) | 77 | 4.500 | 73 true | 74 | `b0ee24df117e` |
| [On B](OnB.png) | 94 | 5.202 | 90 true | 91 | `90a689fa581f` |
| [Off A](OffA.png) | 131 | 6.215 | 128 false | 129 | `218c47369f81` |
| [Off B](OffB.png) | 148 | 6.866 | 144 false | 146 | `d1d7d9c78810` |

**Measured.** At native resolution, use the upper left as (0, 0). On the dark underside of the arch, compare a 16-pixel vertical line with the two lines six pixels to either side. Use the mean of the three 8-bit colour channels. At (941, 242) the line was 51 levels brighter than its neighbours in On A. At (955, 251) a different streak was 49 levels brighter in On B. Both locations were within one level of their neighbours in both off frames.

Across x 665–1087 and y 179–391 inclusive, 727 pixels changed by at least 16 levels between the two on frames, versus nine in the off pair. On A still shows texture streaming, so local streak contrast is stronger evidence than a whole-image difference. The comparison establishes visible change over time. It does not measure particle count, follow an individual drop or prove smooth frame pacing.

The four full-size PNGs match the hashes in `RainCourtFrames\Isolation\Isolation.json`. The game log hash starts with `64dc42dddd84`. Art corrected the post-capture log path and checked the existing evidence offline. The script hash in the record identifies that corrected reader. The saved level stayed unchanged.

## Verification

The [runner](../../../tools/DC022/Art/run_rain.py) checks 336 original project files, the new map, assets, source and captures against the local records in `C:\Hackathon\DC015\RainCourtFrames`. Run the check from the repository root without launching Unreal.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/ThirdParty/Python3/3.13/Win64/python.exe' -B tools/DC022/Art/run_rain.py verify
```

All 20 DC-022 inputs in `Inputs.json` matched their repository counterparts, including the four restored Cast files. The manifest also records the shared DC-021 helper. The coordinator compared 462 protected files, including earlier evidence. All matched. The preservation checks overlap. The session saw no pre-existing editor process in either snapshot, so the existing preview’s continuity remains unconfirmed.

**Band QA.** GPT-6 QA matched 106 manifest entries and 579 protected files. The tower and clock aligned with zero pixel shift. On the bridge at x 805–1006 and y 179–277, QA looked for continuous vertical changes above eight luma levels relative to neighbours five pixels either side. The longest run measured 49 pixels with sprites on, one pixel with sprites off and 26 pixels in the original Hero and RainLater pair. QA passed the saved study and visible rain. The dark joints and the bright older books in the side view remain visible.

**Independent review.** GPT-5 Codex reviewed the GPT-6 work read-only, including the saved map, source, isolation frames, launch instructions, [owner standards](../../../AGENTS.md), [development skill](../../../.agents/skills/detective-city-development/SKILL.md) and its seven references. The reviewer passed the fixed-camera visual study. All eleven archived PNGs match the game outputs byte for byte.

**Deferred.** The cast and horse hold static poses. The study does not test walking, load transfer, clue interaction or a playable case. Splash coverage, shelter clipping, frame pacing, overdraw and target hardware performance remain unmeasured.
