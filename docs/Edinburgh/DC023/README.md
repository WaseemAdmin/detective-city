# Daniel in 1890 · DC-023

## Option A · Daniel in isolated staging

The owner resumed DC-023 at `75e6d1d` and authorized Epic’s official MetaHuman rigging and texture synthesis for one fictional Daniel derived from a stock UE 5.9 male preset. This supersedes the earlier offline restriction for those two operations only. No personal photographs, additional character or project submissions, credential handling, new terms or paid services are authorized. Desktop handles any sign-in.

The UE lead owns the private project under `C:\Hackathon\DC023\Stage`. The Blender specialist owns the separate wardrobe work area. The team reused the [45 catalog checks](#source-report) and built original adjustable garments. No catalog asset was downloaded, imported or used. Bruce came from the locally installed Creator presets.

### Editable character saved, authentication interrupted

The [staging launcher](../../../tools/DC023/Character/stage.py) verified the Rain Court hash and created a separate UE 5.9 project. The [Creator script](../../../tools/DC023/Character/daniel.py) copied the stock Bruce preset into `/Game/Characters/Daniel`. The saved `Content/Characters/Daniel.uasset` is 9,562,065 bytes, SHA-256 `34bdf397fe6c4d9e9431db91f371ffa5d7e03b2c4bebee28b2547e565a67f423`. This is an editable starting character. No fitted or assembled Daniel has been verified.

| Private record | Verified event |
| --- | --- |
| `Creator.log` line 2881 | The Bruce copy was saved before rigging. |
| Line 2932 | The editor entered the auto-rig workflow for joints and blend shapes. |
| Lines 2975 and 2978–2979 | Epic authentication required browser continuation. Desktop reported that the editor exited during authentication. |
| Line 3063, the last entry | `authorization_pending` at the end of the session. No completed rig was verified. |
| Stage directory | `AutoRig.started` exists. The script creates it before calling the API. It cannot prove a remote job was accepted. No texture request marker was present. |

**Hold sign-in and service retries.** Under the installed `MetaHumanSDK/Source/MetaHumanSDKEditor/Private/Cloud` folder, `MetaHumanARServiceRequest.cpp` lines 215–219 and 234–237 show the network path and POST payload. `MetaHumanServiceRequest.cpp` lines 356–360 and 417–434 show that the engine may send the request before login and reissue it after authentication. The local log does not establish whether Epic accepted a job. An interrupted login is insufficient evidence of zero submission.

Keep the log, markers and character private. Do not reuse the previous login link, rerun the initial launcher, duplicate Daniel, delete a marker or trigger a service from the editor. If a job exists, reconcile its existing result. A retry requires confirmation that no previous submission occurred and explicit coordination with Desktop.

The [offline diagnostic](../../../tools/DC023/Character/reconcile.py) matched the original hashes for the project, character, invocation marker and private log. It found six pending events and no rig save, texture request, texture save or assembly save. An exit code of zero confirms the evidence snapshot only. The [recovery guide](../../../tools/DC023/Character/Recovery.md) separates offline checks, visible inspection and conditional future steps.

### Visible inspection only

After coordination with Desktop, the project can be opened in a visible editor without executing either script. Select **Content → Characters → Daniel**. Leave rigging, texture download and assembly untouched.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' 'C:/Hackathon/DC023/Stage/DanielStage.uproject' -NoLiveCoding -nop4 -NoAnalytics
```

Independent GPT-5 Codex review of `stage.py` (`8008d60d3d32`) and `daniel.py` (`81a88ea5b491`) passed manual inspection only. Script reruns and service retries remain blocked. There is no assembled-character launch command.

### Adjustable wardrobe

The [Blender construction notes](../../../tools/DC023/Wardrobe/README.md) cover the ten centimetre inputs, pattern rules and test command. The shirt, waistcoat, vented greatcoat, high-rise trousers, ankle boots, felt bowler and gusseted bag are adjustable. The strap runs from the right shoulder to the left hip as in [C](../C.png).

The wardrobe specialist ran [two garment-only tests](../../../tools/DC023/Wardrobe/check_pattern.py) in Blender 5.3.1. Each generated 148 parts, 36 double-skin shells, 98,488 triangles and 13 preview finishes. The four sleeve cap seams matched within 0.01 mm. The tests detected no crossings within individual parts. Neither set of measurements represents Daniel. Layer clearance, fit, skin weights and Unreal materials remain unverified.

### Independent review and preservation

The GPT-5 Codex reviewer passed the GPT-6 authors’ offline recovery check (`reconcile.py` at `da472190bdb4` and `Recovery.md` at `357a383d9233`) and six wardrobe scripts for construction only. Service actions and character acceptance remain blocked. The coordinator verified that missing or changed evidence returns a hold without exposing private text, that the measurement validator rejects seven invalid cases and that all nine Python files compile. All 593 protected baseline files matched.

### Fit and view checks

These are the remaining acceptance checks. There is no verified rest mesh, fitted outfit, portrait, full body or matched street capture for DC-023.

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
