# Architecture

## Clockmaker Street · DC-010

The art pass keeps Unity 6000.7.1f1, URP, the existing mouse camera and the same street boundaries. The owner set the subsequent order to **story and world**, **gameplay design**, then **technical architecture**. Systems for a new investigation stay outside this pass.

### How the detective moves

1. `BellStudy.Prepare` assigns the original driving skeleton. `BellCastingAssets.Assign` reads the model's finger weights in the Editor and stores them with references to the lead's head, maps and motion samples. This keeps the full FBX readable only where required. `BellCasting.ReadHands` checks the vertex count and UV order before transferring weights.
2. `BellTailor.Dress` separates the lead from the resident costume path. `BellTailorHead.Hands` drops the shared face from the visible skin. `Read` checks the packed head shape, fits its neck inside the collar and reconstructs tangents for skin shading. The new portrait follows the head joint. It has no facial performance or speech animation.
3. `BellRecordedStride.Sample` advances by actual distance divided by the blended stride length. A blocked character stops advancing through the recording. Two cycles from the [ACCAD Open Motion Project](https://accad.osu.edu/research/motion-lab/mocap-system-and-data) feed the pelvis, torso, arms and legs. The walk spans 34 samples and the run 19 at 30 Hz. Each sample contains 13 segment directions, lateral sway and foot clearance. `Align` rotates the joints toward their measured directions. The controller still owns movement through the world.
4. `BellTailorMotion.Sample` applies the recording, turn inertia, coat movement and bag swing after the shared gait. `StreetGait.RefreshContacts` updates the foot contacts after the pose changes. Wrist and finger curl, turning and idle movement remain authored. The Editor steps the same sequence explicitly for the [motion sample](Edinburgh/Walk010.mp4).

### Delivery and sound

`BellCarriagePull.Sample` advances to each touchdown within a frame before posing the remaining interval. `BellCarriageLeg.Pose` transfers load through five pivots per leg. `BellCarriageClyde` coordinates body sway and braking. `BellCarriageMuzzle` follows the skull. The original static Clydesdale remains the source. Its animation is procedural. `BellCarriageContactCheck` samples actual skinned sole vertices in the Editor. It excludes swing and resets the anchor for each new stance.

`BellWeather` attaches `BellAudio` during interactive play. `Configure` places two rain sources, a distant street bed and a four-source pool for hoof strikes. `HoofLanded` places a one-shot at the foot contact and varies volume with load. `BellAudioClips.Street` synthesizes wind and wood sounds. The [recording register](Edinburgh/Audio010.md) identifies the rain and hoof edits. `Update` saves the street's mute preference and `BellStreet.OnGUI` shows its current value. The scripted movie and batch measurements omit this interactive sound path.

### Street and lighting

`BellArchitectureFacade` selects the bays and aligns their pivots with the grade. `BellArchitectureKit` pairs imported openings with their window or door inserts and binds three colour and normal atlas pairs. These six textures are separate from the 23 surface maps in the benchmark. `BellWeatherLights` controls shadow bias and softness on the street light. `BellWeather.Reflection` prioritizes the watch shop and captures two local HDR probes on startup. The wet stone shader blends reflections with rough stone at grazing angles. Moving subjects can diverge from these startup reflections.

`BellArchitectureRows.Append` reads the imported submesh indices and applies the bay transform. It preserves the first UV set, transforms normals with the inverse transpose and groups vertices by material. `Flush` ends the section before the next building, gable or court level, so visibility can still change along the route. The Editor generates 50 renderers from 162 material slots across 11 sections. `Check` verifies that all 198,518 triangles survived. Saved Windows scenes use those meshes. Runtime construction from scratch outside the Editor retains the individual source meshes.

## Clockmaker Street · DC-009

The [street plan](Edinburgh/Plan009.md) keeps the same playable area. The evidence for the new build lives in the [verification record](Edinburgh/Performance009.md). The implementation separates the street survey, static geometry and animated inhabitants so that changing a shopfront does not change the detective's controller.

### Street and materials

* `BellStreet.Offset` shifts the centreline up to 3.85 m to the right and eases the bend back toward the tower. `Height` integrates successive grades. `Map` removes the previous uniform slope from authored positions before applying the new survey. `BellGeometry`, the ironwork, lights and performance route use the same coordinates. Keeping the original longitudinal positions preserves the side passages and the space for the cart.
* `BuildStatic` creates the block once. `BellArchitectureFacade` incorporates selected building meshes, `BellArchitectureHouses` shapes the skyline, and `BellArchitectureShops` and `BellArchitectureMarket` assemble the ground floor and produce display. `BellArchitectureInstances` groups repeated ironwork separately. The block combines imported parts with procedural joinery and masonry.
* `BellStudy.Prepare` resolves the textures. `BellBlock` supplies the surface shaders with material maps. `BellBakeSurfaceChecks` checks import colour space, normal orientation, mip streaming, shader bindings and the scale of the packed surfaces. Missing or mismatched materials should stop packaging. See the [scan manifest](Edinburgh/Scans009.md).

### Actors and motion

* `BellTailor.Outfit` adapts the shared character. `BellTailorPortrait` samples head vertices to vary proportions and place residents' facial hair. The detective keeps the original brows, hair and stubble because the additional strips looked angular in close-up. `BellTailorPattern` and `BellTailorCloth` define the silhouette and fabric. `BellTailorMotion.Sample` reads travel and turning after the main gait to move the split coat and bag. The movement clip and collision controller retain responsibility for foot travel and player input.
* `BellResidents` sets the routines. `BellResidentsActor.Pose` samples the walk by distance, applies posture and directs the reaching arm. `BellResidentsMarket.Serve` coordinates a seller, a customer and one apple over a repeating 12-second interval. This interaction does not change inventory or case progress.
* `BellCarriage.Build` connects the Clydesdale and cart to a common kinematic root. `BellCarriagePull` ramps the delivery speed and reduces it when the player obstructs the path. `BellCarriageLeg` places the feet in staggered phases. `BellCarriageClyde` poses the weighted body, `BellCarriageHair` adds hair geometry, and the harness follows the load. `Roll` converts distance into separate axle rotations. `TryGetHoofContact` supplies the contact shadows with moving hoof positions. The Arabian remains a separate asset.

### Lighting and persistence

`BellWeatherLights` places the sun, lamp spill and probes. `BellWeatherSky` generates the overcast panorama. `BellBakeAssets` persists the panorama with its material so the saved scene can reload independently. `BellWeather` attaches a volume to the street camera at runtime in both paths. The neutral tone curve, +0.10 exposure, reduced contrast and saturation, cooler midtones and slightly warmer highlights aim to separate the dark coats from the shop interiors. The rain, smoke and lamp halos share a clock in `BellWeatherVeil`. `BellWeatherContacts` follows boots and hooves at ground level.

The ten new maps support streaming at import. The Windows build makes streaming copies of the thirteen earlier textures for this scene. That keeps the other street studies' source import settings intact. The Editor's 10/23 source count and the dedicated player's 23-map requirement describe different stages of the pipeline.

### Test boundaries

`BellStudy.Capture` moves the controller between landmarks and checks the sightline, grade, return and side passages. `BellWalk.Poses` samples skinned meshes for manual Editor rendering. An Editor frame sequence shows choreography at a chosen sample rate. Measure throughput separately with `BellPerformanceRoute` in a freshly built Windows player. Verify close-ups visually because a passing route does not imply that the right actors are in the frame.

## Clockmaker Street · DC-008

The Edinburgh study has two entry points. `BellStudy.Prepare` loads its assets and prepares an empty scene. **Play Clockmaker Street** builds the street in memory for rapid visual iteration. **Build Clockmaker Street Windows** serializes the static environment and generates lighting and visibility data before packaging a dedicated Windows player. The temporary Editor scene does not inherit that bake. The Web investigation and harbour study retain their own entry points.

| Responsibility | Implementation | Reason |
| --- | --- | --- |
| Architecture | `BellBlock`, `BellArchitectureHouses`, `BellArchitectureShops`, `BellArchitectureIron` and `BellGeometry` compose stone walls, recessed sash windows, rooflines and shop interiors. | Keep a continuous collision boundary while allowing detailed visual relief and independent distance groups. |
| Atmosphere | `BellWeatherLights` establishes the sky and lamps before baking. `BellWeather` drives rain and smoke, with a local reflection probe for the street. | A single probe update limits the cost of wet reflections. Moving reflections can lag or be absent. |
| Clothing | `BellTailor.Dress` extracts the visible portrait and hands after gait binding. `BellTailorPattern` and `BellTailorCloth` supply fitted garments. | Keep locomotion and the bag on the existing skeleton, with no changes to the source FBX. |
| Street activity | `BellResidents.Build` creates a bookseller, constable, clerk and courier. `BellResidents.Sample` advances work and a letter exchange using the same clock as the scripted capture. | Repeatable local animation makes visual comparisons practical. These are staged routines with a shared character base. |
| Freight | `BellCarriage.Build` places the delivery and obstacles. `BellCarriageClyde` orients a private mesh, weights it to seven transforms and animates its breathing, ears, neck and tail. `BellCarriageHarness` fits the tack. `BellCarriageCart` constructs the wooden cart. | The source Clydesdale has no clips. Keep the hooves planted during the idle cycle. Hauling, wheel roll and riding remain separate work. |
| Build | `BellBakeAssets` persists transient meshes and materials, creates missing lightmap UVs and copies eligible textures for streaming. `BellBake` saves and reopens the scene to validate the data. | Keep generated assets under the ignored `Assets/BellBakeGenerated` directory and avoid changing shared texture importers. |
| Measurement | `BellPerformance` drives warmup and measurement through `BellPerformanceRoute`. `BellPerformanceReport` writes frame samples and landmark observations. | Compare a single feature at a time on the same street and separate setup time from traversal. |

For automated tests, launch the generated Windows executable with `-batchmode -force-d3d11 -bellBenchmark -bellOffscreen -bellReport <fresh-folder>`. The offscreen camera draws to a 1920 × 1080 render texture. A one-pixel readback synchronizes each frame. The additional full-frame PNG capture occurs before the warmup route. The readback changes CPU/GPU overlap and excludes normal display presentation. Report offscreen timing separately from focused window measurements.

Use `-bellLod0`, `-bellNoOcclusion`, `-bellNoStreaming` or `-bellNoInstancing` separately. Rebuild with `-bellRealtime` for the lighting comparison. Keep the same target and quality tier. Avoid concurrent Editor or player workloads while measuring. The current static occlusion APIs carry deprecation warnings in Unity 6000.7. Revisit the visibility path before upgrading Unity.

## Web investigation

**Status** The developer reported that the local Unity Web station prototype works and proceeded with the exhibition hall hub. The first neighborhood uses authored interaction topics and a server-owned case session. Public hosting and the AI provider remain open. See the [game concept](GAME_DESIGN.md) and [submission constraints](HACKATHON.md#4-submission-requirements).

## Engine recommendation

**Recommended candidate** Unity 6.7 LTS, C# gameplay scripts, the Universal Render Pipeline (URP), and a Web build targeting WebGL 2. Unity released 6.7 LTS on 9 December 2026. Its Web target supports 64-bit desktop browsers with WebGL 2 and WebAssembly. Unity documents URP support on WebGL. Select an available maintained 6.7 patch for the authorized feasibility test and record the exact version if adopted. [Unity 6.7 LTS release] · [Unity Web browser compatibility] · [Unity render pipeline comparison]

**Project fit on 20 December 2026.** The team has about six weeks until the official cutoff and targets 28 January for release readiness. C# experience transfers to gameplay and a potential ASP.NET Core service. Unity's scene, input and UI workflows suit the small 3D neighborhood, inspectable clues, character routines, conversation panel and notebook in the revised case. Prioritize a direct browser link so judges can start a free session without a separate download or account. The official rule is a link to a playable build, free for judges. Browser delivery is the project's proposed choice. [Project milestones](PLAN.md#milestones) · [Official dates](HACKATHON.md#5-official-dates) · [Submission rules](HACKATHON.md#4-submission-requirements) · [Unity gameplay programming]

| Option | C# fit | Judge delivery | Assessment for the remaining time |
| --- | --- | --- | --- |
| **Unity 6.7 LTS + C#** | Gameplay stays in C#. Browser-side .NET APIs have platform limits. | Supported Web build for compatible desktop browsers. [Unity Web browser compatibility] · [Unity Web technical limitations] | Best fit for both priorities. Verify download size, frame rate, keyboard input during dialogue and hosted build headers early. |
| **Godot 4.8 + C#** | Official .NET editor and C# support on desktop. | A desktop download is the practical route. Godot 4.8's official Web exporter does not support C# projects. [Godot C# documentation] · [Godot Web export] | Good C# desktop option if judging devices and download access are confirmed. |
| **Godot 4.8 + GDScript** | GDScript for the client. An ASP.NET Core backend can still use C#. | Supported Web export with the Compatibility renderer, WebGL 2 and WebAssembly. Single-threaded export simplifies hosting. [Godot Web export] | Primary browser-first fallback if Unity's build misses the feasibility checks and the team accepts a different client language. |
| **Babylon.js + TypeScript** | JavaScript or TypeScript in the client. The service can still use C#. | Browser-native 3D with a normal web deployment. [Babylon.js documentation] · [Babylon.js hosting guide] | Viable if the team can work quickly in TypeScript. The project would need to assemble the neighborhood authoring and interaction workflows it needs. |
| **Stride 4.4 + C#** | C# and .NET are central to the engine. | Official build targets include desktop platforms. The published target list does not include Web. [Stride platforms] · [Stride 4.4 release notes] | Worth considering for a desktop-first .NET project. A download adds a step for judges in the current plan. |
| **Unreal Engine 5.9** | The documented Web route needs a C++ project. A Blueprint project needs a C++ class for Web packaging. | Epic offers an experimental WebAssembly/WebGPU target. Native builds are another delivery option. [Unreal 5.9 release notes] · [Unreal Web packaging] | Higher toolchain and compatibility risk for this deadline and the team's C# preference. |

### Proposed browser delivery

- Serve the release build directly over HTTPS and verify the host's WebAssembly MIME type and compression headers against Unity's deployment instructions. Use a small 3D scene, modest textures and restrained lighting effects. Confirm the team's Unity Personal eligibility under the Editor terms before use. [Unity Web deployment] · [Unity Editor terms]
- For the hosted AI prototype, keep the authored solution, session state and provider credentials in the proposed ASP.NET Core service. Use asynchronous JSON requests from Unity through `UnityWebRequest`. Prefer serving the build and API from the same origin. If hosted separately, configure the API to allow the exact game origin. Use authored answers when the model is unavailable, with case-critical facts still governed by the game rules. [Unity Web networking] · [First case design](GAME_DESIGN.md#first-case-draft)

### Feasibility test before adopting the engine

1. After installation is authorized, build one station room, one walkable passage, one inspectable clue and one dialogue panel. Use placeholder art and an authored response returned over HTTP from a small test endpoint.
2. Launch the hosted HTTPS build with an empty cache on a second computer using Chrome or Edge, and try one additional desktop browser. Check whether a judge can enter directly, move, inspect the clue, type into dialogue, leave dialogue and resume movement. Verify the HTTPS build can exchange JSON with the API and complete the interaction when the model is unavailable.
3. Record compressed download size, time to the first controllable frame and frame rate while walking on the test laptop. Use 30 FPS as the provisional minimum during the basic scene test. Repeat the measurements with the complete neighborhood before release and track cold-load performance as content grows.
4. Time-box the feasibility test to two focused sessions. Prefer the Godot 4.8 + GDScript Web fallback if a blocker prevents a playable browser build within this time box. Revisit the desktop download route if judge access and the target OS are confirmed. Record the outcome before starting production scenes.

### Station prototype

The Unity project lives under [game](../game). The blockout contains a station exhibit room, a walkable passage, the yellow Spill 07 tag and the caretaker's dialogue panel. It uses primitive geometry and a stationary camera to keep the trial focused on movement, inspection, browser text input and the request/response loop. The preview host uses local authored replies.

1. Open `game` with Unity `6000.7.1f1`. Use **Detective City → Open Station Prototype** to prepare the scene and open it for Play Mode. Use **Detective City → Build Station Web** to export to `game/Builds/Web`. The same Web build is available through the batch method `DetectiveCity.StationPrototypeBuild.BuildWeb`.
2. From the workspace root, run `dotnet run --project game/Preview/DetectiveCity.Preview.csproj` with the .NET 10 SDK and open `http://localhost:5180/`. The preview host serves the Web build and dialogue endpoint from the same origin. The local HTTP preview is separate from the eventual public HTTPS deployment.
3. Move with WASD or the arrow keys. Approach the yellow tag and press **E** to read it. Close it, walk through the passage and press **E** next to the caretaker. Type a question, press **Enter** or **Ask**, then close the panel and resume movement. Run the host with the additional arguments `-- --simulate-dialogue-failure true` to exercise the authored fallback in the player.

The station code gives each responsibility a clear owner. `StationPrototype` handles movement and interaction state, `StationLayout` creates the blockout, `StationPanelView` draws the clue and dialogue panels, and `StationDialogue` sends and cancels requests. The local preview host serves the Web player and authored HTTP replies.

Unity CLI **1.0.1** is installed locally and reported an active sign-in. On Windows, if `unity` is unavailable on the command line, check `%LOCALAPPDATA%\Unity\bin\unity.exe`. The station's existing export command runs directly in the Editor.

### Feasibility results

| Check on 21 December 2026 | Observed result |
| --- | --- |
| Unity installation | Verified Unity Technologies signatures for the Windows installers. Confirmed Editor `6000.7.1f1` and its `WebGLSupport` module at the install location. Unity Hub 4.0.3 is installed. [Unity 6000.7.1f1 release notes] |
| Prototype source | Added the generated station scene workflow, character movement, an inspectable clue, keyboard-driven dialogue and an authored fallback. Both Unity scripts passed a C# syntax check. Unity import and execution still need verification. |
| Preview API | Built with the installed .NET 10 SDK with zero warnings or errors. A valid question returned HTTP 200 with the expected authored reply. A blank question returned 400 and a forced outage returned 503. |
| Web export | The first batch run stopped at license activation. After sign-in, Unity compiled and exported the station successfully with exit code 0 and reported a 30,934,858-byte build. [Unity license activation] |
| HTTP delivery | The local preview returned HTTP 200 for the player page and all four build assets. `Web.wasm` (23,976,364 bytes) is served as `application/wasm`. This size is the build output before transfer compression. The caretaker endpoint returned its authored clue lead for a valid question and returned 400 for a blank one. |
| Browser play and performance | The browser tool failed before opening the local page on the playthrough attempt and the retry. Player movement, inspection, typing, closing dialogue, fallback in the player, cold-load time and frame rate remain open. Use the [README checklist](../README.md#station-playthrough-checklist) to distinguish these checks from HTTP delivery. |
| Independent code review | A different model reviewed the source and checked the fixes. The station runtime now has four focused classes. Closing dialogue or disabling the component stops its coroutine and cancels the HTTP request. The preview API checks still return the expected 200, 400 and 503 statuses. |

The developer subsequently confirmed that the station works in their browser. This is a user-reported playthrough. Frame rate and cold-load transfer measurements remain open.

## First neighborhood prototype

- The Unity scene shares the station's blockout primitives and player controls. The layout creates the exhibition hub, two walkable passages and interaction points. The view draws navigation signs, authored witness topics, the notebook and the deduction screen.
- The preview host serves the neighborhood Web build on port 5181 when started with `--neighborhood true`. The separate build directory keeps the earlier station demo available on port 5180. [Run instructions](../README.md#neighborhood-case)
- The watch case service validates each authored interaction and submission. It keeps each player's notebook and solved state in a separate in-memory session. Repeating an interaction awards each evidence card once. Restart clears only the active session.
- HTTP checks exercised both complete proof routes, an office-first partial route, an unsupported interaction, an incorrect deduction, duplicate evidence prevention, session isolation and restart. The original station dialogue endpoint also responded as expected.
- Independent source review found mismatched preview configuration, missing projected navigation labels and stale client state after replacing an expired session. The fixes use a consistent preview port, scene signs and an initial/replacement session reset. Follow-up source review confirmed all three changes.
- Unity exported the neighborhood successfully. The local player page and all four assets returned HTTP 200, including the 24,039,264-byte WebAssembly file with the correct media type. The same local host opened a new case session. Browser automation failed at startup, so the new layout, player controls and panel rendering still need an interactive walkthrough.

[Unity 6.7 LTS release]: https://unity.com/blog/unity-6.7-lts-is-now-available
[Unity 6000.7.1f1 release notes]: https://unity.com/releases/editor/whats-new/6000.7.1f1
[Unity license activation]: https://docs.unity.com/en-us/hub/manage-license
[Unity Web browser compatibility]: https://docs.unity.com/en-us/engine/6000.7/manual/platform-specific/webgl/intro/browsercompatibility
[Unity Web technical limitations]: https://docs.unity.com/en-us/engine/6000.7/manual/platform-specific/webgl/intro/technical-overview
[Unity render pipeline comparison]: https://docs.unity.com/en-us/engine/6000.7/manual/render-pipelines/choose-a-render-pipeline/feature-comparison
[Unity gameplay programming]: https://docs.unity.com/en-us/engine/6000.7/manual/scripting
[Unity Web deployment]: https://docs.unity.com/en-us/engine/6000.7/manual/platform-specific/webgl/building-distribution/deploying
[Unity Web networking]: https://docs.unity.com/en-us/engine/6000.7/manual/platform-specific/webgl/develop/networking
[Unity Editor terms]: https://unity.com/legal/editor-terms-of-service/software
[Godot C# documentation]: https://docs.godotengine.org/en/4.8/tutorials/scripting/c_sharp/index.html
[Godot Web export]: https://docs.godotengine.org/en/4.8/tutorials/export/exporting_for_web.html
[Babylon.js documentation]: https://doc.babylonjs.com/journey/learningTheDocs/
[Babylon.js hosting guide]: https://doc.babylonjs.com/journey/theFirstStep
[Stride platforms]: https://doc.stride3d.net/latest/en/manual/platforms/
[Stride 4.4 release notes]: https://doc.stride3d.net/en/release-notes/4.4.html
[Unreal 5.9 release notes]: https://dev.epicgames.com/documentation/unreal-engine/unreal-engine-5-9-release-notes?application_version=5.9
[Unreal Web packaging]: https://dev.epicgames.com/documentation/unreal-engine/packaging-your-project-for-webassembly

## Proposed first playable architecture

| Concern | Proposed responsibility |
| --- | --- |
| Game client | The recommended Unity/C# client renders the neighborhood and characters and handles movement, interaction prompts, conversations, the notebook and the deduction screen. |
| Investigation rules | Own the fixed timeline and evidence, validate player actions, apply changes to the current session and determine the case result. Start with one case that can run using authored dialogue. |
| Game service | Evaluate ASP.NET Core based on the preference for C# and .NET. For a public build with hosted AI, keep provider credentials, private character knowledge and authoritative session state in the server process. |
| Dialogue | Receive the player's message and a limited view of one character's known facts and relevant history. Return text and, where applicable, a proposed clue. The rules verify clue availability and validate session changes. Authored replies preserve the path through the case when AI is unavailable. |
| Case and session storage | Keep the authored case in versioned data files. Start with one isolated, resettable session per player in memory. Revisit durable storage if saves, restart recovery or multiple server instances become required. |

For the first integration, check response time, invalid model output, duplicate actions and simultaneous play from two independent sessions. See the [implementation sequence](PLAN.md#implementation-sequence).

## Topics for the architecture review

| Topic | What to document when selected |
| --- | --- |
| Stack and target | Game requirements, team familiarity, licensing, packaging and how judges will launch the build. |
| Game systems | Responsibility for input, game state, rules, rendering and audio as the concept calls for them. |
| Content pipeline | Asset sources, import workflow, AI contributions, reproducibility and attribution. |
| Runtime AI | Verify the benefit in free-text questioning, agree character context and clue validation, set request limits, and exercise failure behavior. |
| Delivery | Build and run instructions, public playable URL, configuration and release verification. |
| Verification | Playthrough checks, controls, stability, performance targets and judging access. |

Record architecture decisions and their rationale in [DECISIONS.md](DECISIONS.md).

## Station Street rendering test

DC-002 retains URP 17.7 and adds Unity's built-in image conversion module for PNG capture. The scene stores references to FBX models, URP materials and an HDR sky. `StreetScene` assembles it at runtime. `StreetDistrict` places façades, pavement and obstacles. `StreetCafe` builds the entrance and seating. `StreetWalker` separates keyboard/mouse input from camera-relative movement. `StreetGait` skins the detective's lower body and drives it by distance travelled. `StreetSatchel` fits the bag to the pelvis. The ASP.NET Core host and Web investigation are independent of this scene.

The measured build used Unity 6000.7.1f1 for Windows x86-64, Direct3D 11 and the local NVIDIA GeForce GTX 1050 with 4 GiB. Each row represents one final run. NVIDIA memory figures are adapter-wide samples, including the desktop and other applications.

| Render target | Frames | Mean FPS | Mean ms | P95 ms | P99 ms | GPU memory before / sampled peak |
|---|---:|---:|---:|---:|---:|---:|
| 1280 × 720 | 1,245 | 150.85 | 6.63 | 8.08 | 9.22 | 855 / 1,005 MiB |
| 1920 × 1080 | 1,173 | 141.99 | 7.04 | 8.32 | 10.26 | 848 / 1,025 MiB |

Run the built player with `-batchmode -force-d3d11 -street-test` for 720p and add `-full-hd` for 1080p. The test explicitly renders the camera into the selected target and synchronizes by reading one pixel each frame. It excludes 90 warm-up frames and full-image exports. The approximately 8.25-second timed route walks 10 m and turns 90 degrees toward the café. A subsequent untimed walk ended inside at (5.96, 0.02, 0.99) in both runs. Check the player log for `STREET frames`, `STREET cafe entry` and exit code 0. Inspect the distinct arrival and turn PNGs under `Builds/Street/Measurements`. Earlier attempts without explicit camera rendering produced identical images and were discarded.

These are offscreen rendering measurements. They exclude display presentation, interactive UI, moving traffic and live dialogue. They do not establish sustained performance for an expanded city, the Web player or the Unity Editor. Use **H** during interactive play to check the actual Game view.

## DC-003 character, lighting and mouse orbit

The Station Street lead uses the [Grab3D rig and clips](StreetAssets.md). Unity's built-in animation module supplies generic clip sampling. `StreetGait` keeps an active Animator, blends full-body clips by actual distance travelled and uses opposing walk poses to stand still. The controller owns translation. The satchel follows the shoulder and hips. `StreetFootContact` projects a soft shadow under each shoe. A directional light provides warm low-angle sunlight, with cooler ambient fill. The investigator shader changes the garment palette within URP.

`StreetMouseLook` captures on one click, drops the initial recenter sample and filters mouse displacement with a 35 ms time constant. Escape, focus loss, pause or disable release the cursor and clear pending input. The same simulated 90° horizontal and −14° vertical motion settled to those angles at 30, 60, 120 and 144 Hz in the Editor. Physical mouse feel, Alt-Tab and refocus still need an interactive check.

The [motion study](StationStreet-Motion.mp4) contains 300 frames at 30 fps from the Unity Editor. The scripted route applies filtered synthetic mouse input and samples the rig at each step. The mesh is baked per frame for capture during a single Editor tick. The video shows the animation and camera direction. It is independent of the real-time Windows measurements.

### Final Windows player results

An early build moved a static pose because generic clip sampling needed an active Animator outside the Editor. Those timings were rejected. The updated check requires the foot separation along the forward axis to alternate in both directions, return near neutral, and produce a walking capture during café entry. It logged +0.011 m at rest, −0.703 to +0.715 m during movement and +0.011 m after stopping at both resolutions. The standalone captures show different standing and walking poses. Both tests exited successfully after entering the café.

| Offscreen resolution | Frames | Mean FPS | Mean ms | P95 ms | P99 ms | GPU memory before / sampled peak |
|---|---:|---:|---:|---:|---:|---:|
| 1280 × 720 | 485 | 58.74 | 17.02 | 19.33 | 20.95 | 775 / 946 MiB |
| 1920 × 1080 | 464 | 56.17 | 17.80 | 21.03 | 24.27 | 768 / 962 MiB |

The same offscreen route and GTX 1050 were used as in DC-002. These results are lower than DC-002. The change in frame time between resolutions alone cannot identify the bottleneck. Profile animation sampling, skinning, shadow passes and geometry before increasing street density. VRAM is measured across the entire adapter. The interactive Editor and Web player were not benchmarked.

## Old town movement and performance · DC-004

The playable area remains unchanged. The earlier [motion study](StationStreet-Motion.mp4) and the [old town capture](StationStreet-OldTown.mp4) use a 30 fps scripted Unity Editor camera. The new clip samples the final poses in an isolated Unity copy. Windows measurements come from the original project.

### Why frame time increased

A fresh run of the unmodified DC-003 Windows executable reached 50.99 FPS at 1080p. To isolate causes, a temporary probe in the copy held the opening camera still. It used a 1920 × 1080 render target, Direct3D 11, a synchronous one-pixel readback, and 100-frame phases with 12 settling frames excluded. The test changed the player deformation settings between builds. Each subsequent row disables one additional component in the same build.

| Opening view | Original deformation, ms | GPU deformation, ms |
| --- | ---: | ---: |
| Animated lead visible | 18.47 | 7.17 |
| Pause gait script | 18.31 | 7.30 |
| Also hide skinned renderer | 6.98 | 6.28 |
| Also disable player | 6.39 | 6.13 |
| Also disable sun shadows | 5.26 | 4.79 |

The visible 167,882-vertex skinned mesh accounted for most of the regression under the previous settings. Pausing pose sampling alone changed little. The GPU setting recovered 11.30 ms in the matched opening view without removing geometry. These measurements include synchronization and cannot separate computation from driver stalls. In the main project both gpuSkinning and meshDeformation were set to 1. This project-wide change has been exercised in the Windows street study. The separate Web case still needs a fresh build and regression test.

### Final Windows route on the GTX 1050

| Target | Timed frames | Mean FPS | Mean ms | P95 ms | P99 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1920 × 1080 | 1,433 | 173.73 | 5.76 | 7.15 | 8.87 |
| 1280 × 720 | 1,697 | 205.75 | 4.86 | 6.00 | 6.92 |

One run per resolution using the DC-002 route above. Each reached z = 0.99, entered the café at x = 5.96 or 5.97, and exited with code 0. Both recorded ankle width 0.201 m and wrist width 0.493 m at rest, versus 0.392 m and 0.709 m before. Forward foot separation ranged from −0.703 to +0.715 m and settled to 0.011 m. The new stance check fails on a wide or collapsed pose. The route includes the updated camera, static batching and revised geometry, so the full speedup cannot be assigned to a single change.

### Code responsibilities and remaining checks

- StreetPosture.Relax rotates each arm and thigh after sampling, compensates shoe rotation and reduces toe flare. StreetGait.Pose advances the walk and run cycles over 1.56 and 2.42 m respectively. StreetSatchel.Follow keeps the smaller bag closer to the torso.
- StreetWalker.Advance ramps manual velocity. FollowTravel damps facing, caps follow lag at 28 cm and eases the camera back 24 cm when running. PlaceCamera sweeps the complete offset against obstacles. StreetMouseLook.Filter retained the full scripted 90° yaw and −14° pitch input at 30, 60, 120 and 144 Hz. The timed route drives Step directly. Manual acceleration, abrupt reversals, mouse capture and focus recovery still require hands-on testing.
- StreetDistrict positions the retained landmarks and stone roadway. StreetHeritage assembles the workshops, shutters, arches and iron balconies. StreetShopSigns and StreetLettering render occluded signage. StreetCars adds paint variation, plates and chassis shading. StreetBatches combines compatible cubes and cylinders by material and street section at startup while retaining collisions.
- BAND QA reviewed the source and follow-up with GPT-6.1-Terra. Inspect foot sliding, satchel clipping, label legibility and performance in interactive play before expanding the map.

## Interwar street and hand pose · DC-005

StreetPosture calls StreetHand.Settle after the current animation sample. Each arm distributes inward rotation across the forearm and wrist. Bend sets an absolute local flexion angle on three joints of each finger and the middle joint of each thumb. The index curls less than the little finger. Running adds grip. The investigator shader mutes denim and reduces garment highlights.

StreetDistrict preserves the café route. StreetHeritage and StreetGallery mount stone arches and projecting painted galleries. StreetQuarter constructs the opposite row, overhead lamps, gates and bell tower. StreetCars assembles stationary saloons and coupes using panels, rings and rods generated by StreetCoachwork. Each vehicle has a separate barrier. StreetScene owns generated paint and mesh resources and releases them on teardown.

An isolated Editor probe compared forearm and hand local rotations, including finger joints, at 60 Hz. The maximum reported deviation was 0.0000° after 1,800 idle samples and at matching stride phases across 35 walking and 35 running cycles. Facing rotated by 2° per simulated step. The pose returned to its starting rotations after stopping. This checks accumulation on this rig and these clips. It does not rule out clipping. The [clip](StationStreet-Harbour.mp4) uses 300 scripted Editor frames in 10 seconds. The portrait and vehicle views use inspection cameras.

The original Windows project exported successfully. Both scripted offscreen routes on the GTX 1050 passed the stance, alternating stride, return-to-rest and café checks. Each ended inside at (5.96, 0.02, 0.99). The independent BAND reviewer, GPT-6.1-Terra, passed the initial and follow-up source reviews.

| Target | Timed frames | Mean FPS | Mean ms | P95 ms | P99 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1920 × 1080 | 1,475 | 178.69 | 5.60 | 6.57 | 7.24 |
| 1280 × 720 | 1,725 | 209.23 | 4.78 | 6.58 | 9.53 |

## Weathered harbour · DC-006

The camera selects HarbourRenderer in slot 1 of StationURP. Slot 0 remains the default. Soft-shadow support is enabled in the shared pipeline. The street renderer runs downsampled screen-space ambient occlusion, high-quality SMAA, neutral tone mapping and subtle colour correction. StreetPhotography registers its runtime profile and components with StreetScene for cleanup. The two main-lighting and post-processing changes should be rechecked if changing renderers or targets.

StreetBuild links the 12 [texture maps](StreetAssets.md#photographic-materials--dc-006) directly in the scene. StreetMasonry binds colour, normal and ARM data for the road, pavement, walls and plaster. HarbourMasonry uses world-space projections and varies surface response near the ground. HarbourPaint adds wear and dust. HarbourGlass uses the existing panorama for approximate reflections. StreetCabin replaces opaque panels with an open interior. StreetCoachwork now supports tilted steering rings.

BAND Unity authored PeriodCabin, which generates shared frame, visor and wiper geometry. BAND Technical Art authored StreetAge, which generates a cask, crates, a wall ring and three gutter grates. Integration fits these to both vehicle lengths, places the shop delivery against the pier and assigns generated resources to the scene. The independent BAND reviewer identified a profile lifetime risk and passed the cleanup and final fit changes.

### Windows performance

Same offscreen GTX 1050 route and readback protocol. One final run per target. The extra geometry, textures, shadow filtering, ambient occlusion and post processing add cost together. No per-effect timings were collected.

| Target | Timed frames | Mean FPS | Mean ms | P95 ms | P99 ms |
| --- | ---: | ---: | ---: | ---: | ---: |
| 1920 × 1080 | 779 | 94.36 | 10.60 | 12.86 | 15.18 |
| 1280 × 720 | 1,043 | 126.41 | 7.91 | 9.37 | 10.95 |

Both passed stance, stride, stopping and café entry. An isolated Editor test loaded the street twice, switching to Station and Neighborhood respectively. All four camera renders succeeded and the previous street profile was released on both exits. The existing UnityEditor.Search.SearchDatabase startup exception still appeared. This was a rendering and lifetime check, not a browser or complete gameplay test. The [motion clip](StationStreet-Weathered.mp4) has 300 scripted Unity Editor frames at 30 fps. The [Windows capture](StationStreet-Player.png) is from the tested player.

## Clockmaker Street · DC-007

On 22 December 2026 the team added a separate navigation study for [The Last Bell](Edinburgh/README.md). Unity 6000.7.1f1 opens an unsaved scene from **Detective City → Play Clockmaker Street**. The original harbour scene and the Web investigation are separate entry points.

| Source | Responsibility |
| --- | --- |
| `BellStudy.cs` | Load the existing detective, clips, four materials and nine texture maps. Prepare the scene and exercise the route. |
| `BellStreet.cs` | Own the player, camera, dawn sky, fog and generated assets. Capture and restore the previous lighting when the study is removed. |
| `StreetGait.cs` | Accept a material lookup so the two streets can share the same rig. Sample distance travelled for the scripted walk. |
| `BellBlock.cs` | Place the incline, kerbs, bookshop, clock tower, gate and side routes. |
| `BellGeometry.cs` | Group geometry by material and street section. Keep collision independent and distance-cull fine window bars. |
| `BellShop.cs` | Assemble the closed shop, case ticket, projecting dial, window displays, gaslight and trim. |
| `BellWalk.cs` | Sample skinning, move the camera, encode the optional walk and release temporary capture resources. |

### Reproduce the route

Close the Editor for the copy under test. Run from the repository root using a licensed Windows session with graphics enabled. Omit `-bellWalk` for stills only. Use a fresh log and check the exit code before trusting existing output files.

```powershell
$project = (Resolve-Path game).Path
$editor = 'C:\Program Files\Unity\Hub\Editor\6000.7.1f1\Editor\Unity.exe'
$log = Join-Path $project 'Logs\BellStreet.log'
& $editor -batchmode -quit -force-d3d11 -projectPath $project -executeMethod DetectiveCity.BellStudy.Capture -bellWalk -logFile $log | Out-Host
if ($LASTEXITCODE -ne 0) { throw 'Review the Unity log' }
Select-String -Path $log -Pattern '^BELL'
```

### What the test established

A separate copy of Assets, Packages and ProjectSettings ran in the Unity Editor on the NVIDIA GeForce GTX 1050, Direct3D 11, Ultra quality, 1920 × 1080. The tower sightline check passed. The scripted character crossed the kerb, reached the right-hand shop, climbed to z = 12 m, returned to spawn and reached the left and right study boundaries. Exit code was zero. The [street](Edinburgh/BellStreet.png) and [window](Edinburgh/BellShop.png) are direct captures. The [nine-second walk](Edinburgh/BellWalk.mp4) uses 270 scripted frames at 30 fps. The encoding rate does not measure interactive performance.

| Check | Evidence in this study |
| --- | --- |
| LOD | Eight groups, bias 2, 3,564 fine triangles eligible for distance culling. Actual savings and popping still need a comparison. |
| Occlusion Culling | Visibility data and hidden draw reduction remain unverified. |
| Baked Lighting | Zero loaded lightmaps. The study currently constructs geometry when it starts. An authored static scene is needed for the planned bake. |
| Texture Streaming | Disabled in the test. Zero of nine scan maps were marked for streaming. |
| GPU Instancing | The generator grouped 2,243 street pieces into 55 spatial batches. This counts generated mesh groups. It does not establish instanced draws or draw calls. |

No Windows player benchmark or browser run was conducted for DC-007. The 60 FPS goal and 45 FPS floor remain unverified. The test does not simulate physical mouse input. Use the single-scene entry only. Removing the study while its scene remains loaded but inactive can leave the saved lighting unrestored on return. The street still uses temporary character art and simplified façades. The market, the full alleys, horse, residents and investigation are outside the navigation test.

The final Editor run sampled a peak of 893 MiB of adapter-wide memory via NVIDIA telemetry at roughly one-second intervals. This includes other processes and can miss brief peaks. NVIDIA reported 4096 MiB total and Unity exposed 4021 MiB. The single-scene source passed independent BAND review by GPT-6.1-Terra after assembly by GPT-6.3-Astra. The test used an isolated project copy and verified identical source and metadata for all changed Unity files.

DC-007 also entered Play Mode in the original project on the GTX 1050. The Editor log reported the existing UnityEditor.Search.SearchDatabase index exception after the street was created. The isolated batch capture exited successfully. Manual control and camera feel still need a playtest.
