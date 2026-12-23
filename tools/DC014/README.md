# Clockmaker Street · DC-014 comparison kit

This isolated experiment compares the same static subjects and three camera views. It does not port the game. The game remains in Unity URP. No paid service is required to prepare the kit. Do not publish the generated package as an asset collection.

## Inside the portable kit

1. Extract into a **new, short, writable directory** on your own Windows desktop, for example `C:\DC014`. Do not run inside the archive. Preserve the folder structure.
2. Run `Unity/ClockMatch.exe` once. It automatically renders three 1920 × 1080 frames to a fresh timestamped folder under `Unity/Captures`, records the device and exits. No Unity Editor installation or credentials are needed on that machine. The window can close within seconds. The included `Scene/Shared*.png` files are local Unity controls. The `Original*.png` files show the game-specific shading and are for context.
3. Open `Unreal/ClockMatch.uproject` in a compatible installed UE5 Editor. The project is content-only and targets the UE 5.6 Python API. Select the installed engine if prompted. Keep the built-in Python Editor Script, Editor Scripting Utilities and glTF Interchange support enabled. Save or close any other work before proceeding.
4. In the dedicated project use **Tools → Execute Python Script** to run the included `Unreal/Assemble.py` once. The script imports `Scene/Workshop.glb`, uses the imported bounds to fit yaw and unit scale, then adds the three cameras and an approximate lighting setup to `/Game/DC014/WorkshopMap`. Check the Output Log for `DC014 ready`. If the import fails, save the first error from the log. Do not overwrite a prior import. Use a clean extraction for a retry.
5. Wait for all shader compilation and texture loading to finish. Keep the level viewport open. Run `Unreal/CaptureNext.py` once per view, waiting for each PNG to appear in `Results` before requesting the next. The order is Shop, Daniel, Street. If automation is unavailable, pilot each named `Match_*` camera in the map and use a 1920 × 1080 high-resolution screenshot. Leave the original camera transforms and horizontal fields of view unchanged.
6. Save the three Unreal frames, Unity captures, the Unreal Output Log and hardware details outside the rented machine **before** removing it. Stop compute through the provider dashboard. Closing a streaming app alone may leave the computer running.

## Comparison rules

- Freeze the actor, props and camera in the same pose. Check scale, silhouette and cropping before interpreting material differences. Record version, resolution, screen percentage, quality, exposure and lighting settings.
- The control uses the highest active geometry in the export area, static skinned poses, base color maps capped at 2048 pixels on the longer side, material factors and projected UVs. World-space stone UVs are evaluated per vertex. Procedural weather, text, cutouts, transparent geometry, instanced-only trim and bespoke face and wet-stone shaders are outside this transfer.
- Unity positions are in metres with Y up. GLB reflects Z and reverses triangle order. Unreal positions are in centimetres with Z up. The baseline is 100 × (z, x, y), adjusted by a verified quarter-turn. The helper rejects unmatched bounds. The Unreal camera uses the 16:9 horizontal equivalent of Unity's vertical field of view.
- The lighting setup is **not photometrically calibrated**. See [the declared differences](Unreal/Lighting.json). An engine preference requires an actual UE render. A performance comparison additionally needs like-for-like runtime builds and repeatable measurements. Do not compare a Unity executable's FPS with editor viewport FPS.
- Treat Lumen, atmospheric fog and upgraded materials as a separately named creative pass. Keep the original controls. Review Daniel's skin, the bevels and glass around the clocks, and the wet road at full resolution. Do not judge compressed remote video alone.

## Rebuilding locally

Use an isolated copy of `game` under a `Builds` directory, with the same Unity version and project settings. Run the Editor with graphics enabled and `-batchmode -quit -force-d3d11 -executeMethod DetectiveCity.BellComparison.Export`. The output under `Builds/Comparison/<id>` is published only after all images and the model are ready. Ignore incomplete `.partial` directories. Run `python -B tools/DC014/verify.py <output>` from the repository root.

For a standalone Windows reference, copy `Unity/ClockMatchPlayer.cs` into the isolated project's `Assets` and `Unity/ClockMatchBuild.cs` into its `Assets/Editor`. Create the marker file `ClockMatch.scratch` at that disposable project's root and invoke `DetectiveCity.ClockMatchBuild.Windows` with `-buildTarget Win64` instead of the export command. This alternative stages the scene itself, writes new temporary assets and logs both the scene and Windows output paths. Never copy these temporary assets back to the main project.

## Local verification

Unity 6000.7.1f1 on a GTX 1050 generated 713,855 triangles, 46 finishes, 17 textures, nine source lights and three paired views. The Windows Direct3D 11 capture matched the three shared Editor PNGs byte for byte. The offline validator checked the container, buffer shapes, indices, finite attributes, world bounds, camera fields of view, eight supported axis and unit combinations, and rejection of incorrect bounds. A mocked Python run checked the expected camera requests and rejection of pre-existing assets. Independent BAND QA passed the source corrections. Actual Unreal import, image capture, cloud availability and interactive performance remain unverified.

[glTF support](https://dev.epicgames.com/documentation/unreal-engine/gltf-file-format-support-in-unreal-engine) · [Unreal Python scripting](https://dev.epicgames.com/documentation/en-us/unreal-engine/scripting-the-unreal-editor-using-python) · [Screenshot API](https://dev.epicgames.com/documentation/en-us/unreal-engine/python-api/class/AutomationLibrary?application_version=5.6)
