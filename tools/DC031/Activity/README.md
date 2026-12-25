# DC031 · Stationary street activity

The living street keeps the DC030 gameplay DLL. Art calls the editor helper while saving the new /Game/LivingSutherlandPassage. Each accepted actor gets an additive Level Sequence under /Game/DC031/Activity. These sequences drive only their named skeletal mesh components. They contain no root transform, camera, sound, event or player tracks.

## Art integration

Import activity.py from this directory. Pass one Routine per tagged actor to install. Use the actual component name and the full Unreal path of the approved clip.

```python
from activity import Routine, install

audit = install([
    Routine("Horse", horse_component, horse_idle_path, horse_ear_bones,
            fixed_bones=horse_fixed_bones),
    Routine("Residents", residents_component, residents_idle_path, resident_head_bones,
            fixed_bones=resident_fixed_bones, phase_seconds=2.0),
])
```

Tag the actors DC031.Horse and DC031.Residents. Driver, Reader and Worker are available for separate proven rigs. Leave unverified roles out. An empty list creates no sequences. The helper requires 31 inherited blockers and rejects duplicate actors or prior sequence assets. The call returns the actor, component, sequence player, exact clip and measured pose deltas. Art owns the world save and reports placements and weighted geometry clearance.

## Choreography

The stationary draught horse’s ears can turn to two different sounds during a 6–8 s loop, with small movements spaced by quiet holds. Keep the existing draught proportions, hoof placement, collar and traces. Use the approved weighted surface and clip. The two workers by the bridge can hold the transaction while one looks toward the letter and the other acknowledges him. The reader can tilt toward a different window clock on a separate beat. Quiet holds fill out a 12–16 s cycle. Preserve the letter grip, hand poses, feet and each existing footprint. Avoid a one-second reaction that visibly repeats.

No seated driver clip was verified when the interface was defined. The inherited static horse and residents do not qualify as animation input. The verified human ACCAD clips do not provide horse motion. Any rigging on the draft body is an authored adaptation of the real licensed surface. A separate horse take or moving cart needs its own contact and route work.

## Verification

The helper requires an exact mesh and clip skeleton match. It samples compressed bone poses at a 60 fps display rate. It checks the root and specified fixed bones throughout, all bones at the loop seam, and actual motion on the named animated joints. A root-only rig needs Art’s separate weighted-vertex audit for stationary hooves, tack, hands or props. Bone samples alone cannot prove full mesh stability or visible play result.

Each Level Sequence plays its complete loop at a fixed offset with camera cuts disabled. Animation notifies are skipped, so a stationary horse adds no hoof impacts. Desktop’s existing spatial rain is a separate SoundWave and actor.

Use the matched Horse and Residents views and a continuous native segment to verify motion, seam, actual mesh separation and no new clipping. Confirm the shared route, both jambs, the watch and return on the unchanged controller. Renderer, audio mix capture and QA acceptance are measured by Desktop separately.
