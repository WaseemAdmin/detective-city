# Detective City project instructions

## Decisions and communication

- Before a decision that affects gameplay, architecture, tools, dependencies, delivery, or scope, explain the problem and present the feasible options with their trade-offs and a recommendation. Wait for the user's choice. An existing approval covers work within that choice.
- Explain every substantive code change in clear Arabic. Walk through the files and functions, what each part does, why it is designed that way, and how it was verified. Keep explanatory detail in the walkthrough and put comments in code where they clarify intent.
- Keep project documentation in professional English. Use [the project skill](.agents/skills/detective-city-development/SKILL.md) for development and review.
- Update [README.md](README.md) as features and milestones change. Record what has been verified and the next planned milestone. Commit reviewed changes and push them to the project's public GitHub repository.

## Code and review

- Use object-oriented design around real responsibilities. Keep each class and function focused. Separate game behavior, presentation and external I/O where they change independently.
- Keep files and methods short enough to read comfortably. Start with a few clear files, then split when the code grows or a responsibility becomes independently useful. Use straightforward names and reuse existing code.
- After each feature or code change, request an independent review from a different model. Address valid findings, verify the updated behavior and report the review result. If a different model is unavailable, report the review as pending.

## Unreal production

Build Detective City in Unreal Engine only. Match docs/Edinburgh/C.png at gameplay scale in a continuous 1890 Edinburgh street. Preserve clue visibility, plausible anatomy, weight, wet stone, localized amber light and cool depth. Rebuild the largest visible failure within scope. Follow .agents/skills/detective-city-development/SKILL.md and its relevant references. Document configured, observed, measured and deferred features separately. Use the [Unreal toolkit](.agents/skills/detective-city-development/references/unreal.md) by evidence and assignment.

For every visual asset category, share one search across all five sources including general Fab, Quixel Megascans, Poly Haven, ambientCG and Sketchfab. Compare free licensed assets, adapt copies in Blender and verify results in the reopened game. Preserve previous maps. Follow the project skill for Band coordination, Niagara evidence, review and delivery.

Prioritize professional replacements and isolated tests in the existing vertical slice. Follow [character acceptance](.agents/skills/detective-city-development/references/characters.md) for MetaHuman work. Report failed visual criteria and seek a decision before accepting substitutes.
