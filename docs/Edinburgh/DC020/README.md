# Watch Close · DC-020

Daniel stands in the foreground on the same uphill street as [Gaslight Close](../DC019/README.md). The watchmaker’s lit window fills the right side of the frame. A gap between the horse and the two workers leads the eye through the arch.

![One detective from behind, facing the steps, a delivery and a warm watch window](Hero.png)

## Open the map

Run this in PowerShell on Shadow with the prepared CityStudy project. The saved map is `C:\Hackathon\DC015\Unreal\Content\WatchClose.umap`. The project and its Unreal packages remain outside this repository.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/Win64/UnrealEditor.exe' C:/Hackathon/DC015/Unreal/CityStudy.uproject /Game/WatchClose -game -dx12 -sm6 -windowed -ResX=1920 -ResY=1080 -ForceRes -NoLiveCoding -NoSound -nop4
```

The fixed camera activates automatically. There are no custom movement controls. Close the window with Alt+F4.

## Composition

| [Edinburgh reference C](../C.png) | [Gaslight Close opening](../DC019/Approach.png) |
| --- | --- |
| ![A detective on the left faces a carriage and a warmly lit shop on the right](../C.png) | ![The previous wide view with the delivery on the left and Daniel at the shop](../DC019/Approach.png) |

Reference C puts a full figure close to the camera. The gap between his coat and the carriage gives the eye a path through the arch. In the DC-019 opening the empty road occupies most of the foreground, the delivery clusters around the left stair and Daniel stands across the street by the door.

The new camera moves 7.57 m uphill from the start of Approach. It sits about 1.32 m above the road, three metres behind Daniel along the street. That brings the shop closer and leaves a strip of wet paving below his boots. The horse and cart move to the shop side. The stair, bridge and tower anchor the comparison.

## Staging coordinates

Use centimetres in the CityStudy level. Positive X runs uphill, positive Y points toward the shop and the road crown rises four centimetres per metre. The staging marks below describe the intended frame at 1920 × 1080.

| Subject | Mark | What to check |
| --- | --- | --- |
| Camera | X −465, Y 85, Z 113, pitch −1.5°, vertical field of view 54° | Keep the spire in frame above the parapet. |
| Daniel | X −165, Y −47, boots on the setts | One figure seen from behind. The foot contact should project near pixel (498, 931) from the top left. |
| Delivery | Horse and cart at X 395, Y 234, turned −15° | Keep a passage visible between Daniel and the horse. |
| Residents | Pair at X 675, Y −132 and seller at X 125, Y 404 | Check the two figures in the middle distance and the seller near the window. |
| Street | Left steps rising to the bridge near X 1180, watch window at Y 500 | Look for distinct layers from the near shop to the distant tower. |

## Camera and detective

[prepare.py](../../../tools/DC020/Hero/prepare.py) extracts Daniel from the existing `BellCloseFrames/StairStreet.glb` and samples the actual stone tops in `RainyCloseFrames/Courses.glb` under both boots. Daniel faces seven degrees toward the shop. The contact patch follows the uneven paving. The resulting `WatchDetective.glb` has SHA-256 prefix `0e4b274b1d5b`.

[hero.py](../../../tools/DC020/Hero/hero.py) checks for the two original coat and skin materials before placing Daniel. It masks those slots on the copied street only. The downhill stand-in must already be hidden. A level-specific `GameModeBase` override lets the fixed camera activate for Player 0 without changing the route used in earlier maps.

## Close-up architecture

[hero_front.py](../../../tools/DC020/Frontage/hero_front.py) builds one original Blender mesh to sit alongside the existing shop. [hero_shop.py](../../../tools/DC020/Frontage/hero_shop.py) adds the scroll bracket, mouldings and five hanging watches. On the other side of the street, [hero_verge.py](../../../tools/DC020/Frontage/hero_verge.py) adds the stair return, broken kerb edges and a coopered barrel.

The exported `HeroFront.glb` (`8ecb1d60ca04`) contains 29,852 triangles. Its 12 material slots match the names and order of the DC-019 frontage. [check_hero.py](../../../tools/DC020/Frontage/check_hero.py) checks the mesh against the inherited geometry and projects sample points through the new camera. The bracket comes within a few pixels of the top of the predicted frame.

## Street life

[build_market.py](../../../tools/DC020/Life/build_market.py) repositions the harnessed horse, cart, residents and goods from the [DC-017 delivery](../../../tools/DC017/Life/Delivery.glb). The `arrange` function removes the old slope before placing the wheels and hooves on the new side of the crown. The resulting `WatchMarket.glb` has SHA-256 prefix `ca63defecf94`. These figures are static.

[life.py](../../../tools/DC020/Life/life.py) checks the project, level and mesh digest in the import path. `stage_life` hides the inherited delivery on the new level only after placing the replacement. Its source mesh remains available to the earlier maps.

## Integration and correction

[WatchClose.py](../../../tools/DC020/Art/WatchClose.py) assembles the street in a separate map. The initial staging raised the belfry by 1.15 m to clear the parapet at the lower camera angle. It adjusted the shop lamps and connected the display lighting to the [wet road material](../../../tools/DC020/Art/surfaces_watch.py).

The first capture showed a grey hemisphere around (766, 744). Unreal rejected the starting position and placed its default pawn at the world origin. [clear_start.py](../../../tools/DC020/Art/clear_start.py) checks the first map and its backup, then moves the single player start from (−930, 85, 100) to (−10000, 0, 10000), behind the camera and above the street. The camera and visible staging stayed in place.

## Verification

The corrected map has SHA-256 `22dbf7c6b67beb3aefc2c72fe90949a23da6b0757a0fa7a1e4513e872ae60429`. Use `C:\Hackathon\DC015\WatchCloseFrames\Final` for the two native viewport captures, `Stage.log`, `Capture.log` and `SHA256.txt`. The parent directory holds the rejected first capture, and `First\WatchClose.umap` preserves its map.

| UE 5.9 D3D12 SM6 frame | SHA-256 prefix | Check at 1920 × 1080 |
| --- | --- | --- |
| [Preview, frame 91](Preview.png) | `f26f69b12b3d` | Wet stone is continuous at (766, 744), RGB 36, 39, 40. |
| [Hero, frame 121](Hero.png) | `37b8fd6b4eb9` | The same point reads RGB 37, 39, 40. Both boots meet the road near (495, 940). |

Both files here match the captures byte for byte. The game log confirms the map load and both viewport shots. The start selection warning is gone. To check the saved evidence without rebuilding, run this from the repository root on Shadow.

```powershell
& 'C:/Users/Shadow/Epic Games/UE_5.9/Engine/Binaries/ThirdParty/Python3/3.13/Win64/python.exe' -B tools/DC020/Art/run_clear_start.py verify
```

The [verifier](../../../tools/DC020/Art/run_clear_start.py) checked all 72 manifest entries and 239 pre-existing project files. QA confirmed that all 417 files in its broader baseline were unchanged. A separate GPT-5 reviewer checked the source guards, corrected map hash, game logs and both frames read-only. The implementation team reported GPT-6. Both reviews passed the fixed view.

The bell and clapper clear the bridge, the stair remains visible behind Daniel, and the red S sits close to the right edge. Compared with C, the left shelves and crates look blocky, the background has fewer people and the figures hold fixed poses. Reflections use approximate lamp positions. The non-Nanite virtual shadow map marking queue overflow persists in `Capture.log` at line 1712. No frame-time or memory benchmark was run.

## Preserved comparison

The baseline is `dc767e4`. Its saved `/Game/GaslightClose` has SHA-256 `1a228574260692afff03fb78cfbfcdec849859231ccace33c8b9f12952394c2e`. Use the [original launch command](../DC019/README.md#open-the-map) to see the 11-second Approach, Threshold and Portrait sequence. CityStudy’s `StudyMode.cpp` (`17a894507a9d`) still controls that route.
