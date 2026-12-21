# Detective City

Detective City is an original 3D investigation game for Starfield Labs' Ultimate AI Game Hackathon. Explore a neighborhood, inspect evidence, question characters and explain what happened in the first case. We are building the game in Unity and C# with AI assistance for design, implementation and independent code review. The planned AI dialogue lets players ask questions in their own words, while the case rules control what characters know and which clues the game records. [Hackathon brief](docs/HACKATHON.md) · [Game design and case spoilers](docs/GAME_DESIGN.md)

## Development progress

| Milestone | Status |
| --- | --- |
| First case design | The missing pocket watch case has two routes through evidence and witness statements. Both routes were checked in a paper walkthrough. |
| Station prototype | Source includes one room, a passage, the Spill 07 clue and a dialogue panel. The preview uses authored answers over HTTP and an authored fallback. |
| Code review | A second model reviewed the station code. The runtime now separates scene construction, player interactions, UI and dialogue requests. Closing dialogue cancels its outstanding request. |
| Web feasibility | Unity exported the station successfully. The local page, JavaScript loader, framework, data and WebAssembly all returned HTTP 200. The caretaker endpoint returned its authored reply and rejected a blank question with HTTP 400. |
| Interactive station playthrough | Pending. The browser tool failed before opening the page, including after a reset. The successful HTTP checks verify delivery and the dialogue endpoint. |
| Next milestone | Complete the station playthrough and choose a three-location neighborhood layout. See the [proposed next milestone](docs/PLAN.md#proposed-next-milestone). |

## Station playthrough checklist

Open the [local demo](http://localhost:5180/) after starting the preview host and click the game canvas once.

| Try | Expected result | Result |
| --- | --- | --- |
| Walk from the exhibition room into the passage with **W**, then return to the room. | The player moves along the passage and can return to the exhibit. | Pending in the browser. |
| Approach the yellow tag and press **E**. | The inspection panel shows **Spill 07** and its time. Close it to continue. | Pending in the browser. |
| Walk to the caretaker, press **E**, type `Where is the watch?` and press **Enter** or **Ask**. | The dialogue shows the caretaker's reply pointing to the yellow spill tag. While typing, movement stays paused. | HTTP reply verified. Dialogue display and movement pause are pending in the browser. |
| Close the dialogue with **Close** or **Esc**, then hold **S** to walk back. | The panel closes and the player moves immediately. | Pending in the browser. |

## Project layout

| Path | What it contains |
| --- | --- |
| [game/Assets/Scripts](game/Assets/Scripts) | Station layout, movement and interactions, panel UI and the dialogue client. |
| [game/Assets/Editor](game/Assets/Editor) | Unity menu and batch commands that prepare the station scene and export the Web build. |
| [game/Preview](game/Preview) | A small ASP.NET Core host for the local Web player and authored test replies. |
| [docs](docs) | Official hackathon research, case design, architecture, plan and progress. |

## Run locally

1. Use Unity **6.7 LTS, 6000.7.1f1** with Web Build Support and an active Editor license. Open `game` as the Unity project.
2. Choose **Detective City → Open Station Prototype** and press **Play**, or choose **Detective City → Build Station Web** to export a browser build.
3. For Web and for the live preview reply in the Editor, start the local host from the repository root with the .NET 10 SDK.

   ```sh
   dotnet run --project game/Preview/DetectiveCity.Preview.csproj
   ```

4. After a successful Web export, open [the local demo](http://localhost:5180/). Move with **WASD** or the arrow keys. Press **E** or click the interaction prompt near the tag or caretaker. Type a question and press **Enter** or **Ask**.

See [ARCHITECTURE.md](docs/ARCHITECTURE.md) for the build status, fallback test and verification steps, and [AGENTS.md](AGENTS.md) for the project's development and review instructions.
