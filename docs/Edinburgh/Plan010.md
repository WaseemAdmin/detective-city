# DC-010 · Photorealism and art direction

Clockmaker Street, Edinburgh 1890. Baseline `d6ba656`. The owner approved one final visual pass on the existing street. Keep the three [concept references](README.md), current route, shop clue, mouse camera, URP, existing investigation prototype and GTX 1050 with 4 GB as constraints. This is a visual target. Assess the result from actual gameplay height.

## Six work packages

| Area | Work and acceptance check |
| --- | --- |
| Detective | Replace the visible lead portrait and fit period tailoring, articulated hands and satchel. Preserve the residents and test the face, collar, cuff, fingers and strap at rest and in motion. Distinguish a retained skeleton from the new visible model. |
| Human motion capture | Retarget recorded human walking and running. Check transitions, posture and travel into a stopped cart. Document the recordings, retargeting, coverage and [attribution](../../game/Assets/StationStreet/BellLead/Credits.txt). Carry this credit into any distributed build. |
| Clydesdale | Improve anatomy, weight transfer, head details, hair and pulling motion. Sample real skinned hoof contact across the pull, inspect the stop and check that the cart still blocks the player. Keep the Arabian for later riding. |
| Architecture | Place real 3D window and door units, stonework and cornices on more elevations. Compare street, gable and court views. Reduce submissions in local sections without changing the triangle count. Keep material boundaries and UVs intact. |
| Shadows, lighting and reflections | Improve contact and daylight shadows, bound probe costs and tune wet highlights. Inspect the clock, dark wool and horse against the cobbles. Compare live lighting with a fresh preview bake at the same resolution. |
| Sound | Use separate rain, city and positional hoof sources with one impact per landing. Verify the listener and signal in Play Mode. Show the mute control and state in help. Retain [recording credits and edit details](Audio010.md). |

## Verification

The BAND authors own their implementation and fixes. The independent QA reviewer checks the source, licensing notes and corrections. Codex verifies the integrated snapshot in an isolated Unity copy, records a walk and compares Windows runs on the GTX 1050. Use the same 1080p Ultra route for LOD, visibility, lighting, streaming and instancing. Keep average FPS, frame-time tails, slow frames, draws and visible compromises together in the [verification record](Performance010.md). A 60 FPS mean is the target. Count every interval slower than 45 FPS separately.

## Owner-approved sequence after the visual review

1. **Story and world.** Develop original Edinburgh mystery pitches. Choose the premise, motive, timeline, characters, relationships, locations and evidence. Paper-test how a player learns the truth and recovers from a wrong lead before writing the case into the street.
2. **Gameplay design.** Specify the playable investigation from opening objective through exploration, questioning, evidence comparison, deduction, feedback and conclusion. Define what a first-time player should understand without outside instructions.
3. **Technical architecture.** Map the selected investigation onto the existing Unity and C# work. Decide state ownership, persistence, dialogue constraints, offline fallback and test boundaries from the gameplay requirements.

These are planning milestones. The current work adds no new district or investigation logic.
