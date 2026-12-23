# Clockmaker Street · DC-012

23 December 2026 · The Last Bell · Edinburgh 1890

## Same street, same cameras

These are unedited Unity Editor PNGs at 1920 × 1080 on the GTX 1050 with Ultra quality and Direct3D 11. The before images came from a fresh capture of the DC-010 street before changing the game code. The after images came from the final DC-012 source. The entrance and horse baselines matched the existing DC-010 images byte for byte. The other three baselines are included here. Each row opens a full-resolution frame.

| View | Before | After | Look for |
| --- | --- | --- | --- |
| Entrance | [Original](../Street010.png) | [Revised](Street.png) | Reflected light across uneven pavers, cooler distance and window planting |
| Fruit stall | [Original](StallBefore.png) | [Revised](Stall.png) | Shelves, jars, lamp, stems and the clear handoff area |
| Watchmaker | [Original](ShopBefore.png) | [Revised](Shop.png) | Brass fanlight, shelf depth, lining and open pocket watch |
| Bend | [Original](BendBefore.png) | [Revised](Bend.png) | Damp gutter following the turn and the reflected lamp |
| Delivery | [Original](../Horse010.png) | [Revised](Horse.png) | Wheel contact shadows and the bookshop medallion |

The capture logs matched on camera position, rotation, vertical field of view and actor location for all 15 views. Positions are in metres and angles in degrees. The first five pairs linked above are a selection from this run.

| Capture | Position | Euler angles | FOV | Actor |
| --- | --- | --- | --- | --- |
| Street | (1.522, 1.525, -6.145) | (1.40, 356.00, 0.00) | 52 | (0.350, 0.022, -3.000) |
| Face | (0.709, 1.684, -1.733) | (4.59, 198.74, 0.00) | 33 | (0.350, 0.022, -3.000) |
| Hand | (-0.720, 0.905, -2.535) | (5.19, 116.27, 0.00) | 28 | (0.350, 0.022, -3.000) |
| Facade | (1.250, 2.450, 5.550) | (331.08, 238.04, 0.00) | 54 | (0.350, 0.022, -3.000) |
| Horse | (2.631, 1.530, 1.540) | (5.85, 277.35, 0.00) | 52 | (0.350, 0.022, -3.000) |
| Stall | (-0.750, 1.880, 8.600) | (10.06, 236.18, 0.00) | 42 | (0.350, 0.022, -3.000) |
| Exchange | (-1.950, 1.590, 7.510) | (8.39, 242.22, 0.00) | 23 | (0.350, 0.022, -3.000) |
| Pull | (2.631, 1.530, 0.210) | (5.85, 277.35, 0.00) | 52 | (0.350, 0.022, -3.000) |
| Stop | (2.631, 1.530, -1.180) | (5.85, 277.35, 0.00) | 52 | (0.350, 0.022, -3.000) |
| Shop | (0.838, 1.645, 0.133) | (1.40, 73.00, 0.00) | 52 | (3.639, 0.142, 1.983) |
| Uphill | (1.443, 2.027, 8.603) | (1.40, 0.00, 0.00) | 52 | (0.496, 0.539, 11.960) |
| Bend | (-1.133, 2.150, 12.000) | (352.66, 20.32, 0.00) | 55 | (0.496, 0.539, 11.960) |
| Return | (-0.600, 1.525, 0.380) | (1.40, 180.00, 0.00) | 52 | (0.350, 0.022, -2.977) |
| Bay | (-2.250, 1.620, -6.840) | (0.00, 192.44, 0.00) | 58 | (0.350, 0.022, -2.977) |
| Court | (1.180, 1.690, -3.970) | (339.46, 190.66, 0.00) | 68 | (0.350, 0.022, -2.977) |

## Implementation and checks

- `BellWeatherLights` and `BellWeather` balance cool sky fill against warm lamps, adjust grading and feed the rain and mist cards to `BellWeatherVeil`. `BellWeatherStone` uses surface normals and viewing direction to break up the specular highlights. The effect approximates lamp reflections and does not check for intervening objects.
- `BellBlock` assembles `BellArchitectureDetails` and `BellArchitectureMarket` in the existing street batches. The signs, planted windows, draped cloth, leaves, produce and stall equipment stay inside the existing street layout. `BellShop` adds the fanlight, shelf and watch as visual props. The case logic is unchanged.
- `BellTailorCloth` adds weave and a damp hem. `BellResidents` varies the constable's timing. `BellCarriage` exposes the cart to `BellWeatherContacts`, which samples `BellCarriageCart.WheelCentre` for moving wheel shadows in the shared contact mesh.
- BAND technical art, gameplay and narrative contributors worked on this pass. Independent BAND source review passed after corrections to leaf geometry, gutter alignment and pocket watch clearance. The reviewer also checked the final book sign position. The name is readable in both the entrance and horse frames.
- Unity 6000.7.1f1 completed the Editor capture and controller checks for the shop, incline, return and both street stubs. The Windows player built in an isolated project. No paid assets or rented compute were used.

## Windows comparison

| Player | Mean FPS | p95 interval | p99 interval | Intervals over 22.22 ms | Time in those intervals |
| --- | ---: | ---: | ---: | ---: | ---: |
| [Bell010Tailored](Before.json) | 91.35 | 13.17 ms | 15.79 ms | 9 of 3,815 | 0.28 s |
| [Bell012Final](After.json) | 82.66 | 14.76 ms | 19.95 ms | 24 of 3,452 | 0.89 s |

The mean fell by 9.5% and remained above the 60 FPS target. Long intervals became more frequent. Both players reported a sampled texture peak of 90,609,088 bytes. This counter measures textures only. The separate adapter-wide memory sample peaked at 991 MiB before and 960 MiB after, including other applications.

Both runs used the same scripted eight-stop route, seed 8008, real-time lighting, Windows Direct3D 11 and Ultra at 1920 × 1080 on an i7-8550U and a GTX 1050 with 4021 MiB. The revised player ran first. Each interval includes a synchronous one-pixel readback after an offscreen camera render. Neither run returned GPU timestamps. A single pass per build can vary with temperature and background work. These measurements cannot establish interactive frame pacing, input feel, audio quality or browser performance.

**Next step** — Review the street in motion on the target PC, especially the turn, mist and wheel contacts. Compare the visual gains with frame pacing before expanding the area or renting hardware.
