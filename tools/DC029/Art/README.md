# DC029 · Editor integration

GPT-6 Codex, a72ef7b. Desktop owns all game capture, profiling, review coordination and publication.

## Initial lighting build

`C:/Hackathon/DC029/Stage/Content/LightingBSutherlandPassage.umap`
SHA-256 `af60eed540e3de4ea607ec7cb9b96ba1b01357c1e61ad59596dc1e9ed903c439`

The editor created only this map and eight materials under `/Game/Lighting29` in Content. All 3,975 protected files matched after the editor exited, including the DC028 B template, DC029 copy and control inputs. The 31 blocker rows match DC028 B. No gameplay, actor identity, input, renderer configuration or camera changes.

The private audit is in `C:/Hackathon/DC029/Stage/Saved/Art`. Compare Before.json with Map.json (SHA-256 `5b2ebd01498e3a9ca7b0dd4822e5effde5191d7f051ce716351c2e7e314f6dfc`). The latter records editor state at save, including bindings and light values. The inherited volumetric setting is in build.log. The optional MCP listener failed to bind localhost port 8000. Both editor processes exited normally. No shader compile failure appeared in the build log.

## Decisions and checks

- `editor.py` verifies the copy and guards against occupied output paths. `survey29.py` records lights, fog, camera overrides and material bindings. The inherited map has 70 point lights, three directional lights, one skylight, one rectangular light, one height fog actor and no post-process volume. The manual camera bias remains −10.
- `dusk29.py` reduces two unshadowed directional fills and steepens the shadow key to reach the street. It tunes 20 point sources by measured position, moves upright hotspots toward the display and aims the rectangular light across the curb. The 304 × 87 cm window light has dynamic shadows enabled over 611 cm, 2,730 cd at 2,670 K and volumetric shadows off. One point source still casts shadows. Volumetric fog remains enabled with density 0.128, start 791 cm and volumetric distance 8,800 cm.
- `surfaces29.py` reuses the [DC028 register](../../DC028/Scans/coverage.json) and installed textures. Survey height, verge, wheel tracks and procedural variation control roughness and normal response. Flag overlay and underlying landing now share world coordinates. Geometry at the overlay edge remains. The four timber finishes adjust varnish, grain and splash response. The burner gradient and a small lettering emission are authored effects. No new external assets.
- `light29.py` fits an engine cube backing and two edge strips above the opening with collision disabled. Signwriting moves the original A. SUTHERLAND triangles onto the face through world position offset. Two pavement casks moved 114 cm downhill. The freight group retains its footprint at 51% height with a tilt correction for the crown. The blocker retains its full height, so inspect camera response and cask proportions.
- Check normal gameplay for three lower treads, intact lettering, stair and window light, contact at boots and wheels, wet highlights beyond the grate and stair-step or texture seams. No game runs by Art. Runtime shadow cost, material compilation in game, route, visual score against 6.5/10, 1080p 30 fps and independent different-model review remain unverified here.


## Clearance correction

The 51% vertical scale above belongs to the rejected first pass. The final test candidate is `/Game/LightingFinalSutherlandPassage`. The unmodified clone saved by Unreal before the first guard failed was backed up and checked by hash. The existing BlockAll profile was kept. The controller excludes non-MuirBlock actors.

`freight29.py` projects 35,140 source vertices and checks their bounds against the freight footprint. `correct29.py` uses 81% uniform scale, original yaw and a translation of (28, −17.5, 0.8575) cm. Its editor comparison found only the Consignment actor changed among 1,564 surveyed actors. All 31 blockers remained identical. See the [reopened game review](../../../docs/DC029/README.md) for the actual result.
