# Evidence and remaining risks

These findings summarize local logs. See the [profile](Audit/Profile.json) and [recorded route](Audit/route.csv). Normal is a real-time offscreen game. Detail and Coverage are controlled camera tests. Route and Second are windowed passage tests. They exercise the controller with simulated input. All use DX12 SM6 and the existing 1890 renderer.

| Topic | What the evidence supports | Remaining risk |
|---|---|---|
| Nanite | r.Nanite=1. No Nanite material fallback or failed material compilation identified in Normal. The saved DC027 profile also reports zero fallback across four runs. | No asset-by-asset visualization. |
| Virtual Shadow Maps | Normal reproduces the non-Nanite marking job queue overflow. | Performance risk. It does not establish why contact looks weak. Measure affected casters before changing anything. |
| Streaming and startup | After PlayLater, 181 of 183 Current/Wanted texture rows matched, two exceeded request (512 vs 256 and 256 vs 128). No shortfall in this sample. Earlier 100-frame profile reports 100% requested data. | Startup PSO stalls were logged. No universal shader-fence or per-angle residency guarantee. Use the stable late pair, exclude early Street. |
| Lighting | Normal reports GI and reflection methods 1, Nanite on and r.RayTracing=0. Prior profile shows TSR, VSM, volumetric fog and Sky Atmosphere enabled, Substrate off, screen percentage automatic. | Output pixels do not establish internal resolution. The DC026 hardware RT skin issue was not retested or reproduced on this default path. No migration. |
| Rain | NS_DuskRain active at frame 464. Compare [rain on](Audit/RainControl.png) and [particles off](Audit/RainOff.png). | No new per-emitter count, shelter, splash, overdraw or isolated GPU cost measurement. |
| Character and street | BP_DanielFit_C_0, 31 tagged solids and the named world loaded. Face, Body, Road and Depth show tailoring, contact, horse and water problems. | Rig, foot slip, exact shadow cause, hoof mechanics and collision clearance in oblique approaches remain unresolved. |
| Performance | Saved DC027 Profile.json, A4500, 1080p, five-core launch limit, 100 matched opening samples starting around frame 348 in a fixed-step run. Median/p95 frame 17.373/21.917 ms, GPU 10.928/12.084 ms, max frame 45.821 ms. | This is prior short-run telemetry. No sustained FPS claim from it or from video encoding. |
| Controls | See [the route report](ROUTE.md). An actual windowed failure and a subsequent pass both count. | Test ordinary mouse focus and oblique entry before promising reliability. |
| Review | Same-family independent Band critiques complete. | Different-model DC027 implementation review, publication and director acceptance outstanding. |
