# Detective City

Detective City is an original 3D investigation game for Starfield Labs' Ultimate AI Game Hackathon. Explore a neighborhood, inspect evidence, question characters and explain what happened in the first case. We are building the game in Unity and C# with AI assistance for design, implementation and independent code review. The planned AI dialogue lets players ask questions in their own words, while the case rules control what characters know and which clues the game records. [Hackathon brief](docs/HACKATHON.md) · [Game design and case spoilers](docs/GAME_DESIGN.md)

## Development progress

| Milestone | Status |
| --- | --- |
| First case design | The missing pocket watch case has two routes through evidence and witness statements. Both routes were checked in a paper walkthrough. |
| Station prototype | Source includes one room, a passage, the Spill 07 clue and a dialogue panel. The preview uses authored answers over HTTP and an authored fallback. |
| Code review | A second model reviewed the station code. The runtime now separates scene construction, player interactions, UI and dialogue requests. Closing dialogue cancels its outstanding request. |
| Web feasibility | Unity exported the station successfully. The local page, JavaScript loader, framework, data and WebAssembly all returned HTTP 200. The caretaker endpoint returned its authored reply and rejected a blank question with HTTP 400. |
| Interactive station playthrough | The developer confirmed the station works in their browser. The automated browser attempt stopped before opening the page. |
| First neighborhood | The exhibition hall is the hub. The blockout has a north passage to the café and an east passage to the office, three witnesses, a notebook and a deduction panel. Unity exported it to Web and the local preview served the player and its assets successfully. |
| Watch case | Both routes solved in HTTP tests. Office-first recovery, repeat inspection, incorrect deductions, session isolation and restart also passed. |
| Next milestone | Play both routes in the neighborhood Web player and tune the signs and evidence prompts using the results. The automated browser tool stopped before loading the new player. [Blockout sketch and route checks](docs/PLAN.md#blockout-sketch) |

## Station playthrough checklist

Open the [local demo](http://localhost:5180/) after starting the preview host and click the game canvas once.

| Try | Expected result | Result |
| --- | --- | --- |
| Walk from the exhibition room into the passage with **W**, then return to the room. | The player moves along the passage and can return to the exhibit. | General user confirmation for the demo. |
| Approach the yellow tag and press **E**. | The inspection panel shows **Spill 07** and its time. Close it to continue. | General user confirmation for the demo. |
| Walk to the caretaker, press **E**, type `Where is the watch?` and press **Enter** or **Ask**. | The dialogue shows the caretaker's reply pointing to the yellow spill tag. While typing, movement stays paused. | The HTTP reply was verified separately. |
| Close the dialogue with **Close** or **Esc**, then hold **S** to walk back. | The panel closes and the player moves immediately. | General user confirmation for the demo. |

## Project layout

| Path | What it contains |
| --- | --- |
| [game/Assets/Scripts](game/Assets/Scripts) | Station layout, movement and interactions, panel UI and the dialogue client. |
| [game/Assets/Editor](game/Assets/Editor) | Unity menu and batch commands that prepare the station scene and export the Web build. |
| [game/Preview](game/Preview) | A small ASP.NET Core host for the local Web player and authored test replies. |
| [docs](docs) | Official hackathon research, case design, architecture, plan and progress. |

## Run locally

### Neighborhood case

1. Open `game` in Unity **6.7 LTS, 6000.7.1f1** with Web Build Support. Choose **Detective City → Open Neighborhood Blockout** for the Editor scene or **Detective City → Build Neighborhood Web** to export it.
2. Start the neighborhood preview from the repository root. This runs on port 5181. To run it while the original station host is open, use a separate build output.

   ```powershell
   dotnet build game/Preview/DetectiveCity.Preview.csproj -o game/Preview/bin/Neighborhood
   Push-Location game/Preview
   dotnet bin/Neighborhood/DetectiveCity.Preview.dll --neighborhood true
   Pop-Location
   ```

3. After exporting, open the [neighborhood demo](http://localhost:5181/). Use **WASD** to move, **E** to inspect or speak, and **N** to open the notebook. Choose **Deduction** to submit or restart the case. Editor Play Mode also uses the neighborhood service on port 5181.
4. To playtest, take the east passage and follow the physical records on one run. Restart, take the north passage and follow the witness accounts on another. Recover the matching watch on both runs. The [route checklist](docs/PLAN.md#blockout-sketch) gives the exact evidence and expected result.

### Original station prototype

1. Use Unity **6.7 LTS, 6000.7.1f1** with Web Build Support and an active Editor license. Open `game` as the Unity project.
2. Choose **Detective City → Open Station Prototype** and press **Play**, or choose **Detective City → Build Station Web** to export a browser build.
3. For Web and for the live preview reply in the Editor, start the local host from the repository root with the .NET 10 SDK.

   ```sh
   dotnet run --project game/Preview/DetectiveCity.Preview.csproj
   ```

4. After a successful Web export, open [the local demo](http://localhost:5180/). Move with **WASD** or the arrow keys. Press **E** or click the interaction prompt near the tag or caretaker. Type a question and press **Enter** or **Ask**.

See [ARCHITECTURE.md](docs/ARCHITECTURE.md) for the build status, fallback test and verification steps, and [AGENTS.md](AGENTS.md) for the project's development and review instructions.
