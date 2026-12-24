# Detective City Game Design

**Story continuity**

Use the [expanded Arabic manuscript](Edinburgh/Detective-City-The-Last-Bell-Expanded-AR.html) at revision `91b223e` for names, evidence and chronology. The owner approved Option C. Play begins with 23-year-old Detective Daniel Muir in the Edinburgh neighborhood in 1890. Preserve Maggie's note, the first-wages photograph, the newspaper and the notebook when placing the opening interactions.

Defer the 1880 fire to a later hybrid cinematic using Unreal Sequencer and Blender. Reuse the finished neighborhood. Preserve the watch marks, silent bell, two pulls and partial witness view. Decide how the boot or carrying choice returns in the ending before producing the cinematic. No child gameplay or video generation is scheduled for DC-024.

## Playable milestones

DC-024 tests adult movement, turning, stopping, camera clearance and collisions in the workshop and street preview. Record whether the transition is continuous or uses a shortcut. Keep each follow-up subject to a separate playable review.

1. DC-025 expands the neighborhood along the first investigation route.
2. DC-026 refines locomotion, camera and object interaction.
3. DC-027 adds period pedestrian and carriage routines.
4. DC-028 connects inspection, evidence and notebook entries.
5. DC-029 delivers the first playable investigation.
6. DC-030 revisits the 1880 cinematic after the locations and cast are available.

The protagonist of *The Last Bell* is Detective Daniel Muir. The [DC-013 portrait](Edinburgh/DC013/after-BellFace.png) records his earlier appearance. His Unreal asset uses the first name Daniel. The target is a nine-hour story built in smaller playable sections. Current character and street studies establish visual continuity. Their duration does not measure completed campaign time. Preserve approved clues, identities and chronology. Confirm the latest story outline before assigning scenes to chapters.

