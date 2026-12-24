# Unreal rendering and gameplay checks

Identify the installed engine, supported renderer and actual project settings. Consult matching engine sources or official documentation when uncertain. Select the smallest relevant test. Preserve baseline settings and seek a choice before global migrations, new dependencies or changes in scope.

| Technique | Purpose and acceptance check |
| --- | --- |
| Nanite | Inspect enabled opaque scan meshes in Nanite visualization and verify silhouette and fallback. |
| Lumen GI | Check bounce in the lane with exposure locked and inspect the Lumen scene for leaks. |
| Lumen Reflections | Compare wet paving and glass while moving off axis. Disclose authored highlights. |
| Hardware Ray Tracing | In an approved comparison verify the active hardware path, then compare noise and GPU time at equal resolution. |
| Virtual Shadow Maps | Check feet, reins and small casters in motion. Record overflow warnings and affected areas. |
| Niagara | Reopen the saved system and verify live particles, change over time, bounded spawning and shelter. |
| Volumetric Fog | Check separated depth planes with readable faces, signs and clues. |
| Sky Atmosphere | Match dusk direction and sky luminance against lamps at locked exposure. |
| Material Layers | Inspect actual layer assets and masks for dry, damp and pooled areas. Distinguish hand-blended shader graphs. |
| Decals | Localize runoff, repairs and dirt. Check projection onto moving silhouettes and seams. |
| Substrate | Test glass or wet wood in isolation after approval for any required migration. Check shading, compilation and cost. |
| PCG | Use deterministic seeds for relevant scatter. Rebuild and verify paths and evidence stay clear. |
| MetaHuman | Where licensed and appropriate inspect period styling, skin, hair and LOD transitions at play distance. |
| Control Rig | Check hand, rein and foot contacts throughout the pose or movement. |
| Motion Matching | Test starts, turns and stops for foot sliding with the actual animation database. |
| TSR | Inspect moving silhouettes, rain trails and ghosting at documented internal and output resolutions. |
| Post Process Volume | Inspect priority, bounds and camera overrides. Compare exposure transitions and avoid blown lamp cores. |
| Path Tracer | Use an approved offline matched reference for lighting. Identify unsupported effects and keep separate from runtime results. |

For each relevant row record configuration, observed effect, evidence path, measured cost if available and limitations. Mark untested items explicitly. A global switch alone establishes configuration.
