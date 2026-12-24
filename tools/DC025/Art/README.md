# DC025 · Andrew Sutherland’s street entrance

The 1890 preview follows adult Detective Daniel Muir. It is an isolated Unreal 5.9 study based on 077cd61. The 1880 story is deferred. Desktop owns interactive launch and independent review.

## Desktop PowerShell

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' 'C:/Hackathon/DC025/Stage/MuirPreview.uproject' /Game/SutherlandPassage -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -NoLiveCoding -NoSound -nop4 -Muir1890
```

Walk a couple of metres uphill, turn right before the horse and enter under the watchmaker’s sign. Continue three metres past the open doors, turn left toward the bench and look back toward the window. Stand behind the stools within 185 cm of the watch and press F. Press F again to return to the room and walk out the same way.

WASD moves relative to the camera. Release to stop. Mouse looks around, plus and minus adjust sensitivity. R recentres the view. Alt+F4 exits. No Tab switch. Reserve `-MuirPassageTest` for the automated route only.

## Implementation and scope

- `isolate.py` copies Content and Config exclusively and checks 1,638 hashes covering protected originals and copied content. The live DC024 project is never a write target.
- `build.py` uses Blender 5.3 with two threads. `remodel.py` edits the street, verge and market geometry in glTF coordinates converted to centimetres. It removes the sealed door and opaque backing, relocates the barrel and reader, and retains the actual horse, cart and shop display. `shell.py` builds an attached room, folded timber leaves, header, brass trim and threshold. The DC024 furniture and back stairs remain.
- `passage.py` positions the room, shifts the distant centre tenement back along the grade and adds local lighting. Separate query volumes bound the two sides of the 150 cm opening. The walk mode samples floor height analytically and sweeps a 34 cm radius capsule against tagged solids. The doorway is centred at X50 and faces the street at Y480. Interior floor Z2. Furniture includes a low bench and two seats. The back stairs remain a visual limit.
- `weather.py` binds [Poly Haven Cobblestone 05](https://polyhaven.com/a/cobblestone_05) roughness as a linear 240 cm mask over the existing RainSetts relief. It varies colour, roughness and the inherited authored reflection term. The two-sided glass uses the existing Leaking018A mask and a view-dependent highlight. These static trails do not simulate moving droplets. Existing Niagara rain stays outdoors. The optional replacement lamp was not placed to avoid another projection beside the clock.
- `integrate.py` creates the new map, installs the four edited meshes with the previous slot bindings, and saves only the new packages. `run.py` runs hidden staging and automated reopening sequentially. `evidence.py` checks material assignments, the native test log and Gameplay’s route checker, then hashes the artifacts.

Design’s [source register](../Scans/coverage.json) covers eight current categories and indexes seventeen earlier ones. Access blocks remain unverified. Keep private maps, texture files, original character data and derivatives outside the repository. No new dependency or public upload.

## Reopened result · GPT-6 Codex

The route passed in UE 5.9 DX12 SM6. Use the private root `C:/Hackathon/DC025`. Read `Evidence/Setup.log`, `Map.json`, `Test.log` and `WarmStreet.log` under Evidence. The saved map SHA-256 is `62e48186a97039add0d8dad3b70643d874b2c3607cfd4841fdd33e855924edff`.

| Under Stage/Saved | Evidence |
|---|---|
| `MuirPassage-C5200EF043E8A5762F518BA26E0CC803` | Full 2,068-frame simulated input route, CSV b8ece87d3227 and ten distinct 1920×1080 frames. Retain the cold Street frame as a failed visual check. It shows unfinished characters, an exposed duplicate and checkerboards. Entry onward resolved. |
| `MuirPassage-CD03E95342AC0A61B90EA0988C48A98D/Street.png` | Use this matched frame for comparison. SHA-256 a8e0753936c5772192736fad425751f18f0682e73b8fcdad501ae0d8e243447d. One timed evidence-only reopen used 720 fixed steps at 240 Hz before capture, with the same map, DLL and lens. This is a warmup setting, not a measured frame rate. |

Both baked Daniel slots use RemoveStandIn in Map.json. Native Entry and warmed Street show one Detective Muir. The original Street failure illustrates a startup risk on fresh caches. No shader compile errors were logged. No new map build followed.

The 34.92 m route kept one actor, hit separate jambs at Y446, opened and closed the watch at 149.46 cm after rejection at 877.38 cm and walked back outside without reset. The MUIR engraving and two edge marks read clearly in Watch. At Y480–618 all 70 inbound and 73 outbound samples were visible and clear. Minimum capsule clearance was 40.23 cm and camera probe clearance was 48.42 cm during crossing. Camera yaw was ±90° with pitch −6°. The 70° approach was outside. Oblique crossings, extreme pitch and physical input remain unverified. The camera touched the right hinge proxy within rounding tolerance inside the room. A straight line between frames 1081 and 1082 would overlap its probe by 0.52 cm. A pop is possible.

### Visual limits

Compared with DC024 Street, the warmed image has more broken reflections on the near stones using Rob Tuytel’s CC0 roughness. The open doorway and display reveal the real room. Entry shows a warm lantern pool, readable clocks and a clear aisle. The lane extends farther under the arch but a facade still ends the view. Stone spacing, bright window highlights, faint glass runoff, dark patches at the sill and curb, static residents and stiff clothing still fall short of C. No photoreal or character signoff.

The log configures Lumen GI and reflections and virtual shadows. A non-Nanite virtual shadow marking queue overflow remains. Shadow cost, Lumen scene quality, exact boot contact, independent Niagara counts and hardware ray tracing were not measured. The test did not change engine defaults. Desktop owns different-model review, physical keys and launch. Stop at DC025.
