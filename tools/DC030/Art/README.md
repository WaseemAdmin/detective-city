# DC030 · Detective Muir wardrobe

Baseline 07f2dd4 and LightingFinalSutherlandPassage 27388003ea41. The selected character is `/Game/DC030/BP_Daniel030`. The neutral comparison world is `/Game/DC030/DanielNeutral`, copied from DanielStudioFit at the same pose, lighting and exposure. Full-body A/B uses the inherited automatic camera. The new named portrait, rear three-quarter and boots cameras are available for inspection. Studio.json records their identities and transforms.

## Inputs and garment

Design's DC030 search recorded 50 rows across ten categories. The commercial Victorian suit requires purchase. The candidate Character Creator rig has an inaccessible listing and unverified separable layers. The Chelsea boots and plague-doctor satchel lack a verified local grant and have cut or fitting limitations. The selected clothing is a reconstruction of the local DC023 pattern on Daniel's existing MetaHuman. The material graphs use generated fabric, leather and metal on the pattern UVs. No external wardrobe or surface download was used.

- `pattern30.py` adds a folded linen collar and matte four-in-hand, eases shirt and sleeve folds, reshapes the lower trouser break and lowers the vamp. The coat, bowler and shoulder strap retain their established silhouette and sides.
- `sew30.py` removes the duplicated rim walls at both armscyes and joins 176 coincident vertices with matched skin weights. It preserves the UV islands and checks that the resulting mesh is closed.
- `tailor30.py` uses DC023's private measured body, rig and frame-zero pose. It preserves the fitted bag and strap procedure. The Blender round trip reported 51,660 vertices, 102,880 triangles and 341 FBX bones. UE's reference skeleton includes the root. Both soles are level at neutral within numerical precision. Offline BVH checks still report intersections around the underarm, collar overlap and trouser-to-boot interface. The mesh remains a visual acceptance candidate.
- `sole30.py` publishes seven actual tread vertices each for left and right heel and forefoot. The heels are rigid to foot_l/r. The outer forefoot follows ball_l/r with a blend through the vamp and sole midsection. The schema gives row-stored transforms for column vectors in UE centimetres.
- `surfaces30.py` uses metric rough cloth, reduced leather specularity and filtered weave normals. `integrate30.py` reuses the fitted blueprint and inherited skeleton and saves only the new packages. `audit30.py` records the body, face, groom and footwear reference transforms for an editor comparison.

Private source and audit files are in C:/Hackathon/DC030/Stage/Saved/Art030. The manifest lists the new wardrobe and studio packages, both comparison reports, the source FBX, fit, shoe contact and editor logs. Boot height at gameplay speed, visible underarm clipping, dusk hair response and gait acceptance depend on Desktop's reopened captures and tests. The neutral body, face and grooms retain the inherited bindings. Independent different-model source review is pending.

## Verified save

`Manifest.json` contains 27 verified entries (SHA-256 `30f82290a8945460e9820c85da2b44f559c6fdac9ea97d5f3f19cd22099bd185`). All 1,335 original and staged files passed, including DLL `087e6b9a3818`. The neutral world is `feff45823d32` and the blueprint `55a9e664040f`. Reference joint error was below 0.00004 cm across the measured landmarks. The sampled idle foot transforms matched the inherited studio.

After save, the initial reopen found 13 named skeletal material slots with empty references. `recover30.py` recorded the stored slots and empty component override list, assigned the 13 saved materials directly to the new skeletal mesh and checked the reopened studio. Keep `integrate.log` and `recover.log` together for this history.

The verified groom and binding pairs are Hair_S_Casual, Eyebrows_M_FlatThick, Eyelashes_S_Sparse, Mustache_S_Horseshoe and Beard_M_MuttonChops with their corresponding `_Binding` assets. Fuzz is empty. The DC023 neutral portrait shows scattered bright tips along the lower sideburn and moustache. Compare the same groom in neutral and dusk gameplay before deciding whether a material override is warranted.
