# DC030 | Detective Daniel Muir

[Reference C](../Edinburgh/C.png) · [DC029 street benchmark](../DC029/README.md) · [Wardrobe and motion sourcing](../../tools/DC030/Scans/coverage.json) · [Implementation](../../tools/DC030/)

The director retained the software-rendered DC029 street and approved an isolated character study at revision `07f2dd4`. Its target is an environment-ready Daniel at 7/10 for character quality. The existing face, rig, identity and investigation define continuity.

![Unreal neutral full body, DC029 left and DC030 right](Neutral/FullBody.png)

[Front](Neutral/Front.png) · [Side](Neutral/Side.png) · [Face and hair](Neutral/Portrait.png) · [Shirt, collar and waistcoat](Neutral/Collar.png) · [Boots](Neutral/Boots.png) · [Ordinary third person](Gameplay/Street.png)

[Dusk front](Dusk/Front.png) · [Dusk rear](Dusk/Rear.png) · [Dusk side](Dusk/Side.png) · [Coat](Dusk/Coat.png) · [Boot contact](Dusk/Boots.png) · [Satchel and strap](Dusk/Bag.png)

The neutral and street comparisons show native game pixels. The comparison layout joins two frames and keeps each original on the same page. The 1080p captures use the same test camera within each fixed pair. The ordinary street view follows the live controller. It represents the actual presentation with any camera assistance active.

## Character starting point

The saved Daniel blueprint uses the optimized MetaHuman body and face, attached grooms and a thirteen-slot skeletal outfit. The garment follows the body through leader pose. Unreal’s installed MetaHuman idle, walk, reverse and run sequences supply the motion. The existing controller advances their phase from traveled distance and uses a fixed visual lift blended at the threshold. This lift does not account for an individual boot’s position.

In the neutral studio, the shirt reads as a bright flat panel, the shoulders have a hard sleeve transition and the boot toe looks bulky. In the street, the broad back and bag obscure parts of the character and the framing can crop a boot at the doorway. The close portrait shows bright facial hair and an abrupt collar. These observations refer to native game captures.

## Sourcing and rights

Design searched ten categories across general Fab, Quixel Megascans, Poly Haven, ambientCG and Sketchfab. The register records 50 outcomes, including 22 blocked or unverified listings, eight material leads, nine rejected assets and eleven misses. The reviewed external garments did not satisfy the combination of period cut, rights and fit on Daniel. The OF Studio Victorian Formal Suit listing still presented a licensing and purchase flow. Epic’s MetaHuman Chelsea Boots were a possible fit lead with a free download control. Existing entitlement was unverified, and the elastic gore differs from the intended laced boot. No download or purchase was made for this study.

The candidate uses original fitted garments based on the private DC023 body and source project. The installed MetaHuman clips remain in the engine plugin. Body, face, grooms, rig, garment exports and Unreal packages stay private. The public register records links and rights separately from actual use.

## Wardrobe build

The Blender fit changes the linen and collar construction, adds neckwear, shapes the sleeves and trousers, trims the boot upper and adjusts the satchel and strap. Seams are joined where the skin should deform continuously. Materials use metric UVs with yarn-scale detail on the cloth and separate leather and metal response. The exported candidate reopened in Blender with 341 bones, 51,660 weighted vertices, 102,880 triangles and thirteen slots. The fit audit records potential intersections at garment joins. This check alone cannot establish visible clearance during a stride.

The production run uses `C:/Hackathon/DC030/Stage/MuirPreview.uproject` on Shadow. The unchanged street package is `Content/LightingFinalSutherlandPassage.umap`. DC030 adds a character blueprint and a neutral studio within the isolated project. The original street remains available with the old Daniel as the comparison.

The reopened character has 342 Unreal bones including the root. The maximum measured reference-joint translation difference was 0.00004 cm. The editor found one changed component binding, the skeletal outfit. The body, head, brows, lashes, moustache, mutton-chop beard and hairstyle retain their original meshes or groom bindings. The selected character keeps the original character identity and facial materials. The beard highlight and groom behavior across LODs are open visual checks.

## Animation approach

The selected movement code keeps the installed idle and gait loops and carries phase across moving clip transitions. A calibrated heel and forefoot track the sloped street and workshop floor model. A bounded two-bone correction adjusts the evaluated leg pose, with a short horizontal lock during a detected plant. This targets a stylized ground plane and two tread regions per boot. It cannot certify every sole vertex against each raised cobble.

The camera adjusts pitch when the swept boom leaves too little room for the boots. It keeps the original FOV, eye collision and watch view. The baseline uses the same scene and speed targets of 142 cm/s forward walk, 93 cm/s reverse and 320 cm/s run. Installed walk-start and stop clips were found, but retained clip blending limits changes to gameplay responsiveness. Dynamic cloth, driven satchel sway and a new motion-capture set are deferred.

## Standing gameplay performance

