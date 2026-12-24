# DC023 A · Daniel wardrobe construction

Original garment source for revision `75e6d1d` with private fitting added against `32d2675`. **Blender construction, measured fit and skeletal reimport tested. Unreal acceptance remains open.** The scripts contain no character, skeleton, body substitute, private measurements or third-party garment geometry. Neither grading fixture represents Daniel.

## Design and source

The [shared scout register](../Scans/coverage.json) covers all 45 category and catalog checks. No wearable asset was acquired. The scout's John Patrick street photograph and FIT menswear references inform the upright collar, bowler and waistcoat. The [visual target](../../../docs/Edinburgh/C.png) guides the shoulder slope, half-belt, vent and right-shoulder to left-hip strap. The [Rain Court view](../../../docs/Edinburgh/DC022/Hero.png) reverses the strap. Preserve the camera when judging the correction.

## Construction

- `pattern.py` validates ten positive centimetre inputs with `Measures.take`. Height, shoulder width, shoulder-to-wrist sleeve length, inseam and foot length are linear. Chest, waist, hip, neck and head are girths. The waist, nape, hat line, ease, opening and hem formulas are starting rules. Confirm landmark definitions and the actual bind pose before fitting.
- `cloth.py` builds in metres at identity. Local X points to the wearer's right, Y to the rear and Z up. `Workroom.sheet` offsets two matching skins, pairs their triangulation and closes all edge loops including cutouts. `cord` transports piping cross sections without twisting at corners. Parts retain separate names, metric UVs and material assignments.
- `jackets.py` cuts the front opening and split back into the panels. The sleeve cap follows the armhole boundary. The draft's sleeve pitch is adjustable in `Jacket.sleeve`. The coat includes 3.8 mm wool, notched lapels and a 4.2 mm half-belt with two horn buttons. Shirt and waistcoat have independent ease and thickness.
- `outfit.py` opens the trouser fork at the inner seam, builds high-rise fronts and backs, models laced ankle boots and curls a felt brim. The satchel has separate gussets, flap, latch and buckle. The 32.4 mm sling runs over the right shoulder and returns to the bag.
- `finishes.py` provides 13 procedural Blender preview finishes, including wool sheen, leather grain and brass. These are authored values. No scanned maps or Unreal material bindings are included.

## Measured offline

Run in a fresh background process from the repository root. The test clears the Blender scene for each fixture and writes no meshes or renders.

```powershell
& 'C:/Program Files/Blender Foundation/Blender 5.3/blender.exe' --background --factory-startup --disable-autoexec --python-exit-code 1 --python tools/DC023/Wardrobe/check_pattern.py
```

Blender 5.3.1 produced 148 parts per fixture, 36 double-skin shells and 98,488 evaluated triangles. Each part was closed with consistent edges and positive signed volume. Tests found no collapsed triangles or intersections between nonadjacent triangles within a part. Offset thickness matched within 0.001 mm. The four sleeve cap centre lines matched their armhole vertices within 0.01 mm. The test also checked finite UVs, identity transforms, waistcoat coverage, strap direction and both soles. The two back vent openings measured 5.182 and 5.183 cm. Crown seat perimeters measured 56.577 and 62.575 cm.

## Private fitting

Use the same Blender command with `fit_daniel.py` in place of `check_pattern.py`. The default run checks fit in memory against the authorized `C:/Hackathon/DC023/Stage/Handoff` export. Only the original private delivery adds `-- --publish-local`. It refuses existing files in `C:/Hackathon/DC023/Wardrobe`. Keep the inputs, output and report private.

- `rest_fit.calibrate` measures sole to scalp and intersects the reference triangles at all five tape planes. It checks widths and convex girths using the shared section algorithm. The largest discrepancy was below 0.000023 cm. `FittedJacket` adds ease beyond the shoulder joint centres and follows the measured elbow bend. `shape` fits each layer, including the splayed boot last and the strap over the lapel.
- `bind.Reference.dress` moves the paired cloth skins together for clearance, converts the reflected pattern frame back to Blender, corrects winding and transfers up to six influences per vertex. The bowler follows the head and the lower bag follows the pelvis. `pose_test` compares evaluated triangle surfaces at rest and with local Z rotations of 8° right upper arm, 6° right forearm, −4° left upper arm and 3.2° left thigh. Maximum displacement was 11.73 cm. Neither pose showed body intersections. The bag and boots cleared all other layers.
- `fit_daniel.verify_inputs` checks revision fingerprints, the full rest digest and the binding contract. `export` writes only the selected rig and clothing. `reimport` checks the root, bone names, rest matrices, geometry and weight sums before release. Blender 5.3.1 reopened 341 bones, 50,236 weighted vertices, 100,024 triangles and 13 slots. Maximum vertex component drift was below 0.000015 cm. The fitted mesh had zero collapsed triangles at the tested threshold.

## Deferred

The private `fit.json` records interlayer triangle pairs in both poses. Check the shirt against the waistcoat, the tucked waist and the underarm against the coat for visible breakthrough. Hair is absent from the fitting mesh. Confirm groom clearance under the brim, sleeve motion and foot contact in Unreal. The boot sole extends 2.58 cm below the bare sole. Art owns material binding by slot, reimport on the existing body skeleton, reopened portrait, full body and matched street views. Larger movements and final visual quality remain unverified. Coordinator owns independent different-model source review.
