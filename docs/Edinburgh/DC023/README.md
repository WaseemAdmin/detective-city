# Daniel in 1890 · DC-023

## Corrected Unreal views

**Use the Fit maps for Desktop inspection.** One offline correction on base `32d2675` preserved Detective Daniel Muir’s editable character at `/Game/Characters/Daniel`. Both saved maps reopened in the native UE 5.9 DX12 SM6 game. The comparison covers frame 0 of the saved neutral idle only. Work stopped after this pass.

**Independent verdict.** GPT-5 Codex reviewed the GPT-6 correction scripts, saved evidence and five matched views. The targeted idle correction and preservation checks passed. Final character acceptance remains blocked by the unfinished sleeve seam and stiff shirt front. Facial controls, walking, strap deformation in motion and performance remain unverified.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' 'C:/Hackathon/DC023/Stage/DanielStage.uproject' /Game/DanielStreetFit -game -windowed -ResX=1920 -ResY=1080 -ForceRes -dx12 -sm6
```

For the full body, close the street preview and substitute `/Game/DanielStudioFit`. Compare the five 1920 × 1080 PNGs under `C:/Hackathon/DC023/Stage/Views/Correction` with the same names in `Views/First`. Keep both sets and the private source assets on Shadow.

| Frame | Corrected SHA-256 prefix | Matched comparison |
| --- | --- | --- |
| Portrait.png | `bdb6c15c710b` | The white flecks on the waistcoat are gone. The eyes, beard and bowler retain their shape. The shirt front still looks rigid. |
| FullBody.png | `0a92d5d6b345` | The lapels hang separately. The strap curves over the shoulder and across the chest. The shoulders remain angular. |
| Lapels.png | `4c9a629dcc8a` | The exposed patch at the underarm is covered. A dark triangular gap remains where the sleeve meets the coat on the viewer’s right. |
| Boots.png | `47a6483f56bd` | The gap beneath the lifted toe has closed on the studio floor. The front of the sole looks thick. |
| Hero.png | `46427e5c5a4a` | The strap follows the back and both feet appear planted. A thin white edge is visible below the rear collar near (476, 337). Its cause is unresolved. The clock, seal, arch and tower stay visible. |

Compared with [C](../C.png), the coat lacks folds and the satchel has a boxier profile. The [ground samples](#corrected-garment-in-blender) indicate up to 1.01 cm of left tread penetration on the street even though both boots look grounded. These views establish neither animation clearance nor production quality.

### Saved assets and checks

The [integration script](../../../tools/DC023/Character/Correction/fit_views.py) copied the levels and dressed blueprint, reassigned the 13 materials by name and raised the street actor by 0.63 cm. The studio height stayed fixed. The street map hash starts with `b9e4ce48fa1e` and the studio with `641118bb9907`. In `/Game/DC023WearFit`, `BP_DanielFit` starts with `a5d6c8117e5c` and `DanielWardrobe` with `d2591c40a7e8`.

The saved maps retained the body, face, five groom bindings and camera signatures. The editor checked the origins and axes of 342 transforms including the root against the exported studio pose. The largest deviation was below 0.000001 cm. Unreal reconstructed the FBX bind pose during import (`FitSetup.log`, lines 2764–2767). The 20 checked rest landmarks differed by less than 0.00004 cm.

The [native capture check](../../../tools/DC023/Character/Correction/fit_capture.py) used the original framing and exposure. Both game logs showed zero errors and zero material compilation failures. The drivers limited asynchronous batching and 16-bit TSR. `DanielStreetFit.log` line 1821 still reports a non-Nanite virtual shadow map queue overflow. Neither frame time nor performance impact was measured.

The coordinator verified 33 correction records including the private garment and fit report, 39 First records, 1,102 protected entries and a separate 431-file baseline covering CityStudy, Rain Court evidence and the paving input. The counts overlap. The correction manifest SHA-256 starts with `4d96c6542b77`. The original Creator package still starts with `7a95c2a0b315`.

## First Unreal views

**The saved character reopened. The wardrobe failed visual review.** Art imported the [measured outfit](#measured-wardrobe-fit) into the private DanielStage project on base `32d2675`. The [dressed actor](../../../tools/DC023/Character/dressed_actor.py) uses a separate blueprint. The original Creator character, face, groom and rig remain in place. The owner authorized one offline garment correction using frame 0 of `AS_MH_Neutral_Stand_Idle_Loop`. Preserve the source and first views and compare the same five views in separate maps.

The private evidence is in `C:/Hackathon/DC023/Stage/Views/First`. All five frames are 1920 × 1080. Pixel positions use the upper left as origin.

| Frame | SHA-256 prefix | What to compare |
| --- | --- | --- |
| Portrait.png | `0e1e902ddc6a` | Eyes, beard and bowler read clearly. Light shirt fabric breaks through the waistcoat near (1170, 800). |
| FullBody.png | `00a957542989` | The lapels cross and the strap forms a stiff angle over the chest. |
| Lapels.png | `798114b33e27` | The underarm opens near (1100, 440). The strap stands clear of the shoulder. |
| Boots.png | `bada29fa5cd9` | The toe on the viewer’s left appears raised. The image alone cannot establish sole clearance on uneven paving. |
| Hero.png | `a182b5efd810` | One Daniel faces uphill. The strap separates from his back. Rear hair looks coarse against [C](../C.png). The clock, seal, arch and tower remain visible. |

### Reopen the first revision on Shadow

Desktop can inspect the original street with the following PowerShell command. For the full body, substitute `/Game/DanielStudio` for `/Game/DanielStreet`. Keep private character files, captures and logs local.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' 'C:/Hackathon/DC023/Stage/DanielStage.uproject' /Game/DanielStreet -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -NoLiveCoding -nop4 -NoSound -NoAnalytics
```

