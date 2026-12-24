# Decisions

## Recorded decisions

| Date | Decision | Rationale |
| --- | --- | --- |
| 20 Dec 2026 | Phase 1 covers research and documentation. | This is the scope set by the user. Game implementation, stack selection and external project setup are deferred. |
| 20 Dec 2026 | Use the official event instructions for event-specific deliverables. | The organizer's platform rules defer to the event page. See [the submission checklist](HACKATHON.md#4-submission-requirements). |
| 20 Dec 2026 | Leave scoring weights and the ElevenLabs grant amount open. | The weights are unpublished in the reviewed event rubric, and two organizer-linked sources give different grant amounts. See [the research record](HACKATHON.md). |
| 20 Dec 2026 | The user approved the Detective City concept. | Exploration and character routines are part of solving the case. Witness confrontation fits as one investigation technique in the wider city. |
| 21 Dec 2026 | The user chose the exhibition hall as the hub for the first neighborhood. | Separate passages to the café and office give the first player a clear landmark and preserve both investigation routes. [Blockout sketch](PLAN.md#blockout-sketch) |
| 22 Dec 2026 | DC-007 adopts all three [Edinburgh studies](Edinburgh/README.md) for The Last Bell. Start on Clockmaker Street with horse-drawn transport. Preserve the existing Web case and harbour separately. | The player can follow the clock tower, market and closes through one fictional city. Test the first street on the 4 GiB GTX 1050 before expanding. |
| 24 Dec 2026 | Use Unreal Engine 5.9 exclusively for new development, starting with [DC-016 Old Town](Edinburgh/DC016/README.md). Preserve prior Unity work and both engines’ comparison evidence. | The owner selected one production engine. DC-015 left exposure and timing differences unresolved, so this decision carries no comparative benchmark claim. |
| 24 Dec 2026 | Derive [DC-017 Rainy Close](Edinburgh/DC017/README.md) from the corrected Old Town map. Keep the 11-second camera route and preserve the original level. | The owner requested Clockmaker Street’s composition with the cool, rainy dusk of Old Town Alleys. Matching the camera poses makes it possible to judge the paving, glare and visibility of the seal and face. |
| 24 Dec 2026 | Build [DC-018 Bell Close](Edinburgh/DC018/README.md) as a separate Unreal 5.9 level using an original Blender bridge. Preserve Rainy Close and the 1080p route. | The owner chose [Old Town Alleys](Edinburgh/C.png) as the target for the arch, side stair and bell silhouette. Use local lighting and material changes and check the existing renderer for visible benefits and cost. |
| 24 Dec 2026 | Make one [DC-019 Gaslight Close](Edinburgh/DC019/README.md) environment pass on the same street. Keep Bell Close intact and reuse the camera route. | Matching the framing isolates the changes to puddles, reflected gaslight, masonry, smoke and the watchmaker’s display. The owner reserved the live launch for Desktop. |
| 24 Dec 2026 | Stage [DC-020 Watch Close](Edinburgh/DC020/README.md) as a separate street-level view, preserving Gaslight Close and its 11-second route. | Moving closer lets Daniel, the delivery and the watch window frame the arch as in reference C. Keeping the original map preserves the comparison and the clue close-ups. |
| 24 Dec 2026 | Create [DC-021 Clockmaker Court](Edinburgh/DC021/README.md) from Watch Close as a separate editable 10 × 15 m study. Keep the hero camera fixed and store source scans locally. | The matched view makes changes to the paving and shopfront easier to judge. Separate elements let artists adjust the lantern, display and joinery independently. |
| 24 Dec 2026 | Keep the court and lens fixed for [DC-022 Rain Court](Edinburgh/DC022/README.md). Isolate the street changes and Niagara rain in a new level. | The original map preserves the comparison. Two timed views from one pose help distinguish falling rain from moving puddle reflections. |
| 24 Dec 2026 | Require a genuine MetaHuman for [DC-023 Daniel](Edinburgh/DC023/README.md). The owner chose option B. Desktop installed free Creator Core Data and limited Band to local inspection and reporting. | Core Data supplies presets. Fitting a Victorian wardrobe needs the actual body and skeleton. Keep Rain Court intact and stop before rig requests, texture synthesis, cloud transfers or any substitute. |
| 24 Dec 2026 | Resume [DC-023](Edinburgh/DC023/README.md) under option A at `75e6d1d`. Permit only official Epic MetaHuman rigging and texture synthesis for one fictional Daniel based on a stock male preset. | All 29 presets lacked the sources required for offline assembly. Use an isolated project and fit original clothing to the measured body. Desktop handles authentication. No other uploads, purchases, credential handling or new terms are authorized. |
| 24 Dec 2026 | [Hold sign-in and any retry](../tools/DC023/Character/Recovery.md) after the editor exited during authentication. Preserve Daniel and all evidence. | UE can transmit before sign-in and resend afterward. Reconcile any existing job first. A retry requires positive evidence of no previous submission and explicit Desktop coordination. Continue garment construction separately. |

## Decisions for later phases

| Decision | Resolve when |
| --- | --- |
| Final case, minimum playable scope and time target | After the case paper playtest |
| Runtime AI provider and ElevenLabs award entry | Technical feasibility and AI integration reviews |
| Client language, target platform, backend and delivery method | Technical feasibility review |
| Durable storage | When a confirmed save or hosting requirement calls for it |
| Project license and asset distribution approach | Before making the repository and demo public |

For each new decision, record the date, outcome, alternatives considered and the reason for the choice.
