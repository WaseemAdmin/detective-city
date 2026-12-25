# DC029 | Lighting comparison implementation

[Advisor review](../../docs/DC029/README.md) · [Editor work](Art/README.md)

The director approved the selected DC028 B map at revision a72ef7b as the foundation. The Band Coordinator could not resume its conversation, so Desktop coordinated the existing specialists directly. Technical Art was the only editor writer. Design reviewed the street at gameplay scale. Desktop owned isolation, rendering checks, game runs, delivery and the manual preview.

## Workstation sequence

These are workstation scripts for the existing private Unreal project. They depend on the previously acquired content and shader graph tools. They will refuse occupied build or capture destinations. The public repository alone cannot rebuild the game.

1. Run `python -B tools/DC029/isolate.py` once. It checks the DC028 manifests, creates independent Control and Stage trees and records 3,975 hashes. The A camera runs open BenchmarkBSutherlandPassage in Control.
2. The `Art/editor.py audit` and `Art/editor.py build` runs produced the survey and LightingBSutherlandPassage. Its reduced cask height prompted a separate clearance correction. The first correction attempt stopped when it found BlockAll on a decorative actor. Unreal had already persisted an unchanged template clone. The recovery in `Art/editor.py final` is specific to that clone and its failed log. It checks and backs up that exact file, so it cannot be replayed against a blank project. The playable map is `/Game/LightingFinalSutherlandPassage` (SHA-256 `27388003ea4160e0cb4c406219b115b6364e790a3176c5d58353f9cc315bf59f`). It preserves the actor’s inherited collision and its exclusion from the controller’s 31 dedicated blockers.
3. In the capture scripts, A is the unchanged control, B denotes the initial lighting study, Final is the selected software study published as B, and C is the same corrected map under a per-process hardware override. No renderer migration or changes to DefaultEngine.ini are required.
4. Use `capture.py A Play Matched Road Facade Bridge Contact Sign` and `capture.py Final Play Matched Road Facade Bridge Contact Sign Route`. Use `capture.py C Play` to investigate hardware tracing with the same ordinary camera. Each view starts a new game. The Route command exercises the existing automated watch and movement checks at real-time speed. `movie.py` separately records a visible passage test through Windows Graphics Capture.
5. Run `measure.py A Final C` to verify renderer settings, camera vectors, controller and profiler timing. For dynamic traversal the script reports all 900 samples without a fixed-camera check. `pairs.py` copies the original PNGs, joins the views and verifies both halves against decoded RGB pixels. Run `isolate.py verify` again after play.

The ordinary-camera run and the moving route serve different purposes. The former reproduces framing under a repeatable opening pose. The latter exercises real-time movement, streaming, the doorway and watch. Neither measures human input latency. The stills use screen-space effects, so view-dependent reflections and shadow behavior should also be checked in motion.