The [street camera](../../../tools/DC023/Character/daniel_views.py) matches the [Rain Court hero](../DC022/Hero.png) at (−465, 85, 113) cm with pitch −1.5°, zero yaw and roll, and horizontal field of view 84.342018°. The studio camera sits at (470, 0, 103) cm with yaw 180° and horizontal field of view 47°. Both use exposure bias −10.

The [capture script](../../../tools/DC023/Character/view_check.py) moves the studio camera for each detail. Compare Portrait at (127, 20, 179) cm, pitch −3°, yaw −171°, Lapels at (184, −64, 132) cm, pitch −2°, yaw 161°, and Boots at (102, 31, 16) cm, pitch −2°, yaw −163°. All three use zero roll. The script creates the First directory once. Do not rerun it against saved evidence.

The street and studio map hashes start with `b2f1d993f311` and `41bd3b077192`. The dressed blueprint `/Game/DC023Wear/BP_DanielDressed` starts with `6b5a6326ff64` and the clothing mesh `/Game/DC023Wear/DanielWardrobe` with `43d692493340`. Art reported five bound grooms and 13 material slots. The coordinator verified all 1,102 entries in `Views/Protected.json` and 39 in `Views/First/Digests.json`.

Both game logs confirm the expected map and DX12 SM6. Neither recorded a material compile failure or an error. The street logged a virtual shadow map queue overflow. The reported settings select TSR, Lumen GI and reflections, strand hair and virtual shadows. These stills do not measure performance, motion, facial animation or cinematic detail.