The 1920 × 1080 captures use Unreal 5.9, DX12 SM6 and the RTX A4500. TSR, software Lumen, virtual shadow maps and automatic screen percentage match the DC029 configuration. Each standing window contains 180 frames with 100% requested texture data loaded and zero pending stream-in. Output resolution does not establish internal pixel dimensions.

| Version | Mean FPS | Frame median / p95 | GPU median / p95 | Median local GPU memory |
|---|---:|---:|---:|---:|
| DC029 A | 46.97 | 20.98 / 25.56 ms | 13.30 / 14.24 ms | 4,102 MB |
| DC030 B | 45.37 | 21.74 / 27.80 ms | 13.09 / 14.07 ms | 4,099 MB |

Neither standing sample exceeded 33.33 ms. The windows are short and the changes are small enough that they do not establish a general performance regression. Traversal timing uses real-time animation and can include streaming and screenshot readback. The non-Nanite virtual shadow marking queue warning remains present.

## Traversal and contact

[Continuous Unreal gameplay recording · 65 seconds](https://raw.githubusercontent.com/WaseemAdmin/detective-city/main/docs/DC030/Gameplay.mp4)

The silent Windows Graphics Capture recording shows the standing pose, turns, walking, entry, watch inspection, return and sprint trials. Its 2400 × 1350 capture surface was encoded at 30 fps from a game requesting 1920 × 1080. The video retains startup streaming, screenshot pauses and the shadow warning. FFmpeg duplicated frames to maintain the output cadence.

[Walking in the workshop](Traversal/B/Workshop.png) · [Doorway](Traversal/B/Threshold.png) · [Watch](Traversal/B/Watch.png) · [Return](Traversal/B/Return.png) · [Sprint pose A](Traversal/A/Run_02.png) · [Sprint pose B](Traversal/B/Run_02.png)

The sprint frames show the same native test interval from both runs. Variable frame time can shift the exact phase. The standing idle pose remains static. Watch inspection preserves its dedicated camera.

The same built DLL ran both instrumented routes. A used the inherited outfit and pose behavior. B enabled the candidate outfit, calibrated contact and camera assistance. Both returned native PASS, completed the watch sequence and retained 31 blocker volumes. B rejected interaction at 877.38 cm and opened and closed the watch at 150.04 cm.

| Metric | A | B |
|---|---:|---:|
| Calibrated telemetry rows | 2,624 | 2,799 |
| Projected boot points below the frame around the doorway | 214 / 293 | 0 / 315 |
| Longest projected doorway crop | 0.505 s | 0 s |
| Projected boot points below the frame in sprint | 56 / 185 | 44 / 190 |
| Deepest sampled doorway sole penetration against modeled grade | 10.50 cm | 4.21 cm |
| Deepest sampled sprint sole penetration against modeled grade | 16.25 cm | 6.70 cm |
| Sprint median lowest-point ground gap | 7.03 cm | 7.16 cm |
| Doorway potential stance slip, median | 85.53 cm/s | 88.30 cm/s |

Point estimates improve at the doorway. Sprint clearance remains too large to confirm convincing contact. Potential stance samples remain noisy, with the doorway p95 increasing from 243 to 705 cm/s across differing selected frame sets. This is a thresholded slip estimate from one boot point across adjacent frames. It does not show that the entire foot slid that far on visible stone. Visual foot planting remains unaccepted.

The 900-frame traversal windows averaged 41.21 and 47.40 fps. A settled in 636 frames and B in 697. The largest frame times were 425.21 and 365.13 ms. Both windows include capture overhead and different streaming behavior, so the difference cannot isolate the character’s cost. The standing sample above provides the cleaner cost comparison.

## Independent artistic assessment

The imagery drew 5.8/10 from Band QA, 6.0/10 from Band Design and 6.2/10 from the independent GPT-5.6 Luna review. QA and Design each reviewed the dusk and traversal evidence. Luna reviewed the neutral and ordinary street views. The reviewers saw clearer neckwear and cleaner tailoring with the same recognizable Daniel. The collar still reads as a stiff white edge, the armhole and shoulder silhouette are bulky, the coat needs richer wool detail, and the bag and strap remain visually simple. The darkest street camera hides much of the material improvement. The 7/10 goal remains unmet. The result is a playable candidate for director review.

The independent source review identified unsuitable studio framing and weak capture checks. The review uses the dusk rear view, validates logged camera commands and screenshot metadata, rejects blank studio images and checks that the original route loads the inherited asset with its matching sole profile. Desktop rechecked 1,335 original files, the underlying DC029 protections and 27 entries in the Art handoff. The isolated project’s inherited content packages all matched. The deliberate source overlay and compiled outputs are recorded in the implementation.

[Standing performance data](standing.json) · [Traversal performance data](traversal.json) · [Contact and framing data](motion.json) · [Media checksums](SHA256.txt)
