# Station Street asset register

Station Street uses the original composition in [the approved concept](GAME_DESIGN.md#approved-visual-direction). The concept image is a visual reference. The playable view comes from geometry, materials, Unity lights and a moving camera.

## DC-003 lead

[Grab3D Casual Man](https://grab3d.com/models/characters/man/) provides a [CC0](https://creativecommons.org/publicdomain/zero/1.0/) rigged character, including walk and run takes. The [rigged FBX](https://grab3d.com/dl/man-rigged/man-rigged.fbx) is stored as `Lead/Investigator.fbx`. The original base color and normal JPEGs are extracted unchanged. The URP shader adjusts the jacket and shoe palette in the game. Project code controls stride, rest pose, satchel and foot contact.

## Earlier character and street models

Mint marks the following downloadable models [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). Each link points to the individual listing. We imported the FBX files, extracted their embedded diffuse and normal JPEGs unchanged under unique names, and built URP Lit materials. The old hands-in-pockets model is still named `Detective.fbx` for the DC-002 study. DC-003 spawns the rigged lead instead. The other people are stationary.

- [palm tree](https://mint.gg/free-3d-models/palm-tree)
- [black sedan car](https://mint.gg/free-3d-models/black-sedan-car)
- [beige hatchback car](https://mint.gg/free-3d-models/beige-hatchback-car)
- [city commuter bicycle](https://mint.gg/free-3d-models/city-commuter-bicycle)
- [woman in jeans](https://mint.gg/free-3d-models/woman-in-jeans)
- [italian apartment building](https://mint.gg/free-3d-models/italian-apartment-building)
- [post street clock](https://mint.gg/free-3d-models/post-street-clock)
- [stucco apartment building](https://mint.gg/free-3d-models/stucco-apartment-building)
- [modern office building](https://mint.gg/free-3d-models/modern-office-building)
- [royal palm tree](https://mint.gg/free-3d-models/royal-palm-tree)
- [young man in leather jacket](https://mint.gg/free-3d-models/young-man-in-leather-jacket)
- [man in denim jacket](https://mint.gg/free-3d-models/man-in-denim-jacket)
- [victorian street lamp](https://mint.gg/free-3d-models/victorian-street-lamp)
- [woman in casual clothes](https://mint.gg/free-3d-models/woman-in-casual-clothes)

## Architecture, ground and lighting

[Poly Haven's asset license](https://polyhaven.com/license) identifies its assets as CC0. The following are the source pages for the imported files.

- [modular urban apartments facade](https://polyhaven.com/a/modular_urban_apartments_facade)
- [concrete pavement 02](https://polyhaven.com/a/concrete_pavement_02)
- [worn asphalt](https://polyhaven.com/a/worn_asphalt)
- [sandstone blocks 05](https://polyhaven.com/a/sandstone_blocks_05)
- [weathered brown planks](https://polyhaven.com/a/weathered_brown_planks)
- [brown leather](https://polyhaven.com/a/brown_leather)
- [venice sunset](https://polyhaven.com/a/venice_sunset)

The façade is assembled from selected modular meshes. The 1K surface sets supply base color and normal detail. Smoothness is tuned per material. The source roughness and mask maps are retained alongside the asset sets. The environment uses the 2K Venice Sunset HDR. The scripted café furniture, striped canopy and collision volumes are project code.

## Scope

The scene is a rendering and movement test. The clock, people and vehicles are scenery. The mystery and question system continue to live in the separate neighborhood scene. No commercial service, in-game AI generation or external network connection is required to run Station Street.
