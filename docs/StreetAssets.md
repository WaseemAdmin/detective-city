# Station Street asset register

## Clockmaker Street · DC-010

* The lead uses [Human Head by Grab3D](https://grab3d.com/models/anatomy/human-head/) under CC0. The publisher discloses AI assistance. The team reduced the head to 41,154 triangles, preserved the UV seams and fitted it to the existing Casual Man skeleton. The two embedded maps and reduced geometry live in `StationStreet/BellLead`.
* The walk and run adapt **Open Motion Project by ACCAD/The Ohio State University**, [source recordings](https://accad.osu.edu/research/motion-lab/mocap-system-and-data), [Creative Commons Attribution 3.0 Unported](https://creativecommons.org/licenses/by/3.0/). Detective City selected cycles from Male1 B3 and C03, transformed the measured directions, blended the loop boundaries and retargeted them by distance. See [full credits, sample ranges and source hashes](../game/Assets/StationStreet/BellLead/Credits.txt). Include those credits with any distributed game or motion sample.
* The [Poly Haven façade kit](https://polyhaven.com/a/modular_urban_apartments_facade) and the existing Mint Clydesdale are CC0. The team reused the imported architecture and built a custom leg rig for the horse.
* The [audio register](Edinburgh/Audio010.md) records the CC0 rain and pavement recordings, their authors and the selected intervals. The distant street bed is synthetic.

## Clockmaker Street · DC-009

The source files in `game/Assets/StationStreet/BellScans` are unmodified JPEGs. The Unity import settings mark colour as sRGB, normal maps as tangent-space normals and combined material maps as linear data. All ten importers enable mip streaming. The asset names and checksums are recorded in the [material manifest](Edinburgh/Scans009.md).

| Set | Provenance | Source maps |
| --- | --- | --- |
| [Bricks 096](https://ambientcg.com/view?id=Bricks096) | ambientCG, [CC0](https://docs.ambientcg.com/license/). The supplier identifies surface photogrammetry. | [1K archive](https://ambientcg.com/get?file=Bricks096_1K-JPG.zip), colour and OpenGL normal |
| [Wood 080](https://ambientcg.com/view?id=Wood080) | ambientCG, CC0. The supplier identifies surface photogrammetry. | [1K archive](https://ambientcg.com/get?file=Wood080_1K-JPG.zip), colour and OpenGL normal |
| [Old Sandstone 02](https://polyhaven.com/a/old_sandstone_02) | Dimitrios Savva, Poly Haven, [CC0](https://polyhaven.com/license). Approximate width 1.53 m. | [2K file index](https://api.polyhaven.com/files/old_sandstone_02), diffuse, OpenGL normal and packed ambient occlusion, roughness and metalness |
| [Weathered Peeling Timber](https://polyhaven.com/a/weathered_peeling_timber) | Dimitrios Savva, Poly Haven, CC0. Approximate width 1.10 m. | [2K file index](https://api.polyhaven.com/files/weathered_peeling_timber), diffuse, OpenGL normal and packed ambient occlusion, roughness and metalness |

The Poly Haven listings do not specify a capture method for these individual materials. The two ambientCG sets provide explicit evidence for the photogrammetry requirement. The existing [Poly Haven modular façade](https://polyhaven.com/a/modular_urban_apartments_facade) is a kit for local architectural detailing. The finished street is fictional.

## Clockmaker Street · DC-008

| Asset | Provenance and rights | Local preparation |
| --- | --- | --- |
| [Clydesdale Horse](https://mint.gg/free-3d-models/clydesdale-horse) | Mint, CC0. [Static FBX](https://mint.gg/free-3d-models/download/clydesdale-horse.fbx) | Retained the source under `Assets/StationStreet/BellClyde` and extracted both embedded JPEGs without recompression. The readable mesh allows local animation. No skeleton or clips arrived with the model. |
| [Arabian Horse](https://grab3d.com/models/animals/arabian-horse/) | Grab3D, [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). [Rigged FBX](https://grab3d.com/dl/arabian-horse-rigged/arabian-horse-rigged.fbx) | Preserved the 24,507,164-byte file as `Assets/StationStreet/BellHorse/Horse.fbx`. Extracted its base colour and normal JPEGs byte for byte. The local `HorseCoat` material uses these maps. Both importers enable mip streaming. |
| [Misty Dawn](https://polyhaven.com/a/misty_dawn) | Poly Haven, [CC0](https://polyhaven.com/license). [2K HDR](https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/misty_dawn_2k.hdr) | Preserved the original Radiance panorama at `Assets/StationStreet/misty_dawn_2k.hdr`. |

The Arabian's source mesh spans 0.746 m across and 2.40 m along the body. Its highest point is 2.076 m above the hoof plane in the source pose. The five embedded takes are idle, walk, run, jump and canter. Reserve it for future riding. The Clydesdale stands at the freight cart. A ridden horse and moving carriage would require separate motion, traction, contact and clearance tests.

Source integrity checks (SHA-256)

- Clydesdale FBX `88f95688575a2233ab7f08f603e9c08e050a93390be314bf16485326206130ce`

- Arabian FBX `A42E30FBE6F8FA054665E06298D7ECD7390887B9282B4238685747D5AE16D3EC`
- Misty Dawn HDR `04C1514B2DD4C2E7DF65DD20C2AC37072D29E329D389BB2A5FE38C7D5CD32A5D`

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

## Interwar harbour study

DC-005 uses original geometry built in Unity for the parked cars, enclosed galleries, limestone tenements, gates, overhead lights and bell tower. The sedan, hatchback, office tower and palm source assets remain available in the project for older scenes but the street no longer instantiates those models. The setting is fictional. The date is an art direction estimate. The far buildings, character clothing, stationary pedestrians, shop signs and bicycle remain a mix of periods.

The visual reference for stone walls and painted wooden galleries is [Malta's illustrated planning guidance, page 187](https://parlament.mt/media/80420/06651.pdf#page=187). The [Frist Art Museum photograph of a 1930 automobile](https://fristartmuseum.org/wp-content/uploads/Art-Deco-Educator-Guide-Images.pdf#page=4) informed the proportions of the upright grille, fenders, wire wheels, running boards and spare. The project includes no images or geometry from those references.

## Photographic materials · DC-006

Four [CC0 Poly Haven scans](https://polyhaven.com/license) supply colour, OpenGL normal and packed occlusion/roughness/metalness (ARM) maps in 2K JPEG. The sky remains the existing Venice Sunset HDR panorama. The scene references the scans directly. The station investigation does not need to load them.

| Source | Use |
| --- | --- |
| [Cobblestone Floor 02](https://polyhaven.com/a/cobblestone_floor_02) | Worn paving around the clock and café |
| [Stone Floor](https://polyhaven.com/a/stone_floor) | Road and approaches through both gates |
| [Old Stone Wall 02](https://polyhaven.com/a/old_stone_wall_02) | Limestone walls, belfry and city gate |
| [Damaged Plaster](https://polyhaven.com/a/damaged_plaster) | Exposed masonry, worn paint and variation in glazing |

The scans are project textures. The bodywork, cabin structure and street furnishings are generated locally. Window reflections approximate the sky with the panorama and change with viewing angle. They do not reproduce the view of each opposite façade.
