# DC023 A · Daniel wardrobe construction

Original garment source for revision `75e6d1d`. **Construction passed on two garment grading fixtures. Body fit is blocked on #55.** The scripts contain no character, skeleton, body substitute, private measurements or third-party garment geometry. Neither fixture represents Daniel.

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

## Deferred

No character acceptance or fitted output. Art has no verified rest export or measurements. Keep the existing service hold. When the authorized private handoff exists, confirm axes, pose, skeleton and landmarks in `C:/Hackathon/DC023/Stage/Handoff`. Use `construct(Measures.take(values))` as a starting pattern only. Refine the cut and seams on the actual body. The separate components need contact and layer clearance checks, especially the sleeve cap, trouser fork, bowler over the groom, boots, lapels and satchel strap. Transfer weights to the real rig and inspect shoulder, hand and hip motion at rest and in the test pose. Keep fitted data under `C:/Hackathon/DC023/Wardrobe` only. Art owns material binding, reimport scale, saved Unreal reopen, portrait, full body and street views. Independent different-model source review remains with Coordinator.
