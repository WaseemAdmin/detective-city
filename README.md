# Detective City

[DC032 workshop advisor review](docs/DC032/README.md) compares Andrew Sutherland's rebuilt floor, materials and inventory with DC031. The reopened Unreal route passed entry, MUIR watch inspection and the return to the street. Independent visual scores remain below the 7/10 target. Review the playable workshop and the Windows packaging findings before the next production decision.

[DC031 living street review](docs/DC031/README.md) examines a parked freight team, resident activity and spatial rain in the existing Unreal neighborhood. Review the playable benchmark and its remaining cast and animation gaps before deciding on wider production.

[DC030 character review](docs/DC030/README.md) compares Daniel Muir's fitted wardrobe, calibrated foot contact and camera framing in the retained DC029 street. Both instrumented routes passed. The independent character scores remain below the 7/10 goal. The playable study is ready for director review.

[DC029 lighting review](docs/DC029/README.md) shows the reopened Unreal street, practical lighting, wet paving and matched cameras. The corrected third-person view averaged 47.75 fps across 400 settled frames. Independent visual scores vary and the 6.5 target remains open. Next, inspect the playable study before deciding on further work.

[DC028 environment review](docs/DC028/README.md) compares the isolated Unreal street with DC027 and reference C. The route and watch test passed. The visual target remains open. Director review precedes any wider reconstruction.

[Open the Phase 0 advisor review](docs/Phase-00/README.md) for the DC027 gameplay video, comparison gallery, visual scores, technical evidence, Shadow specifications and proposed next decision.

The [production roadmap](docs/AAA_PRODUCTION_ROADMAP.md) defines the visual review process. Phase 0 reopened local DC027 at 1920 × 1080. Muir's foot contact and framing remain open for a separate character milestone.

## DC-026 · Clockmaker Street in the rain

The [street comparison](tools/DC026/README.md) uses the warmed DC025 view and [C](docs/Edinburgh/C.png) to judge the same 10 × 15 m neighborhood at player height. The approved pass focuses on stonework, the view through the arch, drainage, shop lighting and weather. DC025 remains the verified movement baseline while the isolated build is tested.

The verified launch target is now [ClockSutherlandPassage](tools/DC026/Art/README.md). The corrected street leaves the workshop floor clear and passes the two-way route test. Material review is still open. Next, inspect the wet road and shadows in motion before expanding the neighborhood.

## DC-025 · Walk into Andrew Sutherland’s workshop

Hold either Shift key with W, W+A or W+D to run. Release Shift to walk. The native controller test measured 3.20 m/s running and 1.42 m/s walking forward. A simulated 180° mouse reversal preserved the braking direction. Camera recovery after the cart was smoother on the recorded route. The owner prioritizes visual review against C before further investigation mechanics.

The [1890 neighborhood preview](tools/DC025/Art/README.md) connects the street and workshop through an open doorway in one Unreal level. Walk uphill, turn right before the horse and enter. Turn left inside, then face the window to inspect the watch between the stools with F. Press F again and walk back outside. R recenters the camera in place. Tab has no action.

The [controller test](tools/DC025/Movement/README.md) recorded 2,068 samples over 34.92 m on Shadow. Muir stopped against each jamb, crossed the threshold in both directions and stayed visible through the folded doors. The test covered straight crossings. Oblique views, foot contact and full visual parity with C remain open.

**1890 controls.** WASD moves relative to the camera. A and D turn Muir's body into the walk while the camera stays independent. Use the mouse to look around and + or − to adjust sensitivity. The simulated controls test on Shadow verified camera response, body movement, rapid reversals and reset behavior.

