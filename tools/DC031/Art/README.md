# DC031 · Living Sutherland Passage

Source revision 7408655 and the DC030 project with the verified Lighting Final street. Desktop coordinates the single native recording, manual preview and publication. Art works in the isolated DC031 Stage. The activity helper binds saved Sequencer tracks to the new skeletal components.

## Assets and placement

The shared Design register covers nine categories across five catalogs. The CC0 Mint Clydesdale and Grab3D figures already fitted to the street are the selected sources. The Mint source and the inherited staged asset are static. The rigged Grab3D Arabian was a lighter comparison lead. The Casual Man stock walk and run take lacks a compatible in-place period performance. ACCAD credits refer to human walk and run. No verified seated driver or draught idle replacement passed the scope. The parked vehicle has a visible tie-off instead of a driver.

- `split31.py` separates only the horse and resident primitives from the verified Haul source. It copies the wheel, timber, tack and other static attributes and indices verbatim into ParkedCart.glb.
- `rig31.py` adds two weighted ear joints and three resident head joints. The 8 s and 14 s loops use separate pauses. These are authored gestures on the fitted figures. The root, hooves, hands, document and tack are stationary.
- `export31.py` evaluated all 241 and 421 Blender frames. Maximum moved distance was 3.84 cm for the horse and 3.04 cm for the residents. All 25,751 pinned horse vertices and 49,791 pinned resident vertices stayed within the sampled numerical precision. These checks cover source geometry and its Blender armature.
- `surfaces31.py` duplicates local materials for skeletal usage and adjusts the coat, main mane, cart canvas, boards and tack. It retains scanned colour inputs. The shader adds restrained strand variation from the existing UVs. Studios should judge the result at ordinary distance and in the horse detail.
- `build31.py` fits a new cart rein rail and two cleats at the surveyed ends of the leather reins. It leaves the 31 gameplay solids in place and calls Desktop’s rain helper once. The existing verified CC0 mono rain layer is spatial and looping. Hoof audio requires a visible impact and is absent from this stationary pass.

## Evidence

Private staging files live under C:/Hackathon/DC031/Stage/Saved/Art031. Before.json records the original actors, bounds and gameplay solids. Geometry.json records the derived sources, fit and motion. Final.json covers the reopened map, resolved component paths, activity audits, rain and actor records. All 51 Manifest.json entries and all 1,355 protected originals and clones verified.

The map after the fitting correction was `2e4d7c8a1034c084e504f569783a59ee44f5d44cb8d3710ee69ef604ff861044`. Its manifest hash is `657e54c7f77a19a1e12fafff503454c803784c76065dab52475cb127db02fc16`. The saved actor and component bindings resolve on both sequences. Compressed Unreal poses showed a peak 16.10° ear turn and 9.06° resident head turn. The fixed roots had zero sampled drift.

The first reopen counted the parent actor binding as a second track. The read-only audit resolved the parent and component separately, then found the rail collision profile had reverted on reopen. `fittings31.py` disabled collision on the five new fittings and saved only the living map. `BeforeFittings.umap` and the earlier logs preserve that history. Both skeletal imports reported smoothing or zero-length tangent warnings. The rain importer reported a possible seam pop. Check shading and the loop seam in Desktop's recording.

Independent source review checked the runtime capture guards and the activity sequence’s skeleton, fixed-joint and seam checks. The [advisor evidence](../../../docs/DC031/README.md) records the later visual review, audio and route results.

## Material recovery

The first native B capture showed gray residents and horse plus default material fallback on the cart. That capture is retained under Review/RejectedMaterials-B and in Stage/Saved/Art031/PreMaterial. The backup also holds the prior living map, all its new packages and its manifest.

`material31.py` disables the new cart mesh's Nanite flag. Both skeletal meshes already had it disabled. `bind31.py` duplicates the original material instance chain under `/Game/DC031/Finishes/Restored` and uses the private prepared material as its base. The first build copied the base and lost the instance overrides. The recovery reads and compares the 11 sources' texture, scalar and vector parameters before binding the cast, cart and fittings. MaterialBindings.json records the resolved assignments.

The corrected world SHA-256 is `11bb77cefa956d392a82bbd25fc99d8af7d8b0f7bc4a69d7abc44df054139552`. Verify with `MaterialManifest.json` at `2f81c754b39cc3f36aef62977e6b0a448e99dfa1b8ee41a5274dec7250fd8964`. Its 122 entries, all protected hashes and the reopened animation, rain and blocker checks passed. Desktop owns the matched native recapture and the fallback check before recording.
