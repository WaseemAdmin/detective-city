---
name: detective-city-development
description: Implement, explain, and independently review C# changes in Detective City, including the Unity client, Web build and ASP.NET Core preview service.
---

# Detective City development

Read [AGENTS.md](../../../AGENTS.md) for the project rules, [GAME_DESIGN.md](../../../docs/GAME_DESIGN.md) for gameplay and [ARCHITECTURE.md](../../../docs/ARCHITECTURE.md) for approved technical choices and build status.

1. Check for a recorded decision. Bring consequential choices to the user with the options, their effects and a recommendation before implementing the chosen path.
2. Build the smallest useful feature with clear ownership. Unity objects handle scene and player interaction. Presentation handles drawing and input focus. The service handles HTTP and external integration. Keep these responsibilities in a small set of files until the code warrants another split.
3. Verify the feature through its normal entry point. The developer has installed the Unity CLI. Check the available CLI version and use its supported commands when suitable. Use the installed Unity Editor workflow when a CLI capability is unavailable. Check Web-specific input and networking in a browser when the change affects them, and report any blocked checks.
4. When each feature or code change is ready, request an independent review from a model different from the author. Give it the user requirements, relevant files, and checks the change should satisfy. Keep the reviewer read-only. Fix valid findings, run the relevant checks again, and request a follow-up review when fixes materially change the feature.
5. Explain the code in Arabic by file and function. Describe the flow, responsibilities, design rationale, verification and any remaining limitations. Record material design decisions in the project docs after the user approves them.
