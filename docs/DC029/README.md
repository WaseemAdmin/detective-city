# DC029 | Dusk at the watchmaker’s shop

[Reference C](../Edinburgh/C.png) · [DC028 foundation](../DC028/README.md) · [Technical implementation](../../tools/DC029/) · [Workstation and references](../Phase-00/REFERENCES_AND_TECH.md) · [Plugin inventory](../Phase-00/Audit/UEPlugins.csv)

## Review the street at player height

**Keep the corrected B study for inspection. Visual acceptance remains open.** Ordinary play now shows the watchmaker’s name, lower stair, upright casks, warmer stone around the lamp and shadows beneath the carriage. The central paving still repeats, the dark coat loses detail, and a straight band below the arch interrupts the uphill transition. The left boot appears to float in the opening pose. The character, steed and pedestrians retain their earlier limitations.

| Independent assessment against C | Third person | Opening camera |
|---|---:|---:|
| Band QA | 6.3 | 6.5 |
| Band Design | 6.5 | 6.4 |

GPT-5.6 Luna rated the corrected environment **6.1/10** across the player, opening and low road views. It found better lamp placement, stair clearance and wet highlights but flagged shadow detail, paving repetition and glossy joinery. The reviewers disagree on the threshold. No combined score is inferred. The separate code review prompted explicit renderer and lens checks. The final review confirmed the preserved collision and corrected transform.

The director retained DC028 B as the foundation. The advisor’s earlier qualitative ratings were 4.2/10 for DC027 environment, 5.2 for DC028 and 4.5 for overall graphics. This study asks whether lighting and materials alone can bring the existing street to 6.5/10 in ordinary play. Environment and overall graphics are separate judgments.

![Ordinary third-person camera, A on the left and B on the right](PlayPair.png)

| View | A · unchanged DC028 B | B · DC029 | Side by side |
|---|---|---|---|
| Third person | [A](A/Play.png) | [B](B/Play.png) | [Player](PlayPair.png) |
| Opening camera | [A](A/Matched.png) | [B](B/Matched.png) | [Street](MatchedPair.png) |
| Low road | [A](A/Road.png) | [B](B/Road.png) | [Water and paving](RoadPair.png) |
| Watchmaker | [A](A/Facade.png) | [B](B/Facade.png) | [Timber, glass and interior](FacadePair.png) |
| Fascia | [A](A/Sign.png) | [B](B/Sign.png) | [Lettering](SignPair.png) |
| Looking uphill | [A](A/Bridge.png) | [B](B/Bridge.png) | [Atmosphere](BridgePair.png) |
| Ground contact | [A](A/Contact.png) | [B](B/Contact.png) | [Boots and wheels](ContactPair.png) |

Only the side-by-side layouts join images. The camera in Play follows the ordinary controller. Matched holds the investigation test’s opening camera. The other five views reposition the diagnostic camera inside the running game. All stills use a fixed simulation step to align the pose. C is artwork with an unknown lens.

## Why the original street looked flat

An editor survey found 70 point lights. Of these, 69 did not cast shadows and all had zero contact length. Two of three directional sources filled the street without shadows. The main directional light had a specular scale of 0.015. The scene had sky illumination and exponential height fog with a 592 cm start distance. No post-process volume appeared in the survey. The controller overrides exposure on the active camera. These are plausible contributors to weak grounding and broad fill. The combined comparison cannot assign a causal weight to each one.

## Measuring the comparison

Unreal Engine 5.9.0, DX12 SM6, RTX A4500 and 1920 × 1080 game output. The unchanged controller sets horizontal FOV to 84.342° outside inspection and uses manual exposure bias −10 with physical camera exposure disabled. The comparison checks the controller binary, lens code, CSV camera vectors and 23 runtime settings. Automatic screen percentage and resolution quality both report 0, with dynamic resolution disabled. Internal pixel dimensions remain unconfirmed.

Each still has a 520-frame CSV starting at game frame 641. The timing window uses 400 frames beginning at CSV offset 40 and ends before screenshot readback. The image is requested at frame 1101. Residency checks use requested streaming data and pending stream-in bytes around capture. Frame times are wall-clock measurements under a fixed simulation step. Mean throughput is 1000 divided by mean frame time in milliseconds. A standing view cannot establish sustained frame rate along the route.

## Changes in B

| Element | Implementation |
|---|---|
| Dusk | The shadow-casting directional source points down at 64° to clear the roofs with a soft 5.8° angle. Secondary intensities fell from 2980 and 1720 to 1160 and 815. Sky Light intensity fell from 1.63 to 1.54. This is an art-directed rig. The scene has no measured physical sky calibration. |
| Shop and lanterns | A broad 2670 K rectangular window light now casts dynamic shadows across a 611 cm radius. Interior sources moved away from the joinery. The lantern mantle uses a warmer emission gradient. Existing glass remains. Only one point light casts shadows. |
| Depth and contact | The key and window use contact lengths 0.105 and 0.062. Fog density fell from 0.146 to 0.128 and the start moved to 791 cm. The editor confirmed volumetric fog on the actual actor. Sky Atmosphere and the default film response remain in place. |
| Stone | Retained the scanned road mesh and mapping. Height and a varying drainage threshold feed roughness, albedo and normal strength. Lower joints collect water before stone crowns. The same paving shader now spans both flagstone sets. Wetness is authored, without a fluid simulation or painted reflections. |
| Shop and stairs | Four timber finishes reduce gloss and red saturation. Existing brass glyphs use a vertex offset to clear the trim over a new fascia. The pavement barrels moved downhill. The first pass compressed three casks vertically. After review, the final map uses uniform 81% scale and a grade-aligned shift within the original freight footprint. Collision remains unchanged. |