**Status** The living-city detective concept is approved. The first case has been revised after a solo paper walkthrough. The demo scope and play time remain design targets. See the [verified event brief](HACKATHON.md#1-challenge).

## Approved visual direction

**DC-007 · The Last Bell.** The new district draws on Edinburgh in 1890. A detective follows the sound of a supposedly silent bell through Clockmaker Street, Castle Market and the Old Town Alleys. The [three approved concept studies and acceptance criteria](Edinburgh/README.md) govern new visual work. Keep the existing Web investigation available independently.

## Earlier station and harbour studies

![AI concept art of a detective walking toward the station and café at sunset](StationStreet-Concept.png)

This AI-generated image guided the earlier street study. The independent Station Street study is playable from behind the detective. [Unity movement study](StationStreet-Motion.mp4)

Follow the detective at street level from behind, slightly off center. Keep the path ahead, shop entrances and nearby people visible. Build a historic coastal district with distinct landmarks, natural human proportions, believable walking and turning, detailed stone façades and worn materials. Use the station clock, café awning and office entrance to guide exploration. Aim for a connected, freely explorable city. The case must still work if the player visits the office first.

### Material and vehicle study · DC-006

Keep the interwar setting and street boundaries. Give the road, pavement, worn stone and damaged plaster distinct surfaces. The parked cars have seats, steering, glass, frames, visors, mirrors and tyre contacts. A delivery of crates and a cask sits beside a shop, with a tether ring mounted on the masonry. The props provide scale and remain decorative. The delivery blocks movement while drains stay flush with the road. Compare the [current street](StationStreet-Weathered.png) with [DC-005](StationStreet-Harbour.png) using the same Editor viewpoint.

### Harbour quarter · DC-005

The current street study imagines an interwar Mediterranean port around 1930. The visual reference is the limestone architecture and painted wooden galleries of Valletta. This is a fictional district with a station clock, a café and a bell tower. Keep the same traversable street and investigation scope. The two distant gates are scenery. The earlier contemporary street study remains below for comparison. Existing pedestrians, wardrobe and shop lettering still need period review.

[Unity walkthrough](StationStreet-Harbour.mp4) · [Front view of relaxed hands](StationStreet-Hands.png)

### Historic street revision · DC-004 (superseded)

Keep the same route. The art direction is an older Mediterranean station quarter in the present day. Stone setts, mixed roof heights, timber shutters, iron balconies, workshop doors, traditional shop signs and the clock anchor the scene. French lettering is a provisional visual choice. The bookshop and hotel are exterior scenery. Parked cars and pedestrians remain stationary. The detective uses the existing character model with a narrower stance, relaxed arms and a closer satchel. Evaluate the [Unity walk, run and camera study](StationStreet-OldTown.mp4) before extending the city.

### Station Street study

DC-003 keeps the same street and accessible café. Click once to capture the mouse. Use free mouse movement to orbit the detective. Escape releases the cursor. Compare real gameplay frames with the reference at the same camera height. Verify close-ups, turns near walls, contact between shoes and pavement, and readable clues. Record resolution, frame times and graphics memory on the development GPU before extending the street.

The first street uses URP Lit with physically based materials. The lead uses a rigged bearded character with a brown jacket, walk and run clips, a blended standing pose and a satchel attached to the moving shoulder. A warm directional sun and cooler ambient fill separate the silhouette from the pavement. The character remains stylized. Inspect hand clearance, strap clipping and foot sliding at different speeds. The earlier cube mockup was set aside. See [hardware measurements](ARCHITECTURE.md#station-street-rendering-test).

Modular apartment windows, trim, street furniture, people, vehicles, textures and the sky are documented in the [asset register](StreetAssets.md).

## Concept brief

| Design question | Current state |
| --- | --- |
| What is the player trying to do? | Solve an incident in an original neighborhood by observing its people, questioning them and following physical evidence. |
| Who is the game for? | Players who enjoy exploration and deduction, including a first-time judge who needs a visible objective and simple interaction controls. |
| What does the player do repeatedly? | Explore, notice a detail, form a theory, ask a question or inspect evidence, and update their notebook. A meaningful observation can lead to a new conversation. |
| What ends a session? | The player submits an explanation supported by evidence. The game explains which parts are supported and lets the player continue investigating or restart. |
| What belongs in the playable demo? | One neighborhood, three locations, one case, two evidence routes and short observable character routines. Start with three core characters and consider up to two supporting roles. |
| Where will AI contribute? | Characters can respond to free-text questions using their knowledge, motives and relevant conversation history. The case has a fixed truth and validated clues. |
| What assets will be needed? | An original neighborhood layout, recognizable characters and readable evidence props. Start with placeholders and record licenses as assets are added. |

## First case draft

### Opening and objective

A historic pocket watch has vanished from a neighborhood station exhibit. The incident card gives the player the last confirmed sighting at 19:00, a photograph of the watch's distinctive swallow engraving and an objective to recover the watch and explain who moved it and why. The exhibit attendant says the watch may have been stolen. The station office and café are signposted from the exhibition hall, and all three locations are accessible from the start.

### Author-only timeline

| Time | What happened | Who can confirm it |
| --- | --- | --- |
| 19:00 | The attendant checked the engraved watch in the exhibit. | The attendant and the incident card. |
| 19:03 | The caretaker carried the empty green transport box toward the station entrance and put it in a nearby equipment cupboard. | The café owner saw the caretaker heading toward the entrance with the green box. The caretaker knows it was empty and where it went. |
| 19:04 | Water dripped onto the watch's display shelf. The attendant marked the hazard on a spill tag and briefly left to fetch a drying cloth. | The attendant and the spill tag. |
| 19:06 | The caretaker took the watch to the station office in a gray padded tray and filed a transfer slip marked with the spill tag number. | The café owner saw the tray carried toward the office. The caretaker, the slip and the recovered watch establish what was moved. |
| 19:08 | The attendant returned, noticed the watch was gone and reported it missing. | The attendant. |

The café owner's view from the doorway makes both trips visible. The owner saw the containers and the direction of travel. Only the caretaker saw what was inside the tray. Talking through this distinction is the main opportunity to challenge a witness's assumption.

### Locations and character cues

| Location | What the player notices | Character knowledge and behavior |
| --- | --- | --- |
| Exhibition hall | The empty display, a wet shelf and a yellow spill tag at eye level. The dried walkway keeps the route clear. | The attendant stays near the exhibit, mentions the café's view of the passage and can explain leaving briefly after spotting the drip. |
| Café | From the doorway, the player can see both the entrance and the office passage. If the owner moves inside, a counter sign points the player inside to ask for them. | The owner can be approached at the doorway or behind the counter. On a broad question about the watch or what happened, the owner mentions both trips and distinguishes what they saw from what they inferred. |
| Station office | A station directory and an open door marked `Station Office` identify the location. The watch sits in the gray tray on a reachable side table. The transfer slip is separate on the duty desk. | The caretaker stays available in the office. They explain the move when asked about the watch, the exhibit leak or the witness sighting. The player can inspect both objects independently of the conversation. |

### Evidence cards and conversation

| Evidence card | Discovery | What the card establishes |
| --- | --- | --- |
| **Spill tag** | Inspect the tag on the wet shelf. It reads `Spill 07 · 19:04 · Active drip over pocket-watch display`. | A recorded hazard affected the watch's display before the transfer. |
| **Transfer slip** | Inspect the slip on the office desk. It records the watch ID, `19:06 · Station Office · Caretaker · Ref. Spill 07`. | The caretaker moved the watch in response to the incident referenced on the tag. The player needs the tag to know what that incident was. |
| **Café sighting** | Ask the owner about the watch, the caretaker, the relevant time or what happened. | The owner saw an earlier trip toward the entrance with a green box and a later trip toward the office with a gray tray. The owner cannot identify the tray's contents. |
| **Caretaker's account** | Ask about the watch, the leak or the movement between locations, or show the café sighting from the notebook. | The caretaker explains which trip involved the watch and why it was moved to the office. |
| **Recovered watch** | Inspect the watch in the station office and match its swallow engraving against the incident photograph. The notebook records the match. | The missing watch is in the office. Finding it alone leaves the mover and motive open. |

Players can type a question or use a visible topic such as **Missing watch**, **What did you see?** or **Show evidence**. A broad opening question about the incident routes to the relevant authored topic. Showing a notebook card gives the character a concrete subject to answer. When a live response is unavailable or gives no supported fact, the same topics lead to authored replies. A notebook entry is awarded only for a fact allowed by the case rules.

### Deduction and recovery

The deduction has three fields the player can revisit independently. The supported explanation names **the caretaker** as the mover, **protecting the watch from the leak** as the reason, and **the station office** as the destination. Both routes require the **Recovered watch** card. The remaining proof can come from either **Spill tag + Transfer slip** or **Café sighting + Caretaker's account**.

| Player action | Feedback and recovery |
| --- | --- |
| Submits after finding the watch only | “The engraving matches. The watch was recovered in the office. What connects someone to the move, and what prompted it?” Keep the location and evidence already selected. |
| Assumes the caretaker took the watch out of the station after recording the sighting | “The sighting describes two containers. Which trip involved the watch?” Keep the case open and make the two trips available in the notebook and as a topic for the caretaker. |
| Identifies the caretaker but assumes it was theft | “You have a theory about who moved it. What evidence explains why?” With the transfer slip in the notebook, point to its incident reference. With the caretaker's account, offer that card for review. |
| Has a correct theory with partial evidence | Identify the unsupported field and show one clue-specific prompt. For example, a transfer slip without the tag prompts the player to trace `Spill 07`. Preserve recorded evidence and allow another submission. |

All case-critical objects remain inspectable. Essential character information is repeatable through topics in both routine positions. The case uses the timeline as recorded evidence, and player exploration has no countdown or irreversible deadline.

## Paper playtest and revisions

**Method.** Solo, scripted walkthrough on 20 December 2026. For each route, start a fresh notebook, use only the opening card and facts revealed by the selected actions, and stop at any step with no visible lead. Then replay with the revised evidence and cues. This checks logical reachability and feedback. First-time player behavior and actual play time still need a human playtest.

| Route | Where the original draft broke down | Revised replay and result |
| --- | --- | --- |
| Physical evidence | Starting at the wet display gave a vague office lead. Once in the office, the old record named the mover and explained the reason in one read. Visiting the office first made the wet display unnecessary. The original draft also gave no specific way to recognize the recovered watch. | Started in the hall with the incident photo, read the time and number on the spill tag, followed the sign to the office, matched the engraving and linked the transfer slip to the tag. Submitted the caretaker, leak and office using the three physical evidence cards. **Solved with no witness conversation.** |
| Witness-led | “What happened?” had no guaranteed way to surface the sighting. The owner could be at either position with no cue to find them. The account compressed the case into one sighting and a confession. | Spoke to the attendant, followed the café lead and found the owner inside using the doorway sign. Asked “What did you see?” and initially took the green box as evidence of theft. Showed the sighting to the caretaker, learned which trip carried the watch, matched the engraving and submitted the corrected theory with both testimonies. **Solved without reading the spill tag or transfer slip.** |

### Recovery scenarios replayed

| Scenario | Revised outcome |
| --- | --- |
| Enter the office first and inspect the watch and slip | The location is confirmed. The slip points back to the display through `Spill 07`. The player can return to the hall and complete the physical route out of order. |
| Approach the café when the owner has moved from the doorway | The sign points inside. The same topic remains available behind the counter. No timing window is required. |
| Ask an unexpected or general question | A question about the missing watch surfaces the witness topic. A question outside the character's knowledge gives a brief answer and keeps the topic choices visible. |
| Claim the watch left the station or submit the correct name with partial evidence | The deduction remains editable, highlights the unsupported conclusion and gives a lead specific to collected evidence. The notebook carries forward. |
| Lose access to live AI during witness questioning | Authored topic replies still grant the same café sighting and caretaker account. The witness route and the physical route both remain playable. |

Use the revised case as the prototype brief. In a human playtest, check whether the player distinguishes the two containers, finds the office from first-time cues and understands why recovering the watch leaves the investigation open.

## Proposed acceptance checks for the first playable version

- A new player can understand the goal, perform the core action, reach an outcome and restart.
- A player can solve the case by comparing records and recovering the object, or by reconciling two witness accounts and recovering it.
- The player can restart, recover from a wrong theory and finish with authored replies alone if live AI is unavailable.
- The team can demonstrate a free-text question or evidence confrontation that helps a player form or correct a theory.

See [PLAN.md](PLAN.md) for the build sequence and record approvals or changes in [DECISIONS.md](DECISIONS.md).