**DC-024 playable preview.** [Launch and controls](docs/Edinburgh/DC024/README.md) · [Production plan](docs/GAME_DESIGN.md#playable-milestones). The corrected 1890 build passed simulated walking, turning, two obstacle stops, workshop camera limits and watch inspection with movement resuming. Desktop opened the interactive preview on Shadow. Tab switches locations. The next proposed milestone connects the neighborhood route. The 1880 cinematic is deferred.

Detective City is an original 3D investigation game for Starfield Labs' Ultimate AI Game Hackathon. Explore a neighborhood, inspect evidence, question characters and explain what happened. [Hackathon brief](docs/HACKATHON.md) · [Game design and case spoilers](docs/GAME_DESIGN.md)

**Unreal Engine 5.9 is the sole engine for new development.** The [engine decision](docs/DECISIONS.md) preserves the existing Unity investigation, street studies and comparison evidence. The playable watch case still uses authored replies. Free-form dialogue remains a future feature.

## The Last Bell · Story continuity

**Detective Daniel Muir** is the protagonist of *The Last Bell*, set in fictional Edinburgh in 1890. The [DC-013 portrait](docs/Edinburgh/DC013/after-BellFace.png) records his earlier appearance. His editable Unreal asset remains `/Game/Characters/Daniel`.

The owner’s goal is a **nine-hour story**. The [approved outline](docs/DECISIONS.md#the-last-bell-story-record) covers a prologue, seven chapters and an epilogue. The current playable slices cover only part of that story. Character and street studies provide visual evidence only. Campaign playtime remains unmeasured.

## Detective Daniel Muir · Edinburgh 1890 · DC-023

The [UE Optimized High assembly](docs/Edinburgh/DC023/README.md#local-assembly-and-reopened-body) of Daniel reopened in the isolated UE 5.9 editor on Entry with DX12 and SM6. The spawned blueprint had a body, face and five bound grooms. All 20 checked body landmarks matched the exported reference within 0.000001 cm. The original Creator package remained unchanged.

The [corrected outfit](docs/Edinburgh/DC023/README.md#corrected-unreal-views) reopened in `/Game/DanielStreetFit` and `/Game/DanielStudioFit`. **The idle correction passed independent review. Final character acceptance remains blocked.** In five matched 1080p views, the shirt no longer shows through the waistcoat, the strap follows the shoulder and the boots appear planted. A dark triangular gap remains at the underarm, the shirt looks stiff and a thin white edge shows at the rear collar. Desktop can inspect the saved maps locally. The first revision and [Rain Court](docs/Edinburgh/DC022/README.md) remain unchanged. No further iteration is scheduled.

## Rain Court · Edinburgh 1890 · DC-022

The [Rain Court study](docs/Edinburgh/DC022/README.md) reopened in Unreal 5.9 DX12 SM6 with the Clockmaker Court camera and street dimensions unchanged. The bookseller’s new bindings, fitted harness and shallow puddles are visible in the [seven inspection frames](docs/Edinburgh/DC022/README.md#reopened-game-views). A [controlled comparison](docs/Edinburgh/DC022/README.md#isolating-the-rain) confirmed that moving rain streaks disappeared when Niagara sprite rendering was disabled.

![Rain Court with the bookstall, delivery cart and illuminated watch window](docs/Edinburgh/DC022/Hero.png)

The [side view](docs/Edinburgh/DC022/Cast.png) exposes the older bright book blocks behind the two men. The figures remain static. The next proposed check is a continuous walk past the stall to assess shelf coverage, foot contact and rain under cover. [Launch and verification](docs/Edinburgh/DC022/README.md#launch-on-shadow)

## Clockmaker Court · Edinburgh 1890 · DC-021

Clockmaker Court keeps the Watch Close camera fixed. In the 10 × 15 m court, wet paving catches the shop light, a brass lantern hangs above the display and weathered stone surrounds the upstairs window.

![Clockmaker Court with wet paving, a lit display on the right and the bell visible above the arch](docs/Edinburgh/DC021/Hero.png)

[Open on Shadow](docs/Edinburgh/DC021/README.md#open-the-map) · [Earlier view](docs/Edinburgh/DC020/Hero.png) · [Ground](docs/Edinburgh/DC021/Ground.png) · [Shop](docs/Edinburgh/DC021/Shop.png) · [Masonry](docs/Edinburgh/DC021/Masonry.png) · [Sources](docs/Edinburgh/DC021/README.md#source-selection) · [Graphics settings](docs/Edinburgh/DC021/README.md#unreal-graphics-application-matrix)

**Verified on Shadow, 24 December 2026.** Unreal Engine 5.9 saved and reopened `/Game/ClockmakerCourt` (`6ed0b7475b18`) in D3D12 SM6. Four native 1920 × 1080 views show the matched composition and three inspection angles. The saved materials reference Poly Haven paving and timber and the owner-supplied Quixel Stone Wall. The [evidence notes](docs/Edinburgh/DC021/README.md#verification) identify the remaining seams and lighting limits.

**Next check** — Inspect the seams and lamp brightness during the live preview. The virtual shadow map queue warning remains open. Frame times and memory use need separate measurement.

## Watch Close · Edinburgh 1890 · DC-020

Daniel stands three metres ahead of the camera. Two workers meet at the foot of the stair, and a cart has stopped beside the watchmaker’s window. Through the gap between Daniel and the horse, the street continues under the bridge.

![Watch Close from behind Daniel, looking uphill across wet paving toward a horse and cart, a lit clock shop and the bell tower](docs/Edinburgh/DC020/Hero.png)

[Open Watch Close on Shadow](docs/Edinburgh/DC020/README.md#open-the-map) · [Earlier viewport frame](docs/Edinburgh/DC020/Preview.png) · [Reference C](docs/Edinburgh/C.png) · [Verification](docs/Edinburgh/DC020/README.md#verification)

**Verified on Shadow, 24 December 2026.** Unreal Engine 5.9 reopened the corrected `/Game/WatchClose` (`22dbf7c6b67b`) in D3D12 SM6. Two 1920 × 1080 captures show clear paving where a default pawn had appeared. This map uses a fixed camera. The original 11-second route remains available in Gaslight Close.

**Next check** — Inspect the right edge of the seal and the left shelving in the live view. A virtual shadow map queue warning remains open. Frame times and memory use need separate measurement.

## Gaslight Close · Edinburgh 1890 · DC-019

Gaslight breaks across the wet stone as the camera approaches the bridge. Smoke rises above the roofline. At the watchmaker’s window, a brass wheel and a small carriage clock sit behind the glass. The route finishes on Daniel’s face.

![Gaslight reflected on the wet road beneath a bell tower, framed by the watchmaker’s shop and the delivery cart](docs/Edinburgh/DC019/Approach.png)

[Open Gaslight Close on Shadow](docs/Edinburgh/DC019/README.md#open-the-map) · [Earlier street view](docs/Edinburgh/DC018/Approach.png) · [Threshold](docs/Edinburgh/DC019/Threshold.png) · [Portrait](docs/Edinburgh/DC019/Portrait.png) · [Later rain and smoke](docs/Edinburgh/DC019/GreyCard.png)

**Verified on Shadow, 24 December 2026.** Unreal Engine 5.9 saved and reopened `/Game/GaslightClose` (`1a2285742606`) in D3D12 SM6. QA verified four 1920 × 1080 captures and preservation of the prior maps. The [evidence and review](docs/Edinburgh/DC019/README.md#review-and-limits) cover the visible changes between samples.

**Next checks** — Watch the complete 11-second loop to assess ripple and smoke motion. Profile the persistent shadow warning, frame times and peak VRAM on the 4 GB target before claiming performance readiness. Independent acceptance remains open on those points.

## Bell Close · Edinburgh 1890 · DC-018

An original Blender bridge frames the wet street. A lantern lights the left stair, and the distant bell stands clear above the stonework. The same 11-second route cuts to the watchmaker’s sealed door and Daniel’s face.

![Bell Close in the rain, looking uphill past a delivery cart to a lit stair and an open stone arch](docs/Edinburgh/DC018/Approach.png)

[Open Bell Close on Shadow](docs/Edinburgh/DC018/README.md#open-the-map) · [Before](docs/Edinburgh/DC017/Approach.png) · [Threshold](docs/Edinburgh/DC018/Threshold.png) · [Portrait](docs/Edinburgh/DC018/Portrait.png) · [Graphics study](docs/Edinburgh/DC018/README.md#renderer-checks)

**Verified on Shadow, 24 December 2026.** Unreal 5.9 reopened `/Game/BellClose` (`7dc7de89e3fb`) in game mode with Direct3D 12 and Shader Model 6. Four 1920 × 1080 captures show the open arch, the red wax S, both eyes and changes in rain at a fixed camera pose. The camera ends its approach 18 m short of the arch.

## Rainy Close · Edinburgh 1890 · DC-017

Rain falls over Clockmaker Street at dusk. The 11-second camera route approaches a delivery cart and a bookseller, then cuts to the sealed watch shop and Daniel’s face.

![A delivery cart and three residents beside wet stone paving, with the distant bell visible through blue-grey mist](docs/Edinburgh/DC017/Approach.png)

[Open Rainy Close on Shadow](docs/Edinburgh/DC017/README.md#open-the-selected-map) · [Threshold](docs/Edinburgh/DC017/Threshold.png) · [Portrait](docs/Edinburgh/DC017/Portrait.png) · [Same street view later in the rain](docs/Edinburgh/DC017/GreyCard.png)

**Verified on Shadow, 24 December 2026.** Unreal Engine 5.9 reopened the selected `/Game/RainyClose` map (`44bc4162d352`) in game mode with Direct3D 12 and Shader Model 6. Four 1920 × 1080 frames show the lifted masonry, broken wet highlights, visible bell, red seal and both eyes. [The comparison](docs/Edinburgh/DC017/README.md) documents the fixed-camera rain check, source credits, review and limitations.

The people and cart remain stationary. The stills leave motion smoothness and runtime performance unverified.

## Old Town · Edinburgh 1890 · DC-016

The Old Town visual pass revisits Clockmaker Street on the same 11-second camera route. Wet stone joints break up the road reflections. A line of tenements leads uphill to a steeple. The camera cuts to the wax seal on Andrew’s door, then to Daniel’s face.

![The wet cobbles and sandstone tenements of Clockmaker Street, looking uphill toward the steeple](docs/Edinburgh/DC016/Final/Approach.png)

[Approach](docs/Edinburgh/DC016/Final/Approach.png) · [Threshold](docs/Edinburgh/DC016/Final/Threshold.png) · [Portrait](docs/Edinburgh/DC016/Final/Portrait.png) · [Launch instructions, source credits and comparison](docs/Edinburgh/DC016/README.md)

**Verified on Shadow, 24 December 2026.** Unreal Engine 5.9 loaded the corrected `/Game/OldTown` map in game mode using Direct3D 12 and Shader Model 6. Three matched 1920 × 1080 captures show the smaller uphill cobbles and a single Daniel. The embossed S and both eyes remain visible. A slight transition remains where the road sections meet.

## Clockmaker Street rendering study · DC-015

The [30 × 30 m study](tools/DC015) uses a 6 m road, 2 m pavements, a 4% grade and a 0.45 m doorway recess. Blender 5.3.1 generated the shared static GLB on Shadow. The 11-second route moves the camera around a stationary Daniel.

The corrected paving appears in the preserved UE 5.9 `StreetPaved` and `MorningLightPaved` maps and the Unity HDRP Player2 build. The team verified eight Unreal and four Unity 1080p captures. The control lost shadow detail, the beauty map added geometry, and the engines sampled different frame events. These results do not establish comparative performance or equivalent exposure.

## Workshop rendering comparison · DC-014

[Comparison kit and verification procedure](tools/DC014/README.md) · [Lighting and transfer limits](tools/DC014/Unreal/Lighting.json)

A separate Unity export captures the shop, Daniel and a wide street view. The Windows reference player reproduced all three shared camera images byte for byte on a GTX 1050. On Shadow, the fresh export passed offline checks. UE 5.9 imported the merged mesh at 100 units per metre. The initial render lost major geometry. Disabling Nanite on this imported mesh restored the figures, horses and clocks in three 1080p captures after a clean import and reopen. Exposure and shading remain unmatched.

## The Last Bell · Edinburgh 1890 · DC-013

![Daniel Muir in the new Clockmaker Street character pass](docs/Edinburgh/DC013/after-BellFace.png)

[Before film](docs/Edinburgh/DC013/before-BellWalk.mp4) · [After film](docs/Edinburgh/DC013/after-BellWalk.mp4) · [Matched stills, capture procedure and Windows results](docs/Edinburgh/DC013/README.md)

Daniel now blinks and glances, his satchel follows his stride and his gloved hands retain the existing finger joints. Watch the apple handoff at 2.5 seconds and the coat in motion at 8 seconds. Both clips are silent 15.5-second Unity Editor captures. Use **Detective City → Play Clockmaker Street** in Unity 6000.7.1f1 for the interactive scene.

The Editor route passed. The Windows build completed the eight-stop offscreen test at 1080p Ultra on the GTX 1050, averaging **86.31 FPS**. One of 3,607 intervals exceeded 22.22 ms. **Next milestone** — Check cloth clearance, hand contact and camera feel in interactive Play.

## Previous street study · DC-012

![Revised Clockmaker Street with wet cobbles, window boxes and warm shop lighting](docs/Edinburgh/DC012/Street.png)

[Before](docs/Edinburgh/Street010.png) · [After](docs/Edinburgh/DC012/Street.png) · [Matched cameras, storefronts and performance reports](docs/Edinburgh/DC012/README.md)

Clockmaker Street now has broken reflections on wet stone, low mist, a furnished fruit stall, a brass fanlight and open pocket watch in the watchmaker's window. Contact shadows follow the moving wheels. The street footprint and case rules are unchanged.

Open `game` in Unity 6000.7.1f1 and choose **Detective City → Play Clockmaker Street**. The Editor checks passed for the shop, incline, return and two street stubs. All 15 before and after camera setups matched. The Windows player completed the eight-stop route on a GTX 1050 at 1080p Ultra. The fresh offscreen comparison averaged **91.35 FPS before and 82.66 FPS after**, with 9 and 24 intervals slower than 45 FPS respectively.

**DC-012 plan** — Review the matched views and check camera motion, input and frame pacing in interactive Play before deciding on further graphics work.

## Previous street study · DC-010

![Clockmaker Street in Unity with the detective, watch shop and horse-drawn delivery cart](docs/Edinburgh/Street010.png)

[Watch the 15.5-second walk and jog](docs/Edinburgh/Walk010.mp4) · [Detective](docs/Edinburgh/Face010.png) · [Hand](docs/Edinburgh/Hand010.png) · [Clydesdale](docs/Edinburgh/Pull010.png) · [Bookshop façade](docs/Edinburgh/Facade010.png) · [Reference comparison](docs/Edinburgh/README.md)

Open `game` in Unity 6000.7.1f1 and choose **Detective City → Play Clockmaker Street**. Click the Game view. Walk with **WASD**, hold **Shift** to jog and move the **mouse** to look around. **H** shows controls, **M** toggles street sound and **Esc** releases the pointer. The delivery begins shortly after Play. Listen for the shoes striking the wet road, then walk uphill toward the sound of the distant street.

The lead has a new textured head, fitted period clothing and articulated hands on the existing skeleton. The walk and run use adapted recordings from the [Open Motion Project by ACCAD/The Ohio State University](https://accad.osu.edu/research/motion-lab/mocap-system-and-data), [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). See [edits and credits](game/Assets/StationStreet/BellLead/Credits.txt). The Editor movie is silent. The interactive scene combines [recorded rain and hoof strikes](docs/Edinburgh/Audio010.md) with synthetic street ambience.

The Clydesdale pulls the cart using a custom leg rig. The Arabian remains reserved for riding. The 44 architectural openings use imported mesh parts. The face has no expression animation, the coat is modeled, the horse gait is procedural and daily routines are scripted. This street is a visual study. The earlier investigation and dialogue prototype remains separate.

The original DC-010 Windows live-lighting pass averaged **100.82 FPS** on the GTX 1050 at 1080p Ultra, with no intervals slower than 45 FPS. The prior grouped pass averaged 81.27 FPS with 26 slow intervals. Both are offscreen measurements. See the [verification record](docs/Edinburgh/Performance010.md), [implementation walkthrough](docs/ARCHITECTURE.md#clockmaker-street--dc-010) and [phase plan](docs/Edinburgh/Plan010.md).

**DC-010 plan after visual review** — Story and world, followed by gameplay design and technical architecture. Keep the current street boundary until the case needs more space.

<details>
<summary>Previous street study · DC-009</summary>

## The Last Bell · Edinburgh 1890 · DC-009

![A detective follows the wet street past the Clydesdale, bookshop and clockmaker](docs/Edinburgh/Street009.png)

[Watch the delivery, walk and jog](docs/Edinburgh/Walk009.mp4) · [Inspect the detective](docs/Edinburgh/Face009.png) · [Visit the fruit stall](docs/Edinburgh/Stall009.png) · [Follow the bend](docs/Edinburgh/Bend009.png) · [Compare with the concepts](docs/Edinburgh/README.md)

The delivery starts shortly after Play. Watch the [Clydesdale pull the freight cart](docs/Edinburgh/Pull009.png), pass the fruit seller and turn toward the [clockmaker's window](docs/Edinburgh/Shop009.png). The hillside now rises in stages and bends toward the bell tower. The detective's coat and satchel respond to movement. Six residents share a base model and perform scripted routines. The [seven-part plan](docs/Edinburgh/Plan009.md) covers this street only.

Open `game` in Unity 6000.7.1f1. Choose **Detective City → Play Clockmaker Street**, save work if prompted and click the Game view. Use **WASD** to move, **Shift** to jog, the **mouse** to look around, **H** for help and **Esc** to release the cursor. Restart the study to replay the delivery.

This playable visual study uses a mix of imported meshes, custom geometry and [scanned surfaces](docs/StreetAssets.md#clockmaker-street--dc-009). Close-up faces, hair, fruit and shop interiors still show simplified geometry. The Arabian is reserved for riding later. Investigation and free-form dialogue remain separate from this scene. The street stays at its current size for visual review.

The final GTX 1050 offscreen runs averaged **108.38 FPS live** and **98.12 FPS with preview lightmaps** at 1080p Ultra. The live player preserved more foreground detail. Interactive frame rates remain unmeasured.

[Windows measurements](docs/Edinburgh/Performance009.md) · [Implementation walkthrough](docs/ARCHITECTURE.md#clockmaker-street--dc-009)

</details>

<details>
<summary>Previous street study · DC-008</summary>

![The detective on Clockmaker Street in the Unity Editor](docs/Edinburgh/Street008.png)

[Watch the scripted walk](docs/Edinburgh/Walk008.mp4) · [Inspect the Clydesdale and freight cart](docs/Edinburgh/Horse008.png) · [Read the rendering and performance checks](docs/Edinburgh/Performance008.md) · [Compare the reference art](docs/Edinburgh/README.md)

Compare the same opening view in the Windows player with [live lighting](docs/Edinburgh/Live008.png) and the [preview lightmaps](docs/Edinburgh/Player008.png). The preview bake darkens the foreground. The next art pass should restore detail in the horse's coat and shop windows, break up the repeated storefronts and give the bell tower more depth before expanding the district.

Six automated 1080p Ultra runs on a GTX 1050 tested LOD, occlusion, lightmaps, texture streaming and instancing. The live-lighting run averaged **117.36 FPS** and the preview bake averaged **110.29 FPS**. Both are offscreen measurements with a synchronized GPU readback. The focused player and Editor need separate timing. LOD reduced distant geometry and instancing reduced draw submissions. Occlusion and streaming showed no measurable workload or texture-memory reduction on this short route.

The detective wears a fitted coat, bowler and boots. At street level, a bookseller tends a window, a constable keeps watch and a courier meets a clerk. A Clydesdale stands harnessed to a wooden cart. Its idle motion comes from a small skeleton built for this mesh. The separate Arabian is reserved for future riding. Rain, chimney smoke, gas lamps and wet setts frame the route to the clock shop.

This is a playable movement and lighting study. The buildings use original modular geometry and scanned surface materials. Residents follow scripted routines and share a character base. The cart stays parked. The investigation, free-form conversation, riding and travel beyond this street remain outside this scene.

Open `game` in Unity 6000.7.1f1. Choose **Detective City → Play Clockmaker Street**. Save work if prompted, then click the Game view. Use **WASD** to move, **Shift** to jog and the **mouse** to look around. Press **Esc** to release the cursor or hold **H** for help. Stop Play Mode to exit. [How the Editor and Windows player differ](docs/ARCHITECTURE.md#clockmaker-street--dc-008).

</details>

<details>
<summary>Previous street study · DC-007</summary>

![Unity Editor capture of Clockmaker Street, with the bookshop on the left and a closed clock shop on the right](docs/Edinburgh/BellStreet.png)

[Watch the nine-second scripted Unity walk](docs/Edinburgh/BellWalk.mp4) · [Inspect the shop and ticket 17](docs/Edinburgh/BellShop.png) · [Compare the three AI concept references](docs/Edinburgh/README.md)

The first street is a **navigation prototype**. A scripted Unity Editor check on a GTX 1050 reached the shop, climbed the hill, returned and reached both route boundaries. Castle Market and the Old Town Alleys remain planned connections. The borrowed detective, repeated buildings and lighting are temporary. Period characters, horses, weather, audio and [investigation mechanics](docs/Edinburgh/Case.md) are pending. The previous Windows study and Web investigation remain separate.

Open `game` in Unity 6000.7.1f1. Choose **Detective City → Play Clockmaker Street**. Save any work you want to keep when prompted. This opens a temporary scene. Click the Game view, move with **WASD**, hold **Shift** to jog, use the **mouse** to look, press **Esc** to release the cursor and hold **H** for help. Stop Play Mode to exit. Run the menu command again to recreate the study.

</details>

## Play Station Street · DC-006

![Interwar harbour street in the Windows player](docs/StationStreet-Player.png)

[Watch the 10-second Unity motion study](docs/StationStreet-Weathered.mp4). The still is from the Windows player. The clip comes from a scripted Editor render using the street geometry, animation takes and follow camera. The video samples the skinned mesh for each frame and uses simulated mouse input. Compare it with the [earlier AI-generated visual target](docs/GAME_DESIGN.md#earlier-station-and-harbour-studies). Station Street is a separate movement and rendering study. It does not replace the Web investigation.

1. Open `game` with Unity 6000.7.1f1. Use **Detective City → Play Station Street**. Alternatively open [StationStreet.unity](game/Assets/StationStreet/StationStreet.unity) and press **Play**. The scene constructs its geometry at runtime. Click the Game view to give it focus.
2. Walk with **WASD**, hold **Shift** to jog and click the Game view once to capture the mouse. Move the mouse to look around without holding a button. Press **Esc** to release. Click again after switching windows. Arrow keys no longer control the street camera. Follow the pavement past the clock and turn right under the striped awning. Walk between the tables to enter. Hold **H** to redisplay controls, resolution and a rolling one-second FPS estimate.
3. For a local executable, select Windows x86-64 in Build Profiles, then **Detective City → Build Station Street Windows**. Keep `game/Builds/Street/DetectiveCity.exe` alongside its data and runtime folders. Local builds are ignored by Git.

The [performance test](docs/ARCHITECTURE.md#station-street-rendering-test) completed on a GTX 1050 at both 720p and 1080p. A separate model reviewed the code and verified the cancelled-save fix. [Asset register](docs/StreetAssets.md)

DC-006 adds scanned paving and weathered masonry, contact shading, softer shadows, anti-aliasing, open vehicle cabins and period fittings. [Inspect the car](docs/StationStreet-Coachwork.png) · [Shop delivery](docs/StationStreet-Shop.png) · [Materials and licensing](docs/StreetAssets.md#photographic-materials--dc-006). The final GTX 1050 Windows route measured 94.36 FPS at 1080p and 126.41 FPS at 720p. These offscreen results are lower than DC-005. Interactive input, frame pacing and asset repetition still need a hands-on review before expansion.

[DC-005](docs/StationStreet-Harbour.mp4) moves the same street to a fictional Mediterranean harbour around 1930. [The front view](docs/StationStreet-Hands.png) shows the relaxed palms and individual finger bends. Enclosed balconies, a bell tower, gates and [original period cars](docs/StationStreet-Motor.png) replace the contemporary street treatment. The cars and pedestrians remain stationary. [The scripted GTX 1050 route](docs/ARCHITECTURE.md#interwar-street-and-hand-pose--dc-005) averaged 178.69 FPS at 1080p and 209.23 FPS at 720p. [Historical references and limitations](docs/StreetAssets.md#interwar-harbour-study).

[DC-004](docs/StationStreet-OldTown.mp4) revisits the same block as a historic Mediterranean quarter. The detective now stands with narrower feet and relaxed arms. The mouse camera trails gently and eases back during a run. GPU deformation and grouped static details helped restore performance. The GTX 1050 averaged 173.73 FPS at 1080p and 205.75 FPS at 720p on the scripted offscreen Windows route. [Diagnosis and measurements](docs/ARCHITECTURE.md#old-town-movement-and-performance--dc-004) · [Earlier movement study](docs/StationStreet-Motion.mp4)

DC-003 replaces the old five-joint gait with a 54-bone detective and separate walk and run cycles. The satchel follows the shoulder, and the lighting uses a lower sun and soft shoe contact. Check pointer capture, turning comfort, strap clearance and foot sliding during an interactive session before expanding the district. The pedestrians and vehicles are stationary.

## Development progress

| Milestone | Status |
| --- | --- |
| First case design | The missing pocket watch case has two routes through evidence and witness statements. Both routes were checked in a paper walkthrough. |
| Station prototype | Source includes one room, a passage, the Spill 07 clue and a dialogue panel. The preview uses authored answers over HTTP and an authored fallback. |
| Code review | A second model reviewed the station code. The runtime now separates scene construction, player interactions, UI and dialogue requests. Closing dialogue cancels its outstanding request. |
| Web feasibility | Unity exported the station successfully. The local page, JavaScript loader, framework, data and WebAssembly all returned HTTP 200. The caretaker endpoint returned its authored reply and rejected a blank question with HTTP 400. |
| Interactive station playthrough | The developer confirmed the station works in their browser. The automated browser attempt stopped before opening the page. |
| First playable · DC-001 r1.1 | The exhibition hall connects the café and station office. An empty watch stand, an engraved swallow, the café owner's two stops and the attendant's promise guide the investigation. Witnesses answer authored topics. Live free-text AI is a later milestone. |
| Watch case | All 19 local API checks passed on port 5181, covering both independent routes, office-first discovery, the caretaker's reveal, a wrong theory, mixed evidence, duplicates, isolation, restart and recovery after discarding a successful submission response. |
| Independent review | A different model reviewed the integrated source and verified the fixes. Closing a panel retires its dialogue while confirmed evidence can still refresh the active notebook. The server keeps the accepted ending separate from later interaction messages. |
| Unity Web delivery | Unity 6000.7.1f1 exported the reviewed client successfully. The HTML, stylesheet, loader, framework, data and WebAssembly returned HTTP 200 on port 5181. With Brotli, those six responses totaled 13,334,323 bytes, up 0.21% from 13,306,285 bytes. The original station page also returned 200 on port 5180. |
| Browser acceptance | Pending. The browser automation helper failed to start. Verify the first minute without coaching, both routes in fresh sessions, both café stops, interrupted dialogue, keyboard focus, muted play at 960 × 600, and frame timing. [Route checklist](docs/PLAN.md#blockout-sketch) |

## Station playthrough checklist

Open the [local demo](http://localhost:5180/) after starting the preview host and click the game canvas once.

| Try | Expected result | Result |
| --- | --- | --- |
| Walk from the exhibition room into the passage with **W**, then return to the room. | The player moves along the passage and can return to the exhibit. | General user confirmation for the demo. |
| Approach the yellow tag and press **E**. | The inspection panel shows **Spill 07** and its time. Close it to continue. | General user confirmation for the demo. |
| Walk to the caretaker, press **E**, type `Where is the watch?` and press **Enter** or **Ask**. | The dialogue shows the caretaker's reply pointing to the yellow spill tag. While typing, movement stays paused. | The HTTP reply was verified separately. |
| Close the dialogue with **Close** or **Esc**, then hold **S** to walk back. | The panel closes and the player moves immediately. | General user confirmation for the demo. |

## Project layout

| Path | What it contains |
| --- | --- |
| [tools/DC016](tools/DC016) | Unreal Old Town scene assembly, period details and material source records. |
| [game/Assets/Scripts](game/Assets/Scripts) | Station and neighborhood layout, prop construction, witness routines, input, case UI and API clients. |
| [game/Assets/Editor](game/Assets/Editor) | Unity menu and batch commands that prepare the station scene and export the Web build. |
| [game/Preview](game/Preview) | A small ASP.NET Core host for the local Web player and authored test replies. |
| [docs](docs) | Official hackathon research, case design, architecture, plan and progress. |

## Run the preserved Unity prototypes locally

### Neighborhood case

1. Open `game` in Unity **6.7 LTS, 6000.7.1f1** with Web Build Support. Choose **Detective City → Open Neighborhood Blockout** for the Editor scene or **Detective City → Build Neighborhood Web** to export it.
2. Start the neighborhood preview from the repository root. This runs on port 5181. To run it while the original station host is open, use a separate build output.

   ```powershell
   dotnet build game/Preview/DetectiveCity.Preview.csproj -o game/Preview/bin/Neighborhood
   Push-Location game/Preview
   dotnet bin/Neighborhood/DetectiveCity.Preview.dll --neighborhood true
   Pop-Location
   ```

3. After exporting, open the [neighborhood demo](http://localhost:5181/). Use **WASD** to move, **E** to inspect or speak, and **N** to open the notebook. Choose **Deduction** to submit or restart the case. Editor Play Mode also uses the neighborhood service on port 5181.
4. Close a conversation with **Esc** or **Close**. Use the sound toggle to mute the browser's new-evidence cue. The notebook shows new evidence visually.

<details>
<summary>Playtest routes and spoilers</summary>

- **Records** — Inspect the empty stand and choose **Read Spill 07 tag**. Follow the east passage, inspect the transfer slip and match the watch. Solve without questioning witnesses.
- **Witnesses** — Restart the case. Take the north passage and ask the café owner what went past. Return through the exhibition hall, take the east passage and choose **Show the café sighting** with the caretaker. Recover the watch. Solve without inspecting the spill tag or slip.
- **Recovery** — Find the watch first and submit a theory. The location alone should leave the case open. Complete either route, then check that another investigation action preserves the accepted ending in **Deduction**.

</details>

### Original station prototype

1. Use Unity **6.7 LTS, 6000.7.1f1** with Web Build Support and an active Editor license. Open `game` as the Unity project.
2. Choose **Detective City → Open Station Prototype** and press **Play**, or choose **Detective City → Build Station Web** to export a browser build.
3. For Web and for the live preview reply in the Editor, start the local host from the repository root with the .NET 10 SDK.

   ```sh
   dotnet run --project game/Preview/DetectiveCity.Preview.csproj
   ```

4. After a successful Web export, open [the local demo](http://localhost:5180/). Move with **WASD** or the arrow keys. Press **E** or click the interaction prompt near the tag or caretaker. Type a question and press **Enter** or **Ask**.

See [ARCHITECTURE.md](docs/ARCHITECTURE.md) for the build status, fallback test and verification steps, and [AGENTS.md](AGENTS.md) for the project's development and review instructions.
