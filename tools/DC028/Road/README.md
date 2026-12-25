# DC028 | Scanned stone and drainage

`Stage/isolate.py` checks the prior manifests, copies only the project descriptor, Content, Source, Config and Binaries, and verifies the hashes of both sides. Saved evidence stays in DC027. New packages are expected only in the isolated stage. Use the verify argument after the build.

## Choice and provenance

DC027 used a mesh of individual setts over a separate bed with a ribbon of water. Its dark joints, regular spacing and polygonal pool edges are conspicuous at player height. The local Cobblestone 05 and Cobblestone Floor 02 color plates show broad seams and squarer blocks. The selected [Cobblestone Pavement](https://polyhaven.com/a/cobblestone_pavement) by Charlotte Baglioni has narrower courses, a measured 2.5 m repeat and matching relief. [Rectangular Paving](https://polyhaven.com/a/rectangular_paving) by Dimitrios Savva supplies the 2 m sidewalk survey. Both are Poly Haven CC0. See the [shared register](../Scans/coverage.json). The original measurements do not calibrate vertical depth.

## Private workflow

1. `stock28.py` verifies eight SHA-256 digests. The existing road color, DirectX normal and roughness maps come from the private DC021 library. The matching displacement and four sidewalk maps come from the DC028 scout. Keep originals untouched.
2. Run `survey28.py` in background Blender 5.3 with the factory startup settings. It samples 16-bit heights as linear data, fits relief to the controller's 4% slope and 1.5% crossfall, and lowers the road beneath the four original grates. Height gain is an artistic estimate. The two sidewalk strips cover X −402 to 424 cm and absolute Y 318 to 438 cm, above the old flags and short of the landing transition. Source triangles total 800,000 for the road and 132,160 for both strips. Survey28.blend is the editable copy. Survey.json identifies the exported GLBs.
3. Art calls `street28.install()` on the isolated template before saving. It checks the destination, both GLB digests and serialized index counts. It replaces WornCourses and CutBed, preserves the existing kerb, iron bars and collision volumes, and builds new materials in /Game/DC028Road. Color uses sRGB. Other maps are linear. The surface varies roughness and normal strength with local relief, wheel paths and gutter proximity. This is a wet-film approximation without a simulated liquid volume or authored emissive reflection.

Compare the settled matched, ordinary and ground views before judging scale or wetness. Check the right grate, transition at the doorway, stone repetition and shadows under Daniel. Raw triangle counts do not measure Nanite cost.

## Continuity correction

The initial map exposed a black strip under the arch. The DC027 bed spanned X −500 to 1000 cm, but the original WornCourses mesh carried the street to approximately −1500 and 4600 cm. Replacing both with the shorter extent removed distant pavement.

For candidate B, run `continuation28.py` in Blender after the first survey. It checks the original extent, preserves the survey coordinates and splits the two outer stretches into three locally centered exports. All three seams matched exactly across 401 position and UV samples each. `edges28.restore()` places those meshes without collision and binds the existing M_Setts28 in BenchmarkBSutherlandPassage only. The playable boundaries stay fixed. Run `stock28.py` separately to verify the initial road handoff against the source hashes, saved packages, triangle records and measured bounds.
