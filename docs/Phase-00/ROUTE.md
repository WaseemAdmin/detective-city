# Route evidence | DC027

[Watch or download the recorded route](Recordings/Gameplay.mp4). Log names below identify local runs. Raw logs remain private.

The historical MuirRunTest passed 1,880 passage samples, running and reversal checks. It is not the source of the new walking video.

- Audit/Route.log records a failed windowed attempt at step 3 after 611 frames. Heading ended at 116° against a 90° target. The test allows eight seconds per step. Physical mouse interference is possible but unproven.
- Audit/Second.log passed step 26 in 1,923 frames with unattended and NoMouseCapture flags. The GDI recordings were incomplete or frozen and are excluded from review.
- Audit/Capture.log passed step 26 in 1,788 frames under the same test flags. The F request at 877.38 cm did not open inspection. At 149.15 cm it opened and closed. GameplayScreenshots/Entry, JambHigh, JambLow, Threshold, Workshop, Bench, Watch, Exit and Return are original PNGs from this run. Audit/route.csv records the sequence. Ordinary manual input remains unverified.

Recordings/Gameplay.mp4 is continuous window capture through FFmpeg Windows Graphics Capture, 37.83 s, 30 fps output, 2400 × 1350 desktop capture surface. Unreal stills are 1920 × 1080. The video is silent, with engine warning text retained. It includes simulated movement, stops against each jamb and an abrupt close view of the bag. Inspect 0 s street, 3 s turn, 9 s lateral stride, 19 s workshop, 25 s watch, 30 s return through the shop and 37 s outdoors. Encoding cadence is not a GPU benchmark. Use PlayLater for settled quality, not the video startup.
