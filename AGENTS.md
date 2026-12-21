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