These edits reuse the [DC028 asset register](../../tools/DC028/Scans/coverage.json). No new acquisition, character replacement or neighborhood extension. Only scripts, measurements and rendered evidence are published. Editing the Unreal map requires the private project, source packages and prior toolchain.

## Real-time lighting evidence

The software build uses TSR, Lumen GI and reflections, mesh distance fields, Nanite, virtual shadow maps, sky atmosphere and volumetric fog. Shadow, reflection and GI scalability are at level 3. Substrate and VSync are off. No frame cap is configured. The game enumerated reflection, diffuse probe and fog scattering resources. Allocation supports the configuration evidence but cannot prove accurate indirect bounce or attribute each reflection to a specific tracing path. The hardware Lumen preference alone does not enable hardware ray tracing.

| Camera | Mean FPS | Frame median / p95 (ms) | GPU median / p95 (ms) | Local GPU memory median (MB) |
|---|---:|---:|---:|---:|
| A third person | 47.79 | 20.43 / 25.85 | 12.14 / 12.98 | 4,035 |
| B third person | 47.75 | 20.61 / 25.60 | 13.27 / 14.28 | 4,098 |
| A opening | 50.64 | 19.59 / 23.96 | 11.17 / 12.06 | 3,583 |
| B opening | 56.19 | 17.68 / 20.48 | 12.49 / 13.73 | 3,709 |

Both standing third-person samples had zero frames over 33.33 ms. The GPU cost increased in both views. The small sample and changing host load preclude a general speedup claim. Local GPU memory is the engine counter, not the board’s installed capacity.

In the Play PNGs, a central road rectangle (50–65% across, 76–98% down) has median encoded luma 55.1 in A and 60.9 in B. Its 99th percentile rises from 76.0 to 90.6. These are weighted RGB values on a 0–255 scale, not physical luminance. The bright amber response is still concentrated toward the drain. The center lacks the irregular pools seen in C.

## Motion and investigation

[Continuous Unreal gameplay recording · 42 seconds](https://raw.githubusercontent.com/WaseemAdmin/detective-city/main/docs/DC029/Gameplay.mp4)

The silent Windows Graphics Capture recording follows a simulated walk, inspection and return at real-time speed. The 2400 × 1350 capture surface was encoded at 30 fps. The game requested 1920 × 1080. Startup streaming, automatic screenshot pauses and the shadow warning are visible. An earlier recording attempt timed out at the first turn. A separate run with the NoMouse flag reached step 26 and supplied this file. The cause of the earlier heading mismatch is unconfirmed.

The real-time passage test stopped at both jambs, reached the bench, rejected F at 877.38 cm and opened and closed the watch at 149.61 cm. The test log recorded PASS at step 26. [Workshop](B/Workshop.png) · [Watch](B/Watch.png) · [Return](B/Return.png)

The 900-frame window starts at game frame 161 and ends just inside the workshop. It covers part of the automated trip. The complete route and the later movement trials ran beyond this window. Mean throughput was 47.61 fps, median/p95 frame time 18.94/22.99 ms and GPU time 13.26/14.87 ms. Local GPU memory peaked at 4,321 MB. Streaming was settled for 721/900 frames. Requested data fell as low as 59.13% as the camera moved.

Six frames exceeded 33.33 ms. The first profiler frame took 48.49 ms. The five largest stalls (360–445 ms) immediately followed automatic screenshot requests at the entry, both jambs, threshold and workshop. This timing implicates capture overhead but does not isolate its cost. The average clears 30 fps. Uninterrupted frame pacing under manual input is unproven.

The virtual shadow map non-Nanite marking queue overflow recurred across the A and B game runs. The diagnostic points to large shadow coverage by non-Nanite meshes. No individual offending caster has been isolated. Material compilation succeeded in the reopened game logs. An optional editor MCP listener reported a local port conflict during the build. It did not prevent the saved game from reopening.

Band Gameplay independently checked 17 gameplay inputs, 31 blockers, the 34.84 m walk over 1,926 samples and all 35 simulated control trials. The 61 inbound and 66 outbound doorway samples were clear. Threshold and exit still crop a boot. Straight interpolation near the hinge suggests a possible 0.45 cm overlap between samples. Physical sole contact and oblique entry remain unverified.

After recording, Desktop verified all 3,975 protected records and 13 entries in the correction manifest. The earlier DC027 and DC028 levels remain available. No wider reconstruction has started.

## Hardware comparison C · rejected

[Same camera in B](B/Play.png) · [Hardware tracing in C](C/Play.png)

Variant C uses a temporary hardware ray tracing override on the identical corrected map. Both the renderer and ray tracing shader logs confirmed enablement. Resident ray tracing geometry rose from 0 to 64.68 MB. The back of Muir’s head turned unnaturally pale, reproducing the earlier character issue. The skin cache was enabled. No material compile failure was logged. The change persists at capture with streaming settled. These checks narrow the symptom to this rendering comparison without identifying the faulty shader or asset.

Only 338 of the original 400 C timing frames were settled. Discard that mixed window for comparison. At identical CSV offsets 400–439, all 40 frames in both views had 100% requested data with zero pending. Median frame time was 20.35 ms for B and 24.68 ms for C. GPU medians were 13.01 and 13.12 ms. Local GPU memory medians were 4,098 and 4,185 MB. The short window cannot establish sustained speed. The visible character defect alone rules out C for play. No path-traced render was used.

[Software settings](B/Renderer.json) · [Hardware settings](C/Renderer.json) · [A measurements](A/Summary.json) · [B measurements](B/Summary.json) · [C mixed-window measurements](C/Summary.json) · [Media checksums](SHA256.txt)