GPT-5 Codex independently reviewed the GPT-6 import and view scripts and the five frames. It passed preservation and technical staging and rejected the first garment fit. The [corrected views](#corrected-unreal-views) supersede this first result.

### Pose for the single correction

The [pose export](../../../tools/DC023/Character/Correction/idle.py) reads the saved body in both First maps and checks the paused animation at frame 0. Art measured less than 0.000001 cm difference between the sampled studio and street joint positions. The private file `Views/CorrectionInput/idle.json` (`39dd60d1287a`) retains the studio pose and both world transforms. It cannot independently establish equality of every joint rotation between maps.

The coordinator verified matching names and 342 finite, invertible transforms in each pose, including the root. The studio floor is at world Z = 0 cm, equivalent to component Z = −2.85 cm. For the street, check each boot against the [paving triangles](../../../tools/DC022/Street/RainSetts.glb). The nominal road slope omits local stone heights.

### Corrected garment in Blender

The [fit script](../../../tools/DC023/Wardrobe/Correction/correct.py) applied the saved idle transforms to the measured body. The coordinator matched the private correction FBX (`a1eab25309db`) and report (`bfc984e0b5bc`) to the pose, rest mesh and skeleton. Reimport retained 341 bones, 51,392 weighted vertices and 102,360 triangles with zero collapsed triangles. Maximum idle drift was below 0.000025 cm. The 13 material names match First in a different order, so Unreal must assign them by name.

| Defect | Correction and test | Limit |
| --- | --- | --- |
| Shirt and underarm | The [front panels](../../../tools/DC023/Wardrobe/Correction/front.py) and [sleeve seams](../../../tools/DC023/Wardrobe/Correction/seams.py) cover the two sampled regions. The [camera test](../../../tools/DC023/Wardrobe/Correction/sight.py) found coat or waistcoat on all 1,813 rays per region. | The coat still intersects the body around the compressed underarms. Visibility requires the Unreal captures. |
| Satchel | The [strap](../../../tools/DC023/Wardrobe/Correction/sling.py) follows the coat in the saved pose. Its median centre clearance was 0.61 cm across 302 rows and the maximum was 2.12 cm. | Bag joins and contacts at rest remain. The rear silhouette is decisive. |
| Boots | The [fitted treads](../../../tools/DC023/Wardrobe/Correction/tailor.py) sit flat on the studio floor. Of 1,024 [rays per foot](../../../tools/DC023/Wardrobe/Correction/ground.py), 948 hit stone on the left and 864 on the right. | Raising Daniel 0.63 cm in the street gives contact on both feet with up to 1.01 cm of penetration uphill. Clearing every sampled point would lift the right boot about 1 cm. The trousers still overlap the boot uppers. |

These are static measurements and visibility predictions. They do not establish walking clearance or cloth behaviour through motion.

## Desktop continuation at `32d2675`

**Desktop released the saved character for offline assembly.** In the visible DanielStage Entry session, Epic returned DNA for the existing `/Game/Characters/Daniel`. Desktop verified **Joints and Blend Shapes**, saved the character, completed the face and body texture downloads, saved again, retained a private backup outside Stage and closed the editor.

The coordinator independently matched the 156,203,821-byte package to Desktop’s SHA-256 `7a95c2a0b3151dd810429a54490638a1078c18ecf1fef65dce669189e30f3f1e`. The project descriptor, first log, request marker and Rain Court map also matched their original hashes. These checks identify the input. They do not establish assembly success.

Art owns [local assembly and export](../../../tools/DC023/Character/Recovery.md) in DanielStage using UE Optimized High, Entry, DX12 and SM6. Retain the approved face, groom and Full Rig. No further cloud operations, first-run scripts, character duplication, new terms or costs.

Before continuation, the saved character and first log matched their original SHA-256 prefixes `34bdf397fe6c` and `a777396f7df2`. Earlier recovery evidence describes the interrupted session. It cannot confirm current rig state.

### Visible editor and memory check

Desktop used a visible Entry session. The command below records the recommended startup for that session. Never start a second editor or interrupt an active operation.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' 'C:/Hackathon/DC023/Stage/DanielStage.uproject' /Engine/Maps/Entry -NoSound -NoLiveCoding -nop4 -nosplash -NoAnalytics
```

Close unused tabs, disable level viewport Realtime and let compilation finish with Daniel loaded. In Windows Task Manager, subtract current **Committed** usage from the limit. Art observed 11.39 GiB of headroom at one instant. Address space and job limits can reduce what Unreal sees. The launch recommendation has no measured savings yet.

UE 5.9 checks `AvailableVirtual` before Full Rig and warns below 10 GiB. Select **Cancel** if warned. This returns before the new request. See `MetaHumanCharacterEditorToolkit.cpp` lines 1323–1348 and `WindowsPlatformMemory.cpp` lines 331–341 and 360–367. After a successful save, reopen the same character and verify **Joints and Blend Shapes**.

### Local assembly and reopened body

The private UE 5.9 project reopened on Entry with DX12 and SM6. Art spawned `/Game/MetaHumans/Daniel/BP_Daniel` in the editor and checked its components. The coordinator verified the saved packages, linked skeletons and all five groom assets and binding packages against the handoff. This establishes that the assets reopened. The dressed character still needs a game view.

| Saved package or handoff | SHA-256 prefix | Check |
| --- | --- | --- |
| Blueprint | `976455ed2fd6` | Reopened and spawned without running assembly again |
| Body and face | `a5cd23170225`, `e7a72c2d0a1a` | Skeletal mesh and skeleton references resolved |
| Rest FBX | `0bfcb9ada013` | Matched the binding record and source revision |
| Bindings and measurements | `09c3666e9f6c`, `efa9554273c6` | Matching assembly, pose, axes and ten valid inputs |

**Recovery and limits.** The first build reported success but a Control Board reroute diagnostic interrupted saving. Art performed one local recovery and reported 326 saved assets. An ARKit face skeleton mapping warning followed during geometry export. Art also reported two SM6 skin function failures during thumbnail generation. Inspect the skin in the actual portrait. Facial controls and ARKit animation remain unverified. The reopened export succeeded without another assembly. The released input, snapshot, original log and marker matched. All 431 files in the assembly baseline matched across CityStudy Content, Config, Source, project descriptor, Rain Court captures and the paving input.

**Scale and orientation.** Art’s Blender 5.3.1 import reported 49,104 vertices, 341 bones and no unweighted vertices. The coordinator recomputed five reference length comparisons from the recorded pairs. Maximum error was under 0.000012 cm. All 20 assembled and rest joint positions agreed within 0.000001 cm. The orthonormal transform has determinant approximately −1. Reverse the garment winding once when converting back to Blender world coordinates. Leave the skeleton unchanged. The body sections exclude the groom, so the bowler needs a separate clearance check.

**Independent geometry check.** The coordinator read the binary FBX directly, confirmed centimetre units and measured the vertical extent of its 49,104 vertices. The sole-to-scalp difference from the Blender record was below 0.000005 cm. Recutting the triangles at the five recorded heights reproduced the convex tape measurements within 0.00007 cm. These differences measure conversion consistency. Convex sections bridge hollows, so the garment specialist must still check fabric clearance on the surface.

The project descriptor and original renderer settings matched. The first complete staging configuration hashes were taken after assembly. They provide a baseline for integration only.

**Review scope.** GPT-5 Codex reviewed the five GPT-6 assembly and measurement scripts. After the additional geometry and binding checks, it passed the private export for pattern drafting. The review did not accept the fitted character. Check layer clearance, skin weights, deformation, rendered skin and the reopened views separately.

### Private fitting handoff

1. Art verified the local assembly and handed the real rest body to the wardrobe specialist. Keep the mesh, reference pose, axis convention, scale and asset revision together under `C:/Hackathon/DC023/Stage/Handoff`. Never publish character exports or measurements.
2. Record `measurements.json` with `units` set to `cm`. The [pattern reader](../../../tools/DC023/Wardrobe/pattern.py) expects lengths `height`, `shoulder` (width), `sleeve` (shoulder to wrist), `inseam`, `foot` and girths `chest`, `waist`, `hip`, `neck`, `head`. Record landmark definitions with the pose. Check a known length after conversion to Blender metres.
3. Use a private working copy for fitting. Align the pattern axes to wearer’s right, rear and up. Check the collar, shoulder seams, coat vent, boot contact, hat over hair and satchel strap against the actual body before transferring weights. Inspect the dressed rig at rest and in a test pose before the [view checks](#fit-and-view-checks).

### Measured wardrobe fit

The [Blender fitting scripts](../../../tools/DC023/Wardrobe/README.md#private-fitting) produced one skinned clothing mesh from the measured rest body. The coordinator verified the private FBX (`3629a5a7d75b`) and report (`83a196d5cf65`) against the rest mesh digest, body mesh and skeleton references. All 13 reported slot names matched the surface definitions. The Blender round trip retained 341 bones, 50,236 weighted vertices and 100,024 triangles. The report recorded zero collapsed triangles and a maximum vertex component difference below 0.000015 cm.

| Blender test | Body intersections | Pairs of intersecting triangles between layers | Largest vertex movement |
| --- | ---: | ---: | ---: |
| Rest | 0 | 3,500 | 0 cm |
| Small arm, elbow and thigh rotations | 0 | 3,496 | 11.73 cm |

Both poses recorded 2,824 shirt and waistcoat pairs. The counts alone cannot establish visibility. Check the chest, tucked waist and underarm for fabric showing through. The test excluded the groom and covered only one small movement. Inspect the hat, coat and strap in Unreal. The boots extend 2.58 cm below the bare sole plane. Verify placement on the actual paving.

GPT-5 Codex reviewed the GPT-6 fitting scripts and passed them for private UE import only. Verify normal direction, all 13 material assignments, skin rendering and garment deformation on the reopened actor. Facial control animation and larger movements remain untested.

## Option A · First staging session at `75e6d1d`

The owner resumed DC-023 at `75e6d1d` and authorized Epic’s official MetaHuman rigging and texture synthesis for one fictional Daniel derived from a stock UE 5.9 male preset. This supersedes the earlier offline restriction for those two operations only. No personal photographs, additional character or project submissions, credential handling, new terms or paid services are authorized. Desktop handles any sign-in.

The UE lead owns the private project under `C:\Hackathon\DC023\Stage`. The Blender specialist owns the separate wardrobe work area. The team reused the [45 catalog checks](#source-report) and built original adjustable garments. No catalog asset was downloaded, imported or used. Bruce came from the locally installed Creator presets.

### Editable character saved, authentication interrupted

The [staging launcher](../../../tools/DC023/Character/stage.py) verified the Rain Court hash and created a separate UE 5.9 project. The [Creator script](../../../tools/DC023/Character/daniel.py) copied the stock Bruce preset into `/Game/Characters/Daniel`. The first pre-rig save of `Content/Characters/Daniel.uasset` was 9,562,065 bytes, SHA-256 `34bdf397fe6c4d9e9431db91f371ffa5d7e03b2c4bebee28b2547e565a67f423`. The later release superseded this starting package.

| Private record | Verified event |
| --- | --- |
| `Creator.log` line 2881 | The Bruce copy was saved before rigging. |
| Line 2932 | The editor entered the auto-rig workflow for joints and blend shapes. |
| Lines 2975 and 2978–2979 | Epic authentication required browser continuation. Desktop reported that the editor exited during authentication. |
| Line 3063, the last entry | `authorization_pending` at the end of the session. No completed rig was verified. |
| Stage directory | `AutoRig.started` exists. The script creates it before calling the API. It cannot prove a remote job was accepted. No texture request marker was present. |

The first session stopped at authentication. Under the installed `MetaHumanSDK/Source/MetaHumanSDKEditor/Private/Cloud` folder, `MetaHumanARServiceRequest.cpp` lines 215–219 and 234–237 show the network path and POST payload. `MetaHumanServiceRequest.cpp` lines 356–360 and 417–434 show that the engine may send the request before login and reissue it after authentication. The local log does not establish whether Epic accepted a job. An interrupted login is insufficient evidence of zero submission.

The team preserved the original log, markers and character. Never reuse the previous login link, rerun the initial launcher, duplicate Daniel or delete a marker. The current Desktop authorization is recorded above.

The [offline diagnostic](../../../tools/DC023/Character/reconcile.py) matched the original hashes for the project, character, invocation marker and private log. It found six pending events and no rig save, texture request, texture save or assembly save in that first session. It compares against the pre-rig package. A subsequent legitimate save can change the hash. Never restore the old asset to satisfy this diagnostic.

### Visible inspection only

The first review covered manual inspection of **Content → Characters → Daniel** without executing either script. Desktop subsequently took control of the service workflow.

For the current session, use the [Desktop launch guidance](#visible-editor-and-memory-check).

Independent GPT-5 Codex review of `stage.py` (`8008d60d3d32`) and `daniel.py` (`81a88ea5b491`) passed manual inspection only. Both first-run scripts remain inactive. There is no assembled-character launch command.

### Adjustable wardrobe

The [Blender construction notes](../../../tools/DC023/Wardrobe/README.md) cover the ten centimetre inputs, pattern rules and test command. The shirt, waistcoat, vented greatcoat, high-rise trousers, ankle boots, felt bowler and gusseted bag are adjustable. The strap runs from the right shoulder to the left hip as in [C](../C.png).

The wardrobe specialist ran [two garment-only tests](../../../tools/DC023/Wardrobe/check_pattern.py) in Blender 5.3.1. Each generated 148 parts, 36 double-skin shells, 98,488 triangles and 13 preview finishes. The four sleeve cap seams matched within 0.01 mm. The tests detected no crossings within individual parts. Neither set of measurements represents Daniel. See the [later measured fit](#measured-wardrobe-fit) for the actual body tests.

### Independent review and preservation

The GPT-5 Codex reviewer passed the GPT-6 authors’ offline recovery check (`reconcile.py` at `da472190bdb4` and `Recovery.md` at `357a383d9233`) and six wardrobe scripts for construction only. The review predates Desktop’s new authorization and does not establish a completed character. The coordinator verified that missing or changed evidence returns a hold without exposing private text, that the measurement validator rejects seven invalid cases and that all nine Python files compile. All 593 protected baseline files matched.

### Fit and view checks

The [first Unreal views](#first-unreal-views) confirmed that the outfit loaded and exposed fit defects beyond the limited Blender tests. Use these checks for the matched comparison.

| Evidence | What it establishes |
| --- | --- |
| Editable Creator asset, preset identity and service results | The character derives from a single stock preset. Record the rig and texture outcomes independently of saving the editable asset. |
| Assembled character, skeleton and rest mesh | Record the actual face, body and groom bindings. Measure in centimetres and retain the reference pose, axes and scale with the measurements. |
| Neutral portrait and full body after reopen | Check eye highlights, skin, hairline and brim fit. Check coat seams, collar clearance, satchel strap, trouser break and planted boots. |
| Rest and test poses | Check shoulder weights, hand clearance, cloth intersections and the way the coat hem separates. A successful pattern test alone cannot establish fit. |
| Matched street view | Compare the dressed figure with C and the existing hero frame at the original court scale, camera and exposure. Report runtime and cinematic evidence separately. |

## Option B · earlier offline preflight

**Core Data passed the installation check. None of the 29 local presets was ready for offline assembly.** Every preset lacked the high-resolution texture sources that UE 5.9.0 requires. Desktop completed the free installation after the first check found the optional data missing. No character or wardrobe was assembled during this earlier check. [Rain Court](../DC022/README.md) was the last verified scene.

The offline route would have required an existing assembled MetaHuman with dependencies and an exportable rest mesh. No such character was located. Option A now uses the saved Bruce-derived Daniel.

During option B, Band did not launch the editor, request a rig, synthesize textures, submit character or project data to a service, install software or accept terms. The source register distinguishes earlier catalog searches from the subsequent offline checks.

## Evidence from the installation

The starting revision is `9d755e1`. The Shadow engine reports UE 5.9.0, changelist 61469031. Paths below are relative to `C:\Users\Shadow\Epic Games\UE_5.9\Engine\Plugins\MetaHuman\MetaHumanCharacter`.

| Check | Observation | Consequence |
| --- | --- | --- |
| Creator and supporting plugins | `MetaHumanCharacter.uplugin` is present. Art found HairStrands, ControlRig, IKRig, RigLogic and LiveLink files. | Installation alone cannot establish a working character. |
| Core Data | After installation, `Content/Optional` contained 1,816 files totalling 6,177,414,710 bytes. One `.ar` archive was found under `TextureSynthesis` and seven direct `.uasset` files in `BodyTextures`. | All filesystem conditions in the installed editor check are satisfied. No editor session was used to test loading. |
| Presets and content | The installation contains 29 preset packages, 227 clothing files and 1,387 groom files. The clothing root includes `OA_DefaultGarment` and `WI_DefaultGarment`. Groom files include bindings and thumbnails. | File totals count dependencies as well as assets. They do not measure the number of wearable outfits, hair styles or finished characters. |
| Body data | `Content/Body/IdentityTemplate/body_model.dna` exists. | This is template data. It supplies no verified measurements or bindings for Daniel. |
| Existing characters | Art found no assembled Daniel under CityStudy Content, the game project, `D:\Hackathon\Assets` or the local Unreal Projects location. | There was no verified local character to fit or reopen. This check says nothing about account entitlements or unsearched storage. |
| Assembly path | The bundled example calls `request_auto_rigging` and `request_texture_sources` before an optimized build. | The team inspected the example without running it. No authorized offline assembly path was established. |

Two installed files support the findings. In `Source/MetaHumanCharacterEditor/Private/MetaHumanCharacterEditorModule.cpp` (SHA-256 prefix `76be2824efbb`), `IsOptionalMetaHumanContentInstalled` begins at line 110. It looks for the directories, at least one texture synthesis `.ar` file recursively and a body texture `.uasset` directly in its folder. In `Content/Python/test_character_assembly.py` (`62cb600bd766`), lines 28–46 show the rig and texture requests. This describes one installed workflow.

### Why the presets stop short

The character lead checked the registry metadata in all 29 `Content/Optional/Presets/*.uasset` files. A separate byte check found the Creator character class and both `bHasHighResolutionTextures=False` and `bHasFaceDNABlendshapes=False` in every file. The second flag alone cannot rule out a joints-only rig. The first flag independently prevents a standard build.

The installed `Source/MetaHumanCharacterEditor/Private/MetaHumanCharacterEditorSubsystem.cpp` (SHA-256 prefix `8829605bb119`) explains the distinction.

| Lines | What the installed code permits or requires |
| --- | --- |
| 7062 and 2987 | `InitializeFromPreset` and `ImportFaceDNA` are possible starting points. Neither establishes that the character has high-resolution texture sources. |
| 2392–2449 | `GetRiggingState` checks face DNA. `CanBuildMetaHuman` requires a rigged character and high-resolution textures. |
| 3529–3542, 4251 and 4287 | The standard auto-rig, face texture and body texture paths create service requests. The team stopped before invoking them. |

The 18 compatibility DNA files, `SKM_Face`, base skeleton, `Beard_L_Full`, `WI_DefaultGarment` and `BP_MetaHuman` template are separate stock components. No binding to Daniel was established. An alternative offline input for later inspection is a private saved Creator character already carrying compatible face DNA and high-resolution source textures. It would still require assembly and visual verification.

### Reproduce the file check

These read-only PowerShell commands inspect filenames and sizes without loading Unreal or invoking the Creator API.

```powershell
$root = 'C:\Users\Shadow\Epic Games\UE_5.9\Engine\Plugins\MetaHuman\MetaHumanCharacter\Content\Optional'
Get-ChildItem -LiteralPath $root -File -Recurse | Measure-Object -Property Length -Sum
Get-ChildItem -LiteralPath "$root\TextureSynthesis" -Recurse -File -Filter '*.ar' | Measure-Object
Get-ChildItem -LiteralPath "$root\BodyTextures" -File -Filter '*.uasset' | Measure-Object
Get-ChildItem -LiteralPath "$root\Presets" -File -Filter '*.uasset' | Select-Object Name
```

The preservation check compared SHA-256 values for 593 files, including CityStudy content, settings, source, earlier render evidence and the reference images. All matched. Project or preview state in memory was outside this check.

## Visual target and fixed comparison

| [Concept C](../C.png) | [DC-022 baseline](../DC022/Hero.png) |
| --- | --- |
| ![Reference showing the coat opening as the detective steps uphill, with a satchel at his hip](../C.png) | ![Existing Rain Court detective in a rigid stance beside the stall](../DC022/Hero.png) |

The reference shows weight on one foot, an asymmetric coat hem, a strap crossing the back and the bag moving with the hip. The existing silhouette is more upright, with straight shoulders and both boots planted. The rear view can establish scale and silhouette. A neutral portrait is needed to judge eyes, skin and the hairline. The image above is the previous character and was left untouched.

Keep the 10 × 15 m court fixed. The baseline uses X −465, Y 85, Z 113 cm, pitch −1.5°, zero yaw and roll, 54° vertical field of view, manual exposure bias −10 and 1920 × 1080 output. The original `/Game/RainCourt` SHA-256 is `4aabc525cb8230c4413460fb78c56c0c58a53469d537e7696a52ec0ef52ee2c2`.

## Source report

The single scout completed 45 distinct indexed searches before the offline cutoff. The [search register](../../../tools/DC023/Scans/coverage.json) records 36 items, queries, individual credits, licence evidence, access limits and fit notes. Its `blocker` field records the initial pre-installation finding. The post-installation assessment above supersedes it.

The table gives one result per catalog search. Download, import and use counts cover the catalog candidates only. Desktop’s engine installation is separate. **No candidate was downloaded, imported, fitted or shown.** The 12 blocked searches lacked confirmed access, rights or entitlement. Twelve searches returned no suitable match, twelve yielded unsuitable items and nine offered material only. Links point to the first recorded item for each hit. They were not revisited after the offline cutoff.

| Category | General Fab | Quixel Megascans | Poly Haven | ambientCG | Sketchfab | Downloaded | Imported | Used |
| --- | --- | --- | --- | --- | --- | ---: | ---: | ---: |
| Daniel | [Blocked](https://www.fab.com/listings/8047c06c-3d08-4a33-a029-560d6b4f25f9) | Miss | Miss | Miss | [Rejected](https://sketchfab.com/3d-models/male-base-mesh-rigged-metahuman-ue5-aa64da462bfe40dfa24d48a668bd64e0) | 0 | 0 | 0 |
| Groom | [Blocked](https://www.fab.com/listings/1fafc579-1c23-4662-be21-a92ddc23e3db) | Miss | Miss | Miss | [Rejected](https://sketchfab.com/3d-models/hair-cards-fbx-ad1ac6f162ff43a3ae175982bf770c3e) | 0 | 0 | 0 |
| Overcoat | [Blocked](https://www.fab.com/listings/8e906437-c84f-41a3-8060-0152bdc9d1b4) | [Material](https://www.fab.com/listings/100cc139-f92f-4068-a369-0576899a480d) | [Material](https://polyhaven.com/a/poly_wool_herringbone) | [Material](https://ambientcg.com/view?id=Fabric019) | [Rejected](https://sketchfab.com/3d-models/dress-coat-1895-a-digital-reconstruction-0592e1dda0fd4e469fe7fad3352df335) | 0 | 0 | 0 |
| Bowler | [Rejected](https://www.fab.com/listings/0110534c-60c9-4dc1-96c7-9a816eb3796a) | Miss | [Rejected](https://polyhaven.com/a/fishermans_hat) | [Material](https://ambientcg.com/view?id=Fabric034) | [Blocked](https://sketchfab.com/3d-models/bowler-hat-3c3f5bfb98284924a70cf410ab532bc9) | 0 | 0 | 0 |
| Waistcoat | [Blocked](https://www.fab.com/listings/8e906437-c84f-41a3-8060-0152bdc9d1b4) | Miss | Miss | [Rejected](https://ambientcg.com/view?id=Fabric048) | [Rejected](https://sketchfab.com/3d-models/suit-coat-waistcoat-and-breeches-454d69bb97994fba9be16ebc3f27a740) | 0 | 0 | 0 |
| Shirt and collar | [Blocked](https://www.fab.com/listings/8e906437-c84f-41a3-8060-0152bdc9d1b4) | [Material](https://www.fab.com/listings/0d239be9-d45d-41c9-947c-831dca389d36) | Miss | [Material](https://ambientcg.com/view?id=fabric001) | [Blocked](https://sketchfab.com/3d-models/victorian-outfit-6cbbe64f31d149cebc9d9d99658fca03) | 0 | 0 | 0 |
| Trousers | [Blocked](https://www.fab.com/listings/cf13337f-fba0-46c9-85ef-a71db91f2c6d) | [Rejected](https://www.fab.com/listings/f85e3c42-1240-4082-91fb-240e80d43278) | Miss | [Material](https://ambientcg.com/view?id=Fabric036) | [Blocked](https://sketchfab.com/3d-models/worn-victorian-gentlemans-suit-396e5095c162406b9c23d00ab152298c) | 0 | 0 | 0 |
| Boots | [Blocked](https://www.fab.com/listings/b910abee-3189-4396-9bd2-d8ce57b7bb88) | [Material](https://www.fab.com/listings/0cfea1ee-8807-4a99-a08a-01cb11088e2c) | [Rejected](https://polyhaven.com/a/rubber_boots) | [Rejected](https://ambientcg.com/view?id=Leather039) | [Rejected](https://sketchfab.com/3d-models/leather-boots-01e35903910841fdb2f3c4dc41ff8b74) | 0 | 0 | 0 |
| Satchel | [Blocked](https://www.fab.com/listings/1a42e62f-e2c5-4f9f-9354-2c96aa0fc6bd) | [Rejected](https://www.fab.com/listings/342b2bf5-f027-414c-b9f9-adceeff971ed) | Miss | [Material](https://ambientcg.com/view?id=Leather034B) | [Blocked](https://sketchfab.com/3d-models/old-leather-bag-45fccda8e74a4127b6a5c660dd1a86dd) | 0 | 0 | 0 |

### What would merit a later fit check

- [Epic’s construction presets](https://www.fab.com/listings/8047c06c-3d08-4a33-a029-560d6b4f25f9) provide garment sizes only. They cannot establish Daniel’s face, groom or rig. The indexed short side-part groom listed support through UE 5.8. No UE 5.9 binding was verified.
- [OF Studio’s formal set](https://www.fab.com/listings/8e906437-c84f-41a3-8060-0152bdc9d1b4) most closely matches the requested coat, waistcoat and high collar. The listing led to licence selection and purchase. No free grant was verified. The [formal trousers](https://www.fab.com/listings/cf13337f-fba0-46c9-85ef-a71db91f2c6d) were also gated.
- [Epic’s Chelsea boots](https://www.fab.com/listings/b910abee-3189-4396-9bd2-d8ce57b7bb88) were listed free with four body levels of detail. Entitlement, sole profile and ankle fit remain unverified. The [bowler](https://sketchfab.com/3d-models/bowler-hat-3c3f5bfb98284924a70cf410ab532bc9) and [old leather bag](https://sketchfab.com/3d-models/old-leather-bag-45fccda8e74a4127b6a5c660dd1a86dd) had indexed attribution labels. Direct access failed, so licence versions and suitability remain open.
- [Herringbone](https://polyhaven.com/a/poly_wool_herringbone) and [stitched leather](https://ambientcg.com/view?id=Leather034B) are surface references. They supply no fitted geometry. The modern wool blend also limits historical fidelity.

The scout consulted [John Patrick’s Edinburgh High Street, about 1890](https://www.nationalgalleries.org/art-and-artists/29868/high-street-edinburgh-about-1890) for street context and the [Fashion Institute of Technology menswear survey](https://fashionhistory.fitnyc.edu/1890-1899/) for the upright collar, waistcoat and trouser silhouette. C guides the soft shoulders, compact brim, half-belt and strap from right shoulder to left hip. The previous view reverses the strap. Both figures occupy roughly three-fifths of the frame height, so preserve the lens when testing fit.

## Offline preflight review

The read-only review covered the report, source register, [project instructions](../../../AGENTS.md), [Unreal-only skill](../../../.agents/skills/detective-city-development/SKILL.md) and [character checks](../../../.agents/skills/detective-city-development/references/characters.md). The first reviewer reported GPT-6, the authors’ family. A separate GPT-5 Codex reviewer confirmed the offline findings. **The preflight passed.** The review covered option B only.
