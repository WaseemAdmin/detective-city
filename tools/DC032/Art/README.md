# DC032 workshop

The candidate is `/Game/WorkshopSutherlandPassage` in the private DC032 Stage. Its parent is the corrected DC031 living street, SHA-256 prefix `11bb77cefa95`. This is the playable 1890 preview. Story access by the rear passage and evidence reveal order are reserved for the production scene.

## Geometry and surfaces

- `trim32.py` removes the inherited floor and repeated shelf stock as complete mesh islands. The doorway, threshold, shelves, trim and casework come from the inherited shell. Selected ceiling members receive a rough timber finish.
- `boards32.py` builds 196 staggered boards with bevels, narrow recessed joints and paired nails. The top stays flush at Z2 cm. The floor starts at Y540, beyond the existing threshold.
- `inventory32.py` models a compact watchmaker's turn, gravers, a parts tray, cased clocks and unmarked shelf stock. The active bench lamp, watch, pad, paired edge marks, lens and paper retain their original meshes. The decorative bench tools stay at X>470 cm and outside the guarded inspection cone.
- `finish32.py` builds the new PBR finishes. The worn timber uses the existing 200 cm CC0 weathered planks scan, with selected grain regions mapped along the board. The limewash uses the existing 250 cm CC0 brick scan where the plaster wears thin. Existing trim and non-oak bench slots bind their inherited material interfaces. The source register is `tools/DC032/Scans/coverage.json`. [Weathered Planks](https://polyhaven.com/a/weathered_planks), [Stone Brick Wall 001](https://polyhaven.com/a/stone_brick_wall_001).
- The original tool meshes use the proportions of period collections with simplified working detail. [Horological gravers](https://collection.sciencemuseumgroup.org.uk/objects/co8590870/horological-gravers), [Watchmaker's turn](https://www.londonmuseum.org.uk/collections/v/object-277111/lathe-watchmakers-turn/).

## Evidence

`blender32.py` exports private GLBs and validates floor height and the bounds of all new inventory. `stage32.py` imports the meshes, binds the finishes and saves a child level. The first map copy lost its horse binding. `activity32.py` builds workshop-local sequence tracks against the copied actors and retains the original clips, timing and player settings. `audit32.py` checks the reopened level against the source actor survey, the 31 movement blockers, the watch and lens bindings, sequence timing and spatial rain. `editor32.py` preserves the first template and log, guards the Stage and freezes the package evidence after the editor closes.

The private evidence is at `C:/Hackathon/DC032/Stage/Saved/Art032`. `Geometry.json` records Blender measurements. `Workshop.json` records the reopened bindings and inherited setup. `Manifest.json` pins the map, assets, sources and editor evidence.

The build config retains the established renderer, controller and rain. New room meshes use standard static geometry. The [material correction](Correction/README.md) and [advisor review](../../../docs/DC032/README.md) record the reopened results, source review and remaining visual gaps.
