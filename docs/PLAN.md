# Detective City Project Plan

**Concept approved** 20 December 2026. Detective City is the working title for an original investigation game set in a living city. The user reported that the local station demo works and approved the station hub for the first neighborhood.

**Official submission cutoff** 31 January 2027 at 22:59 UTC, 23:59 Warsaw time, or 1 February 2027 at 00:59 Jerusalem time. The dates below are proposed project milestones. [Official dates](HACKATHON.md#5-official-dates)

## Where to start

Start with the **case, its people and a paper playthrough**. First write what actually happened, who knows each fact and how the player can discover it. Then build the investigation rules behind the smallest playable loop. Connect those rules to the game client before adding live AI. Keep the first case in versioned data files and the prototype session in memory. Decide whether to add durable storage after identifying what needs to survive a restart or a deployment.

The first handoff is a case sheet with the hidden timeline, a map of the evidence, character knowledge, two solution paths and the final deduction. A draft case is available in [GAME_DESIGN.md](GAME_DESIGN.md#first-case-draft).

## Hackathon scope

Build one compact, walkable neighborhood with three distinct locations and one complete case, aiming for an 8–12 minute first playthrough. Plan for up to five characters and build the first version around three who drive the case. Give those characters a short routine or a scripted interaction the player can observe. Use placeholder visuals until the game is playable end to end. [Game design](GAME_DESIGN.md)

**Core loop** Explore the neighborhood → notice evidence or a character's behavior → question people and review findings → submit a deduction supported by evidence → see the outcome and restart.

**Release scope** Include movement and interaction, readable notes and evidence, two discoverable routes to the solution, free-text questioning with character-specific AI replies, and a fallback that preserves case-critical clues. The official event permits AI-assisted development without runtime AI. Live dialogue is a project design target because it lets players express their own suspicions. [AI use in the event](HACKATHON.md#10-ai-assisted-development-versus-ai-in-gameplay)

**Expansion after the demo is stable** Consider additional characters and routines, linked cases, a larger neighborhood and longer-term relationships. A second district, vehicles, multiplayer, accounts and an open-ended city simulation belong to later versions.

## First neighborhood milestone

Use the **exhibition hall**, **café** and **station office** from the revised watch case. The user chose the station hub, with a separate passage from the hall to each destination. [First case design](GAME_DESIGN.md#first-case-draft)

| Layout option | Player experience | Trade-off |
| --- | --- | --- |
| **Short loop** | Start at the exhibition hall. A street segment leads to the café, and a clearly signed passage connects back through the station office. The player can decide which lead to follow first and revisit people without retracing the entire route. | Stronger feeling of a walkable neighborhood. It needs an extra connection and clear sightlines so the player stays oriented. |
| **Station hub** | The exhibition hall is the landmark. One short branch leads to the café doorway, and another leads to the station office. Both are accessible from the start. | Fastest to build and easiest to navigate. Returning through the hall more often makes the map feel smaller. |

### Blockout sketch

```text
           [Café / owner]
                  |
           North passage
                  |
  [Exhibition hall / start] -- East passage -- [Station office]
     tag · attendant                        slip · watch · caretaker
```

| Route | First playable sequence | Completion check |
| --- | --- | --- |
| Physical evidence | Start at the exhibit, inspect Spill 07, then use the east passage to find the transfer slip and match the watch. | Submit the caretaker, the leak and the station office with all three cards. Starting in the office must still allow the player to return for the spill tag. |
| Witness accounts | Ask the attendant, take the north passage to the café, then return through the hall and show the sighting to the caretaker. Identify the watch in the office. | Submit the same conclusion with both statements and the watch. The spill tag and transfer slip are optional on this route. |

Build this map with placeholder geometry, the existing movement controls, a notebook, authored witness topics and the deduction panel. Check the two routes in fresh sessions, turn back from both locations through the hall, submit a guess with missing evidence, and confirm that restart clears the notebook. A subsequent browser playthrough will guide map readability and the choice of a first live AI feature.

## Milestones

| Stage and proposed dates | Work | Exit check |
| --- | --- | --- |
| 1. Case and paper playtest · 20–22 Dec | Write the true timeline, character knowledge, evidence routes and deduction rules. Sketch how the player moves between locations. Ask someone to solve the case aloud with paper clues, and revise any unclear links. | A tester can explain the conclusion and cite evidence. Two routes are mapped and neither depends on guessing a specific line of dialogue. |
| 2. Technical feasibility · 23–27 Dec | Compare a small set of engine options against team familiarity, fast iteration, licensing and delivery. Test the smallest scene with movement and a test interaction. Verify how a judge can launch a build from a link and how the client can reach game logic. Record the engine, language, target build and backend choice. | A second device can open the candidate build. The technical decisions have evidence and a recorded rationale. |
| 3. Complete case without a live dependency · 28 Dec–5 Jan | Build a simple case runtime, start/reset flow, inspectable clues, character dialogue with authored lines, a notebook and an evidence-based conclusion. Connect them to a placeholder neighborhood. Implement the two investigation routes using the same underlying facts. | A player can launch, investigate, make a deduction, see the outcome and reset. Both paths work with authored dialogue. |
| 4. Living neighborhood and AI dialogue · 6–14 Jan | Add a few meaningful character movements and interactions. Connect one character to an AI adapter first, using free text, character knowledge and session memory. Exercise contradictions and evidence confrontation. Expand to the other core characters after the first behaves reliably. | Free-form questions produce useful, distinct replies. The team can demonstrate a confrontation based on collected evidence. A timeout or unavailable provider leaves a working investigation. |
| 5. Playtest, polish and package · 15–23 Jan | Playtest without hints. Improve onboarding, controls, clue visibility, subtitles or text readability, and notebook feedback. Check incorrect deductions, restarts, simultaneous sessions and slower connections. Prepare the README, capture material and asset attribution. | Testers can finish the case from a fresh session. The team has a stable demo, a repeatable run procedure and a source and asset record. |
| 6. Release candidate and submission buffer · 24–31 Jan | Review the signed-in form as soon as it is accessible. Verify the public build, repository, video and PDF, then run a full dress rehearsal outside team accounts. Target 28 Jan for all materials to be ready and reserve the final days for fixes. Publishing and submission are later actions for the team to authorize. | A cold launch works from the final link and the submission checklist is complete before the official cutoff. |

## First three work sessions

1. **Refine the draft case sheet.** Review the actual sequence of events, the true conclusion and what each of the three core characters knows. Check the evidence needed for each solution route and sketch the feedback for an incorrect or unsupported deduction.
2. **Draw the investigation map.** Sketch the three locations and trace a physical-evidence route and a witness-led route. For each step, record the clue, how the player learns it and what it makes possible. Check that a player can recover from missing a conversation or visiting locations out of order.
3. **Run the paper playtest.** One person plays the detective and another speaks for the characters using only their knowledge cards. Run the two routes and try an unexpected question, a wrong deduction and an unavailable witness. Revise the case sheet from observed confusion, then use it to brief the engine evaluation.

## Implementation sequence

1. **Case content.** Store places, character profiles, dialogue topics, evidence and deduction rules as versioned, human-reviewable data. Keep the hidden solution and private character knowledge in the authoritative game layer in the public demo.
2. **Game rules and session state.** Implement new game and reset, evidence discovery, character events, evidence checks and final deduction. Keep the case definition shared and the investigation progress isolated per player. Confirm that repeated actions do not duplicate evidence.
3. **Game client.** Build movement, interaction prompts, clue inspection, the conversation UI, the notebook and the final deduction interface. Keep placeholder art while tuning controls and the flow of the case.
4. **Backend and AI.** Evaluate a small ASP.NET Core service for authoritative session handling and model calls, given the preference for C# and .NET. Start dialogue with authored answers and allowed topics. Route live dialogue through the service with character-scoped context, limits and timeouts. Verify any proposed clue reveal through game rules before it enters the notebook.
5. **Persistence and delivery.** Keep an in-memory session for the first deployed prototype, with restart available. Add a database only when a confirmed need requires durable saves or shared sessions across multiple instances. Record hosting and cost implications in the architecture review. [Architecture](ARCHITECTURE.md)

## Verification and handoff

| Check | Pass condition |
| --- | --- |
| Core gameplay | A first-time player can identify their objective, investigate, submit a supported deduction and restart. Both intended solution routes work. |
| Evidence and state | Evidence is awarded only by validated game actions. Repeat interactions do not duplicate clues. An incorrect or unsupported deduction gives clear feedback. Two players have independent sessions. |
| Character behavior | Each character speaks from their available knowledge. Test paraphrased questions, contradictions, requests to reveal hidden facts and interruptions. Replies stay useful without changing the case's established facts. |
| Provider unavailable | The player can reach the conclusion through authored conversation, observations or physical evidence when a request times out, returns invalid data or hits a limit. |
| Release usability | The judge can open the link in a fresh session, play for free, find controls and recover from a failed session. The team tests on the target devices from outside its own accounts. |
| Submission package | Prepare the title, summary, cover image, technology list, one PDF, a YouTube video, the playable link and a public GitHub repository with run instructions and AI disclosures. Confirm the signed-in form when accessible. [Official checklist](HACKATHON.md#4-submission-requirements) |

## Risks and scope decisions

| Risk | Response |
| --- | --- |
| City scope delays the first playable case. | Preserve the core loop and the two clue routes. Reduce decorative locations, secondary characters and ambient animation first. |
| AI invents information or gives away the solution. | Limit character context, validate clue IDs and state changes, exercise difficult questions and use authored replies when needed. |
| Model access, latency or credits are unpredictable. | Plan with confirmed resources. Use a bounded model-call budget and keep an authored path to every case-critical clue. |
| Build is hard for judges to open. | Use the technical evaluation to check the actual launch path and repeat the check externally on the release candidate. |
| Private form fields, scoring weights or terms are unclear. | Review the signed-in event hub when accessible and seek official clarification for material gaps. Use the four published judging criteria for internal reviews. [Event rubric](HACKATHON.md#3-judging-and-scoring) |
| Asset or model terms limit release rights. | Track origin, tool and plan, license and attribution from the first imported or generated asset. [Asset rules](HACKATHON.md#9-intellectual-property-assets-and-prior-work) |

Use [GAME_DESIGN.md](GAME_DESIGN.md) for case design, [ARCHITECTURE.md](ARCHITECTURE.md) for technical proposals, [PROGRESS.md](PROGRESS.md) for status and [DECISIONS.md](DECISIONS.md) for approvals and trade-offs.
