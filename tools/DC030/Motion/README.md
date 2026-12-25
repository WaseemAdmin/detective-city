# DC030 · Detective Muir movement

The source overlay retains the controller’s speeds, key handling, movement sweeps and watch view. Use LightingFinalSutherlandPassage and a single compiled candidate DLL for the paired instrumented route. The inherited DLL and captured baseline stay in the DC029 project. Desktop owns staging, the build and Unreal runs.

## Candidate settings

- **A** uses the default BP_DanielFit, inherited gait and camera. Add `-Muir1890 -MuirRunTest -MuirMotionReport -MuirSoles=C:/Hackathon/DC030/Stage/Saved/Motion/SolesA.json`.
- **B** loads BP_Daniel030. Add `-Muir1890 -MuirRunTest -MuirMotionReport -Muir030 -MuirSoles=C:/Hackathon/DC030/Stage/Saved/Motion/SolesB.json`.

The C++ overlay is under Source. MuirPose verifies the calibration asset against the loaded wardrobe. A valid profile enables measurement in both variants. B uses the new gait, foot correction and camera assistance. Without a profile, B still supports matched photography and gait and camera evaluation.

The calibration script read the verified previously fitted and new FBXs. A uses the original rigid foot weighting at the heel and forefoot. B uses the foot bone at the heel and the ball bone at the forefoot. Each point represents a real underside vertex nearest the middle of its measured region. A and B have a 2.85 cm flat idle datum. A uses its inherited street and interior lift settings.

## Changes and evidence

- MuirGait resumes the active weighted pose on a brief interruption. It carries normalized cycle phase onto a newly selected moving loop. The original loop set remains in use. Dedicated start and stop clips need a separate phase and rig fit check.
- MuirContact evaluates two fitted points under each shoe against the controller’s continuous height profile. It applies a bounded two-bone correction without lengthening the leg. A short lock can hold the heel or forefoot during likely stance. This requires paired evidence on surfaces of different height and on turns. The height profile omits individual sett relief.
- MuirMotion rotates the view down around the already swept eye when the ground beneath the boots would approach the lower edge. The correction eases and fades as the player looks upward. The fixed matched and watch views use their existing lenses and positions.
- The native motion.csv records the world-space points after the body refreshes its bone transforms. It lives beside the original route.csv and run.csv. Use `compare_motion.py <A-output-directory> <B-output-directory>` to summarize projected lower-edge crop, clearance and potential stance drift. The projections are point estimates. Check actual boot silhouette, occlusion and foot planting in the neutral and dusk captures before visual acceptance.

The two private profile files were produced with Blender 5.3.1. On the baseline FBX, each boot had 64 flat tread vertices. The fitted B sample points agree on the 2.85 cm flat lift. The overlay still needs Desktop compilation and the paired controller test.
