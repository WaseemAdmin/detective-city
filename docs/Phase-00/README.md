# Detective City | The Last Bell
## Phase 0 · Advisor review of DC027

**Visual assessment · 4/10 against [reference C](../Edinburgh/C.png).** The bridge, stair, cool lane and illuminated watch shop make the setting recognizable. At player height, the most disruptive problem is how hard it is to see Daniel put his weight on the street. During turns the camera can fill the view with his back and bag. At the doorway the frame cuts through his boots. The evidence does not establish whether the underlying cause is pose, camera, contact shadow or a combination.

**[Download the continuous gameplay video · MP4, 37.83 seconds, 56 MB](https://raw.githubusercontent.com/WaseemAdmin/detective-city/main/docs/Phase-00/Recordings/Gameplay.mp4)** · [Video file on GitHub](Recordings/Gameplay.mp4) · [Test conditions and timestamps](ROUTE.md)

Recorded on Shadow in Unreal Engine 5.9 game mode with simulated input. The silent video retains engine warnings. Watch the turn at 3 s, stride at 9 s, workshop at 19 s, watch at 25 s and street return at 37 s. The native screenshots below are 1920 × 1080. The video captured the Windows surface at 2400 × 1350.

![Reference C on the left and the matched DC027 game camera on the right](Comparisons/C-vs-Matched.png)

[Full reference](../Edinburgh/C.png) · [Full game image](GameplayScreenshots/Matched.png) · [Ordinary camera comparison](Comparisons/C-vs-PlayLater.png) · [Prior DC026 baseline](Audit/DC026.png)

## Review and decision

| Question | Evidence |
|---|---|
| What was built and independently examined? | [Project status, camera settings and Band findings](CURRENT_PROJECT_STATUS.md) |
| What falls short at gameplay scale? | [13 categories and ten ranked visual problems](VISUAL_QUALITY_ASSESSMENT.md) |
| What do runtime checks establish? | [Technical risks and performance](TECHNICAL_BLOCKERS.md) · [Route results](ROUTE.md) |
| Which tools and references are available? | [Shadow hardware, software, techniques and sources](REFERENCES_AND_TECH.md) · [961 plugin descriptors](Audit/UEPlugins.csv) · [37 engine executables](Audit/UEExecutables.csv) · [Reference index](INDEX.md) |
| What decision is needed? | [Three options and proposed tests](RECOMMENDED_NEXT_MILESTONE.md) · [Production roadmap](../AAA_PRODUCTION_ROADMAP.md) |

The two successful windowed runs reached the watch and returned outside. One earlier attempt failed to turn to the requested heading. The shadow queue still overflowed. No texture in the sampled settled view fell below its requested size. Performance in sustained play and ordinary mouse input remain open.

**Recommendation for Waseem.** Before replacing the whole wardrobe or rebuilding the road, isolate camera framing, loaded foot contact and shadows in a separate copy. Measure the cause before choosing the correction. Keep the route and clues intact. Phase 1 has not started. The four Band critiques were independent role assessments within the GPT-6 family. Different-model DC027 implementation review and director acceptance remain pending.

## Gameplay gallery

![Normal third-person camera after warmup](GameplayScreenshots/PlayLater.png)

[Earlier settled frame](GameplayScreenshots/Play.png) · [Matched composition](GameplayScreenshots/Matched.png) · [Original screenshots](GameplayScreenshots)

| Daniel at street scale | Face, collar and coat |
|---|---|
| ![Body](GameplayScreenshots/Body.png) | ![Portrait](GameplayScreenshots/Face.png) |
| **Drain, paving and pooled water** | **Horse, carriage, figures and bridge** |
| ![Road](GameplayScreenshots/Road.png) | ![Street depth](GameplayScreenshots/Depth.png) |
| **Shopfront** | **Approach** |
| ![Facade](GameplayScreenshots/Facade.png) | ![Entry](GameplayScreenshots/Entry.png) |
| **Threshold** | **Workshop** |
| ![Threshold](GameplayScreenshots/Threshold.png) | ![Interior](GameplayScreenshots/Workshop.png) |
| **Watch bench** | **Evidence inspection** |
| ![Bench](GameplayScreenshots/Bench.png) | ![Watch](GameplayScreenshots/Watch.png) |
| **Exit framing** | **Return to street** |
| ![Exit](GameplayScreenshots/Exit.png) | ![Return](GameplayScreenshots/Return.png) |

[Door jamb test 1](GameplayScreenshots/JambHigh.png) · [Door jamb test 2](GameplayScreenshots/JambLow.png) · [Recorded motion samples](Audit/route.csv)

On the private playable build use WASD, hold Shift with forward movement to run, look with the mouse, use R to recenter and + or − for sensitivity. Turn right before the horse and enter the shop. Turn left, look toward the window and approach the watch between the stools. F opens and closes inspection. The repository provides review evidence. The private Unreal project, licensed source assets, local diagnostics and rejected recordings are excluded.

## Earlier studies

These films document earlier work. Use the DC027 video above to evaluate the current build.

- [BellWalk](../Edinburgh/BellWalk.mp4)
- [after-BellWalk](../Edinburgh/DC013/after-BellWalk.mp4)
- [before-BellWalk](../Edinburgh/DC013/before-BellWalk.mp4)
- [Walk008](../Edinburgh/Walk008.mp4)
- [Walk009](../Edinburgh/Walk009.mp4)
- [Walk010](../Edinburgh/Walk010.mp4)
- [StationStreet-Harbour](../StationStreet-Harbour.mp4)
- [StationStreet-Motion](../StationStreet-Motion.mp4)
- [StationStreet-OldTown](../StationStreet-OldTown.mp4)
- [StationStreet-Weathered](../StationStreet-Weathered.mp4)
