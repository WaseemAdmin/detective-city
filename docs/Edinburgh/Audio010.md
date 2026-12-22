# Clockmaker Street audio · DC-010

All times below refer to the supplied high-quality Freesound MP3 previews decoded locally. Both source pages mark the recordings [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/). The project ships only the edited mono WAV files under `game/Assets/StationStreet/Resources`.

| Assets | Source | Edit |
| --- | --- | --- |
| `BellRainField.wav` | [Soft Rain Loop, _lynks, Freesound 595717](https://freesound.org/people/_lynks/sounds/595717/) | Stereo average, 5.000–17.000 s, 250 ms equal-power loop seam using 4.750–5.000 s as pre-roll, decimated from 44.1 kHz to 22.05 kHz after a three-tap low-pass filter. Peak 0.29 FS. |
| `BellHoofStone01.wav`–`04.wav` | [G38-10-Horse Walks on Pavement, Craig Smith, Freesound 437103](https://freesound.org/people/craigsmith/sounds/437103/) | Smith digitized the archival USC Cinema sound effects recording. Selected 15.274–15.454, 15.843–16.023, 18.014–18.194 and 20.844–21.024 s, after the film-perforation noise. Kept 48 kHz mono, applied a gentle high-pass filter and faded the first 4 ms and last 37 ms of each impact. Peak 0.58 FS per clip. |

`BellAudioClips.cs` synthesizes the distant wind and timber rattle. `BellAudio.cs` plays the rain and distant bed from fixed street positions, and triggers one hoof sample at each committed landing. The `M` toggle saves the Clockmaker Street preference. The first settled delivery logs a single `BELL audio` line during interactive Play Mode. `outputPeak` samples the current listener mix, while `hoofPlays` counts dispatched one-shots.
