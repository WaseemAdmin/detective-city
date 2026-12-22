# DC-009 · Clockmaker Street realism plan

Approved scope · 22 December 2026 · Detective City Builder team

## Outcome and boundaries

Make the existing walk to the clockmaker's shop feel like a working Edinburgh street in 1890. Compare [reference A](A.png) at walking height with the previous [Editor](Street008.png), [Windows](Live008.png) and [horse](Horse008.png) views. Keep the detective legible against the shop windows, the cart clear of the player and the bell visible beyond the bend. A passing inspection of the source does not establish visual quality.

Stay on this street. Keep the existing links to the two future districts as boundaries. Retain URP, C#, the current input scheme, case details, mouse orbit and recoverable camera collision. The Arabian remains available for later riding. Keep the Web case and harbour working independently. No new packages, purchases, external services, release or competition submission.

## Seven work packages

| ID | Lead and scope | Acceptance evidence |
| --- | --- | --- |
| 1 | Unity replaces repeated shop bays with modeled stone and joinery. Use compatible meshes from the licensed architecture kit, recessed interiors, projecting cornices, carved surrounds, ironwork, broken roof silhouettes and a more dimensional tower. | At the shop and across the road, identify different architectural profiles. Check window depth, sign legibility, shadow seams, scale, material binding and collisions. Preserve the clock, ticket 17 and the constable. |
| 2 | Unity binds the new sandstone and weathered timber maps. Backend owns the surface shaders and persistence checks. Keep colour, OpenGL normal and packed occlusion, roughness and metal maps together. Vary grain direction, age, rain staining and dampness with physical scale. | Verify file origin, licensing, colour space, normals, streaming import and actual use on visible façades in both Editor and player. Check the supplier's evidence before claiming photogrammetry. Avoid a uniformly glossy street. |
| 3 | Art improves facial detail, period hair, fitted wool, lapels, buttons, seams, boots and bag. Improve weight transfer, planted feet, arm swing, coat movement and transitions between rest, walk and jog. | Inspect portrait, side view and moving third-person shot. Check collar and leg clipping, unnatural limb spread, foot sliding, head bounce and bag alignment. Reuse the lead rig without modifying the shared source asset. |
| 4 | Design develops a working Clydesdale with layered hair, draft-horse musculature, grounded walk, articulated leg joints, loaded traces and cart wheel rotation proportional to distance. | Capture standing, pull and stop. Log travel, wheel rotation and hoof contact or equivalent diagnostic evidence. Keep the harness attached, avoid body rocking as a substitute for gait, and protect the player from moving colliders. No teleport loop. |
| 5 | Unity shapes a visible bend and a variable uphill grade while preserving the lower delivery area. Carry pavement, kerbs, façades, props, camera clearance and collision along the same path. Backend checks contacts and the benchmark route. | Walk uphill, return and enter both existing side passages. Compare the upper view with the old straight axis. Check seams, hovering feet, gaps and camera clipping at both kerbs. |
| 6 | Art and Unity stage a seller, customer, goods and street work with timed gestures and believable eye lines. Retain the existing constable, bookseller and letter handoff. | Show the stall at human scale and at least one visible work routine. Verify that characters clear the route and hands reach props. Distinguish scripted work from conversational AI. |
| 7 | Backend and Unity balance cool dawn, warm gaslight, rough wet reflections, smoke, fog and colour grading. Keep face, dark wool, horse and watch window readable in shade. | Compare the same camera in the Editor and a Windows player. Check exposure, sky horizon, white clipping, tone, wet highlights and shader fallbacks. Preserve the live-lighting option. |

## Coordination and delivery order

1. Coordinator confirms file ownership, settles interface choices in English in the Build Room and records the reason for each cross-team decision. Agents can decide local implementation details. Escalate genuine conflicts, new spending, irreversible changes or a change in the approved scope.
2. Unity owns `BellStreet`, `BellStudy`, `BellWalk`, `BellShop`, `BellBlock`, `BellGeometry` and `BellArchitecture*`. It publishes the path coordinates, actor sampling order, stall anchor, scan bindings and capture schedule. Keep new systems local to the study.
3. Art owns `BellTailor*`, `BellResidents*` and Bell-specific gait additions. Design owns `BellCarriage*`. Backend owns `BellWeather*`, Bell surface shaders, `BellBake*` and `BellPerformance*`. Coordinate motion, hoof contacts, the street height function, materials and serialized references before integration. Use one simulation clock in play and scripted capture. Avoid per-frame resource creation.
4. Each author reports changed files, important behavior, assumptions and checks. QA independently reviews the code and asset handling read-only. The author fixes valid findings and requests a recheck. Codex verifies the integrated snapshot and supplies the team with evidence from real Unity runs.
5. Use a fresh build ID and regenerate the changed street. Never reuse the DC-008 baked scene. Keep the test copy separate from the working project. Check camera, materials, animations, collisions and deterministic traversal before collecting frame times. Repeat tests on the revised snapshot after material fixes.
6. Publish the results, remaining gaps, asset provenance, controls, images and a short motion sample with the reviewed source. Display the actual Unity scene to the owner. Do not expand the map until the owner has seen the result and approved the next step.

## Performance and evidence

Use the GTX 1050 with 4 GB, 1920 × 1080 Ultra and Direct3D 11. The [previous run](Performance008.md) averaged 117.36 FPS live and 110.29 FPS with preview lightmaps. Treat 60 FPS as the target and 45 FPS as the lower threshold. Report mean, p95, p99, slow frames and sampled memory. Distinguish offscreen rendering from interactive playback. Check the build log for shader errors and validate the saved scene after reloading.

| Test | Required comparison |
| --- | --- |
| LOD | Compare automatic distance groups with forced highest detail. Record landmark triangles and visual transitions. |
| Occlusion culling | Check the saved data reference, then compare visible renderers and draws with culling disabled near the bend. |
| Baked lighting | Compare a new preview bake and a live-lighting build on the same route. Record mapped renderers, probes, cost and readability. |
| Texture streaming | Compare enabled and disabled states, peak texture bytes, mip residency and pending loads of the new surfaces. |
| GPU instancing | Compare instanced and individual submissions of repeated meshes. Report draws separately from frame time. |

Use the same seed and route across the six runs. Record any changes to route length or camera coverage that limit comparisons across milestones. A toggle alone establishes no benefit. Keep the route playable and retain the best verified appearance. Report missing evidence, unavailable counters and regressions explicitly.
