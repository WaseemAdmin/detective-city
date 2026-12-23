# The Last Bell

DC-013 · Clockmaker Street · 23 December 2026

[Character comparison and Windows measurements](DC013/README.md) · [Before film](DC013/before-BellWalk.mp4) · [After film](DC013/after-BellWalk.mp4) · [Daniel](DC013/after-BellFace.png) · [Apple handoff](DC013/after-BellExchange.png)

## Previous street study · DC-012

[Matched before and after views and Windows measurements](DC012/README.md) · [Entrance](DC012/Street.png) · [Watchmaker](DC012/Shop.png) · [Fruit stall](DC012/Stall.png) · [Bend](DC012/Bend.png) · [Delivery](DC012/Horse.png)

The three images below are AI-generated concept references. They describe a single fictional city inspired by Edinburgh in 1890. Match them against gameplay at walking height. Keep the original render, build ID and camera position with every comparison.

## Previous in-engine result · DC-010

[Opening view](Street010.png) · [Detective](Face010.png) · [Cuff and fingers](Hand010.png) · [Façade](Facade010.png) · [Court](Court010.png) · [Window detail](Bay010.png) · [Bend](Bend010.png)

[Watch the pull, walk and jog](Walk010.mp4) or compare the [standing horse](Horse010.png), [pull](Pull010.png) and [stop](Stop010.png). The silent Editor sample uses adapted motion capture from the [Open Motion Project by ACCAD/The Ohio State University](https://accad.osu.edu/research/motion-lab/mocap-system-and-data) under [CC BY 3.0](https://creativecommons.org/licenses/by/3.0/). See [edits and credits](../../game/Assets/StationStreet/BellLead/Credits.txt), [sound sources](Audio010.md), [the plan](Plan010.md) and [measurements](Performance010.md).

## Previous street · DC-009

[Opening view](Street009.png) · [Walk and jog](Walk009.mp4) · [Bend](Bend009.png) · [Clockmaker](Shop009.png) · [Produce stall](Stall009.png) · [Detective](Face009.png)

Follow the Clydesdale from [rest](Horse009.png) through the [pull](Pull009.png) to the [stop](Stop009.png). Compare the two Windows players at spawn with [live lighting](Live009.png) and [preview lightmaps](Player009.png). See the [seven work packages](Plan009.md) and [test record](Performance009.md) for the scope and remaining gaps.

## Previous in-engine result · DC-008

[Street](Street008.png) · [Freight horse](Horse008.png) · [Scripted walk](Walk008.mp4) · [Measurement record](Performance008.md)

Compare the coat silhouette, shop window, wet stone and horse placement at the opening camera. The repeated shop bays, shared character faces and simplified hair remain the most visible differences at close range. Preserve a clear central route while refining them.

## First in-engine result · DC-007

[Street capture](BellStreet.png) · [Clock shop](BellShop.png) · [Scripted walk](BellWalk.mp4) · [Verification record](../ARCHITECTURE.md#clockmaker-street--dc-007)

These are Unity Editor outputs. The three lettered images below remain the design targets.

## A · Clockmaker Street

![The detective approaching the clock shop at dawn](A.png)

Start at street level behind the detective. A satchel hangs against a long wool coat. Keep the clockmaker's warm window and police constable on the right, the horse and carriage to the side and the distant bell visible above the rising road. Keep the route legible through early rain and chimney smoke. A second frontage should read as a bookshop. Test the curb, incline and camera clearance before adding crowds.

## B · Castle Market

![Market stalls, a horse cart and a fortress above the square](B.png)

The street opens into a market below a distant fortress. Use the change in scale to help navigation. Give traders work, relationships and lines of sight that matter to the case. Leave a clear route past a stopped cart. Preserve access to witnesses when a stall closes.

## C · Old Town Alleys

![A stepped close and gaslit arch with the tower beyond](C.png)

Frame a descending lane and a narrow stair under soot-darkened arches. The lamps reveal changes in level. Check the camera under the arch and test whether a player can still find the tower with sound off. These lighting studies can guide separate moods without requiring a running day and night cycle in the first test.

## First investigation

After ten silent years the tower tolls at dawn. A clockmaker is found dead behind a locked door. Then a shorter sound echoes up the street. The [case design](Case.md) covers the opening, two evidence routes and recovery from a wrong answer. It contains spoilers. The street study is a navigation prototype. The witness, handbell and investigation mechanics remain design work.

## Acceptance criteria

- **AC1 · Navigation.** Walk and jog with a smooth third-person mouse camera. Keep exits, entrances, footsteps and collisions aligned to the grade. Identify planned links separately from traversable routes.
- **AC2 · Structure.** Vary building ages, floor heights, recessed sash windows, stone joints, roofs and chimneys. Use licensed surface scans, real geometric depth near the camera and uneven setts with cracks, mud, puddles and drainage. Keep the walking collider stable. Avoid wallpaper repetition and uniform gloss.
- **AC3 · Life.** Check period faces, wardrobe, relaxed hands and weight transfer in motion. Review a horse's anatomy, gait, hoof contact, harness, carriage clearance and wheel speed together. Horse-drawn vehicles serve this district. Reserve detailed motor vehicle interiors for separately approved settings.
- **AC4 · Atmosphere.** Compare natural shadow contact and restrained wet reflections in stills and motion. Test rain, fog, wind, smoke and gaslight without obscuring clues. Localize bells, hooves, voices and wind spatially. Give critical sounds a visual counterpart.
- **AC5 · Fair play.** Validate witness and physical evidence routes separately. Interrupt a routine, dismiss dialogue and return to the same clue. A player must be able to recover without online AI.
- **AC6 · Delivery.** Record source, license, modifications, attribution and public redistribution rights before importing third-party assets. Keep temporary geometry identified. Review one real frame and a motion sample alongside the concept and the performance evidence before expanding beyond A.

## Performance verification

Use the Windows player on the NVIDIA GeForce GTX 1050 with 4096 MiB dedicated memory, Unity 6000.7.1f1 and URP. Target 60 FPS at 1920 × 1080 with a 45 FPS floor target. Report the slowest frames and time below 45, not just the mean. Capture the same route from spawn to the shop, turn toward the tower and return. Keep resolution, quality, weather, camera and population fixed for comparisons. Separate cold start from warm runs and report CPU and GPU frame times where available. Record baseline and peak adapter memory including other applications. Test browser delivery separately.

| Technique | Evidence needed before sign-off |
| --- | --- |
| LOD | Approach and retreat past each switch. Compare submitted triangles at the same distance and inspect silhouettes, shadows and popping. |
| Occlusion Culling | Check baked data for static occluders. Compare visible renderers and draws behind an opaque corner with culling on and off. Check for missing objects on return. |
| Baked Lighting | Verify lightmaps persist on reload, inspect UV seams and probe response on moving characters, and compare the cost of real-time lights. |
| Texture Streaming | Check eligible mip chains, requested and resident mip levels, peak texture memory and sharpness when turning toward the shop. |
| GPU Instancing | Inspect actual instanced draw events for repeated compatible meshes. Compare CPU render time and draw counts with the existing batching path. |

Record each result as observed, pending or blocked. A setting or a screenshot alone cannot establish a performance gain. Leave memory headroom for Windows and the desktop. The previous harbour's timing is historical and cannot validate this scene.

## Horse asset evaluation

DC-008 assigns the [Clydesdale](https://mint.gg/free-3d-models/clydesdale-horse) to freight and reserves the rigged [Grab3D Arabian Horse](https://grab3d.com/models/animals/arabian-horse/) for future riding. The [Clydesdale Horse Society](https://clydesdalehorsesociety.com/breed-history) documents the breed's Scottish origins and use in towns before 1890. This supports the historical choice. The specific delivery and the Arabian's role are fictional. See the [asset register](../StreetAssets.md#clockmaker-street--dc-008) for provenance. The two earlier candidates below remain alternatives. Neither was acquired.

Unity measured 5.81 mm of poll movement over the first 0.183 s of the standing cycle. A separate check oriented the FBX control points as in `BellCarriageClyde.Orient`. All 1,613 points in the bottom 16 cm fall below the breathing weights and ahead of the tail weights, so only the stationary root influences them. The lowest point of each hoof was within 0.61 mm of the model's ground plane. This is a geometric check. It does not measure contact on uneven roads during travel.

- [Horse Rigged All Gaits by fdoss001](https://blendswap.com/blend/28627) lists CC0 and four gaits. The 584 MB Blender source uses particle hair. Test a lightweight mane, a baked walk and an export of the rig before considering a runtime model.
- [Draft Horse Walk by Bazsi1986](https://sketchfab.com/3d-models/draft-horse-walk-0541f4f11cb44383bf32b906aac5288e) lists CC Attribution and a single walk. Review its footfalls and drawbar clearance against the cart. Check the download's exact attribution terms and texture rights before use.
