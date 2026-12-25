# Reference library and Shadow workstation

Phase 0 snapshot, 25 December 2026. The original review indexed 222 local records and 676 URL occurrences including duplicates. The links below identify the source material by purpose. Local paths, raw logs, failed recordings and the full Windows registry inventory stay private. The public lists contain engine-relative paths.

## Art direction and continuity

- [C · Dusk street](../Edinburgh/C.png) sets the target for weight, worn wet stone, localized amber light and atmospheric depth. [A · Clockmaker Street](../Edinburgh/A.png) informs street proportions and camera height. [B · Castle Market](../Edinburgh/B.png) informs crowds and market staging in another location.
- [Arabic manuscript](../Edinburgh/Detective-City-The-Last-Bell-Expanded-AR.html), [case](../Edinburgh/Case.md), [game design](../GAME_DESIGN.md), [architecture](../ARCHITECTURE.md), [decisions](../DECISIONS.md), [hackathon brief](../HACKATHON.md) and [roadmap](../AAA_PRODUCTION_ROADMAP.md). Story files include spoilers.
- [Edinburgh studies](../Edinburgh), [Daniel study](../Edinburgh/DC023), [controller tests](../../tools/DC025/Movement), [DC026 baseline](Audit/DC026.png) and [DC027 settled view](Audit/RainLater.png).
- [Project rules](../../AGENTS.md), [development guide](../../.agents/skills/detective-city-development/SKILL.md) and [specialist guides](../../.agents/skills/detective-city-development/references) cover sourcing, Blender, Unreal, characters, Niagara, Band and review.
- Historical research and license records are evidence of earlier work. Check current rights before reuse. No new asset search was commissioned in Phase 0.

- Recorded period photographs from National Galleries of Scotland include [Cowgate, 1871](https://www.nationalgalleries.org/art-and-artists/29874) and [High Street, circa 1890](https://www.nationalgalleries.org/art-and-artists/29868). Use for observation only. No rights to incorporate them inferred.
- For each future category share one search covering [Fab](https://www.fab.com/), [Quixel Megascans](https://www.fab.com/sellers/Quixel), [Poly Haven](https://polyhaven.com/), [ambientCG](https://ambientcg.com/) and [Sketchfab](https://sketchfab.com/). Revalidate creator, cost, license, attribution, modification and distribution terms item by item.

### Asset research

Review the shared registers for [DC021](../../tools/DC021/Scans/coverage.json), [DC022](../../tools/DC022/Scans/coverage.json), [DC023](../../tools/DC023/Scans/coverage.json), [DC024](../../tools/DC024/Scans/coverage.json), [DC025](../../tools/DC025/Scans/coverage.json), [DC026](../../tools/DC026/Scans/coverage.json) and [DC027](Audit/DC027-sources.json). Of the last 70 entries, 39 were blocked, 12 missed, 13 were candidates, four were previous downloads and two were new. The later integration used Rock 01 for stone and Leaking001 for masonry staining. The latter is a static mask. Treat a catalog match, acquisition, import and visible result as separate checks.

## Workstation and tools



| Layer | Evidence and possible use |
|---|---|
| Hardware | Windows 11 Home 10.0.26300, EPYC 7543P guest allocation 4 cores / 8 threads, about 28 GiB visible RAM, RTX A4500 20,470 MiB driver 565.90, about 365 GiB free on C at inventory.  |
| Engine | Unreal Engine 5.9.0 CL 61469031. UnrealEditor game mode verified. [Win64 inventory](Audit/UEExecutables.csv) enumerates 37 Win64 executables including Unreal Insights. [Plugin inventory](Audit/UEPlugins.csv) lists 961 descriptors. A descriptor indicates files present only. |
| Project | MuirPreview.uproject explicitly enables MetaHumanCharacter, PythonScriptPlugin and EditorScriptingUtilities. Current rendering evidence is in [the diagnostic report](TECHNICAL_BLOCKERS.md). Existing C++ controller, CSV profiling, console diagnostics and native screenshots are usable. |
| Installed candidates | Control Rig, IK Rig, Pose Search, Motion Warping, Chaos Cloth, Hair Strands and MetaHuman tools for bodies and contacts. PCG, Modeling Tools, Water, Niagara and Fab for environment work. Live Link, MassAI and Movie Render Pipeline require separate setup checks. Offline rendering cannot substitute for gameplay evidence. |
| Engine techniques to evaluate | Material layers and decals for localized wear, TSR motion stability, post-process exposure, sky and fog controls, Lumen reflections and shadow diagnostics. Hardware ray tracing, Path Tracer, Substrate, motion matching databases and crowd simulations are not signed off. See the skill's unreal.md, niagara.md and characters.md for tests. |
| Creation and build | Blender 5.3.1, Visual Studio Community 2022 17.14.47, MSVC 14.44.35207, Windows SDK 10.0.26100.0, Python 3.12.10, Node 26.15.1, FFmpeg 9.1, Epic Games Launcher. Engine-bundled DotNet 10.0 directory exists. A global dotnet command was unavailable. |
| Coordination | Band 0.7.0, Codex Desktop package 26.1218.6710, Codex CLI 0.180.0, Git 2.56.1.windows.2 and GitHub remote. The local inventory counted 167 installed entries, including subcomponents. Installed legacy tools do not change the Unreal-only decision. |

No paid entitlement, additional dependency or rendering change is assumed.



Other recorded tools include Audacity 4.0.2, Visual Studio Code 1.151.1 and GitHub CLI 2.108.0. Unity 6000.7.1f1 belongs to the historical comparison. Current development uses Unreal only.

## Practical evaluation

| Area | How to test |
|---|---|
| Geometry and materials | Check Nanite coverage, surface scale and edge detail. Use Blender copies for measured modifications. Compare decals and material layers for wear and water. Substrate is off. |
| Light and air | Inspect Lumen GI and reflections off axis, VSM caster coverage and fog separation. Lock exposure for comparisons. Retest hardware RT only in an authorized isolated study. |
| Weather and image stability | Check Niagara rain beneath shelter and over puddles. Look for TSR ghosting around silhouettes. Confirm live particles and measure cost independently. |
| Character and cloth | Check MetaHuman identity, Hair Strands and LODs, Control Rig and IK Rig contacts, Chaos Cloth deformation and Live Link capture readiness. Pose Search needs a motion database. Motion Warping needs suitable animations. |
| Environment | Consider PCG for reproducible scatter, MassAI for routines and Modeling Tools for geometry. Test Water only where justified. Protect all clues, collisions and routes. |
| Profiling and delivery | Use Insights, GPU timing, CSV profiling and Niagara debugging. FFmpeg recorded the window. Path Tracer or Movie Render Pipeline studies must remain separate from actual play. |
