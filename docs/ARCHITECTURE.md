# Architecture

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
