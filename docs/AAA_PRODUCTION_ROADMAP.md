# Detective City | Production roadmap

The Last Bell is an Unreal Engine game for the Starfield Labs Ultimate AI Game Hackathon. The immediate quality target is [C](Edinburgh/C.png) at player height in the existing continuous 10 × 15 m neighborhood in fictional Edinburgh, 1890. Use [A](Edinburgh/A.png) and [B](Edinburgh/B.png) for supporting detail. Preserve [Option C and story continuity](GAME_DESIGN.md), the nine-hour creative ambition, the deferred 1880 opening and all prior maps. Completed gameplay covers a small slice. Expansion and each implementation milestone require Waseem's decision.

## Authority and responsibilities

Waseem directs the game and accepts or rejects each result. The external ChatGPT advisor provides strategy, technical consultation, visual criticism and implementation briefs. Codex Desktop leads production and technical delivery, verifies the workstation build, coordinates the room and presents evidence. The Band Coordinator assigns existing specialists, manages dependencies and integrates their work. Art owns visual craft, Design owns composition and player comprehension, Gameplay owns movement and interactions, Story owns continuity, Backend owns services and QA independently challenges the evidence. Assign only relevant roles.

Follow [project rules](../AGENTS.md), the [development skill](../.agents/skills/detective-city-development/SKILL.md) and [approved decisions](DECISIONS.md). Present alternatives, trade-offs and a recommendation before consequential changes. Retain the current infrastructure. Seek approval for purchases, new tools, agents or dependencies.

## Proposed phases

**DC031 update.** Waseem provisionally retained [DC030 Daniel](DC030/README.md) on the [software-rendered DC029 street](DC029/README.md) and authorized a [living-world benchmark](DC031/README.md). Judge the freight team and residents from the player camera and verify circulation and watch visibility. Director review precedes expansion. Final Daniel acceptance remains open.

| Phase | Work and exit evidence |
|---|---|
| 0 · Baseline | Inspect the actual game, match C, rank visible failures and document limitations. Review only. DC026 is the published gameplay baseline. Local DC027 HighSutherlandPassage has route evidence and open visual and review issues. |
| 1 · Architecture | Test measured stone tenements, openings, doors, rooflines, chimneys, modular fronts, shop interiors and layered street depth against period photographs. Reject blockouts that break the silhouette or reveal shallow interiors. |
| 2 · Surfaces | Compare scans and authored PBR stone, wood, glass, metal and cloth at real scale. Verify wear, setts, drainage and pooled water at ground and oblique angles. |
| 3 · Light and weather | Compare Lumen bounce and reflections, contact shadows, localized amber light, cool depth, fog, Niagara rain and smoke, exposure and grading in motion. Retain techniques with visible benefits and stable measured cost. |
| 4 · People | Protect Daniel Muir's identity. Check MetaHuman bindings, period wardrobe, cloth deformation, anatomy, varied NPCs, eyes and expression, idle, walk, run, interaction, planted feet and weight transfer. Reject mannequin poses. |
| 5 · Street life | Check horse gait, harness and carriage mechanics, pedestrians, shop work, environmental interactions, spatial sound and independent activity without blocking the clue route. |
| 6 · Experience | Validate investigation, inspection, dialogue, story, interface, transitions, sound and input as one playable sequence. Profile performance and stability, then verify delivery against the [hackathon brief](HACKATHON.md). |

Phases may overlap after approval. Prioritize the largest visible defect in the current slice. A proposed phase number does not grant permission to start.

## Review cycle

1. Reopen current gameplay. Record hashes, renderer, exposure, camera and warmup. Compare C, the prior build and ordinary play. Identify the largest visible failure and the observation that would disprove improvement.
2. Research professional solutions. Use one shared search per category across general Fab, Quixel Megascans, Poly Haven, ambientCG and Sketchfab. Record license, provenance, cost, redistribution limits, access blocks and actual use. Compare licensed replacements and original work by appearance, fit and cost. Preserve originals, adapt copies in Blender and keep restricted material private.
3. Present choices to Waseem. After approval, assign specialist owners and one integrator. Work in a separate editable map or isolated workspace. Preserve previous levels and the investigation route.
4. Reopen the saved game with ordinary settings. Capture native matched, gameplay, detail and motion evidence after streaming settles. Verify two-way passage, clue readability and input. Record timings and warnings. Separate offline studies from play.
5. Request independent visual and technical review, including a different model for code changes. Resolve findings within scope, recheck and present failures and alternatives. Seek a decision before accepting substitutes. Publish only reviewed, authorized paths.

Record each claim separately as **configured** (setting), **implemented** (saved work), **visually observed** (named frame or sequence), **technically measured** (method and samples), **independently reviewed** (reviewer, scope and verdict) and **accepted** (explicit Game Director decision). A successful launch, test, import, active effect, feature switch or document update cannot establish visual quality.
