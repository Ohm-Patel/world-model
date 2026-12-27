# Implementation checklist

**26 December 2026** · 53 proposed tasks · 360 hours plus 20% reserve · one developer

Use this file for planned tasks and acceptance criteria. Read [STATUS.md](STATUS.md) for current progress, blockers and approved decisions. Check off a task when you can point to its evidence. Add the commit, dataset revision, hardware and result to your run log. All time and performance numbers are targets. The interfaces below are proposals.

## What to build first

The user pauses a phone video, walks away from the filmed path at eye level, then returns to the same frame. Keep the recorded clock fixed during exploration. Use one prepared scene for walking and free camera. The browser should keep working with the optional repair service offline.

Start with A1 and A2. After A3, run the synthetic cube test before diagnosing a real scene. The first complete offline milestone is C4. A convincing 20 cm sidestep at the desk is more important than a large walking area.

| Outcome | Required work | Effort before contingency |
|---|---|---|
| Phone video to private walking demo | A–F | 160 h |
| Optional assisted subject at two times | G | 40 h |
| Research, serving, evaluation and report | H–L | 160 h |

For the desk test, use a fixed lens and film three separate clips.

1. **Source.** Move sideways in a slow 20–30 second arc around a textured desk. A book should partly hide a mug at first. Reveal the mug during the arc and return toward the start.
2. **Check.** Film the same scene from a second path. Keep it out of reconstruction. Compare real and rendered views from matched poses.
3. **Negative control.** Pan in place. The pipeline should flag insufficient camera translation for walking.

## Work that can overlap

| Earliest trigger | Independent work | Wait for this before integration |
|---|---|---|
| Project start | Film three clips, pin builds, request data and reserve hardware | Local A1 and A2 before decoding |
| A3 and A4 | D1 player fixture, F1 upload validation, H1 CPU uncertainty and I1 split registry | D2 needs timestamps with poses and D3 needs a real asset |
| B2 | B3 intermediate poses, B4 scale, G1 trial masks | Refit with static features if movement biases poses |
| C1 | C2 export, C3 auxiliary buffers and browser work | C4 needs both outputs |
| C2 and C3 | E1 collision, E3 visibility, H2 uncertainty and D3 alignment with their listed prerequisites | E4 merges physical and visual checks |
| C4 | Prepare source-only fits for I2. Start the long training-data runs here | I3 needs H2 and I2 |
| D4 | K1 mock request after F1, controller tests and assisted foreground preparation | K3 needs E5, K2 needs J3 |
| I4 | J1 training inputs and L1 scoring protocol once H4 passes | Keep model selection separate from final reporting |
| J3 | K2 endpoint, K3 comparison panel, offline ablations and demo capture | K4 uses the frozen J5 checkpoint |
| J5 | Run locked metrics separately from app profiling | L4 joins L2 and L3 |

With one GPU, schedule long fits overnight. Use the CPU for browser work, mask review, validation utilities and plots. Dependencies below are precise task prerequisites. The week labels assume a solo schedule with G included.

## Proposed module boundaries

Use one repository. Start with `worker/` for the offline Python pipeline and `contracts/` for shared schemas and test fixtures. Add `web/` for the React, TypeScript, PlayCanvas and Rapier viewer, `api/` for FastAPI and `ml/` for experiments as those tasks start. Keep the supplied `kit/` checks and `docs/` in place. An offline command-line run should work before introducing the job queue.

The worker publishes a versioned scene manifest after validating the playback video, timestamped camera track, visual asset, collision mesh and supported viewing region. Keep the physical boundary separate from the visual coverage estimate. The optional repair service receives a scene revision and a camera pose. Discard its response if either has changed.

| Owner | Interface to implement | Regression fixture |
|---|---|---|
| worker/media | decode(video) → frames and presentation map | Portrait, variable FPS, cut and missing frame |
| worker/geometry | solve(sources) → sparse map, cameras, metric alignment | Synthetic cube, measured desk and pan |
| worker/localize | localize(frame, frozen_map) → pose or rejection | Known camera removed from the track |
| worker/splats | fit(sources, map) → scene checkpoint | Two planes and a held-out walk |
| worker/export | package(scene, track) → manifest and browser assets | Identical landmarks before and after import |
| web/player | enter(media_time) → bookmark and resolved pose | Seek race and unsupported time interval |
| web/motion | step(input, dt, collision, cells) → valid eye pose | Wall slide, blocked spawn and bad turn |
| api/jobs | submit, retry, inspect, cancel, delete | Crash, retry and delete during fitting |
| ml/buffers | render(scene, camera) → RGB, Z, alpha, U | Empty ray and known color mixture |
| ml/reference | warp(sources, target_camera) → statistics and support | Occlusion behind a pole |
| ml/repair | predict(features, support) → corrected RGB | Identity without support |
| ml/eval | score(predictions, labels, frozen_protocol) → per-scene table | Blur, shifted edge and identical images |
| api/views | compare(scene_revision, pose, intrinsics) → registered pair | Delayed response after movement |

## Task list

### A · Capture and fixtures

Week 1 · 20 h

[ffprobe](https://ffmpeg.org/ffprobe.html) · [OpenCV cameras](https://docs.opencv.org/4.x/d9/d0c/group__calib3d.html) · [Presented frames](https://developer.mozilla.org/en-US/docs/Web/API/HTMLVideoElement/requestVideoFrameCallback)

**In parallel**  Build a player against the synthetic camera fixture while GPU access is being arranged. Request public dataset access now if you expect to train on it.

- [ ] **A1** (4 h · start here) Use the [module layout](#proposed-module-boundaries). Pin the local Python setup first. Record the PyTorch, CUDA, COLMAP and JS environments as needed. Save version and device reports per run. Mark A1 complete only after both checks below pass.
  - **Verify**  A fresh checkout can run a CPU fixture (A1 local). Before C1, a separate GPU smoke test renders one Gaussian with a finite gradient (A1 GPU).
- [ ] **A2** (4 h · start here) Capture the three clips. Measure a visible length and mark five asymmetrical landmarks. Record consent and separate capture, check and rejection inputs.
  - **Verify**  Store a small manifest with hashes and roles. A test fails if the second path enters the source list.
- [ ] **A3** (5 h · needs A1 local) Implement projection, inversion, pose serialization and scene similarity transforms in Python. Export a synthetic cube fixture for TypeScript.
  - **Verify**  A +0.10 m camera step at fx=800 px moves a point at 2 m left 40 px and a point at 4 m left 20 px.
- [ ] **A4** (4 h · needs A1 local, A2) Probe streams, normalize orientation and color, decode in presentation order and write the frame map. Generate a playback proxy if the original codec is unsupported.
  - **Verify**  Compare first, middle and final frames with the decoded source. Include a portrait and a variable-rate test case.
- [ ] **A5** (3 h · needs A4) Select sharp, overlapping, nonduplicate keyframes. Start near 3–5 frames/s, retaining denser candidates around rapid motion. Export an indexed contact sheet.
  - **Verify**  The useful clip retains the turn and return. The negative clip triggers a parallax check regardless of duration.

**Complete when**  The source, check and negative clips have distinct IDs. A browser seek and a decoded frame refer to the same image.

### B · Poses and track

Week 2 · 20 h

[COLMAP tutorial](https://colmap.github.io/tutorial.html) · [Pose conventions](https://colmap.github.io/format.html) · [PnP](https://docs.opencv.org/4.x/d5/d1f/calib3d_solvePnP.html)

**In parallel**  Viewer work can start with one calibrated keyframe. Solve more timestamps during worker idle time. On a single GPU, queue competing jobs.

- [ ] **B1** (6 h · needs A3, A5) Run COLMAP with one camera for a fixed-lens clip. Add loop matches if the path returns. Compare exhaustive matching on small failing sets. Log camera count and point tracks.
  - **Verify**  Plot registered centers, viewing directions, sparse points, focal length and connected components. Check that the loop returns.
- [ ] **B2** (5 h · needs B1) Parse image names into frame IDs, invert extrinsics and export undistorted intrinsics. Reproject tracked landmarks into ten frames and overlay the observed feature positions.
  - **Verify**  On a good clip target at least 90% keyframes in one component and median reprojection error below 1.5 px at solve resolution. Inspect the 95th percentile too.
- [ ] **B3** (5 h · needs B2) Localize intermediate frames against fixed map landmarks with PnP and RANSAC. Use center interpolation and quaternion SLERP only for short verified gaps.
  - **Verify**  Deliberately withhold ten mapped frames. Compare estimated and known poses via projected landmarks. Flag long gaps and high angular acceleration.
- [ ] **B4** (4 h · needs B2) Estimate up from a floor plane and verify its sign from camera centers. Set scale from the measured length. Provide a manual floor and two-point scale correction.
  - **Verify**  Overlay a floor grid and one independent reference length. Reject implausible camera heights and failed or mirrored poses.

**Complete when**  The desk registers as one connected scene and the pan fails the translation test. The scale and up direction have independent checks.

### C · Fit and export a scene

Week 3 · 20 h

[3D Gaussian Splatting](https://repo-sam.inria.fr/fungraph/3d-gaussian-splatting/) · [gsplat example](https://docs.gsplat.studio/main/examples/colmap.html) · [Trainer defaults](https://github.com/nerfstudio-project/gsplat/blob/main/examples/simple_trainer.py) · [Dataset transform](https://github.com/nerfstudio-project/gsplat/blob/main/examples/datasets/colmap.py)

**In parallel**  While the fit runs, implement the camera import and a mock room with a floor and box. C3 also unlocks the uncertainty experiment.

- [ ] **C1** (5 h · needs A1 GPU, B2, B3) Fit a reference scene and the desk. Start with a short 3k-step diagnostic. Save the checkpoint, loss, image resolution, Gaussian count, wall time and peak VRAM.
  - **Verify**  Render from three fitting cameras and localized check views. Compare them in a contact sheet before changing the trainer.
- [ ] **C2** (5 h · needs C1, B4) Export PLY with positions, rotations, scales, opacity and color. Convert to SOG. Record the transform from the fit space to the app and output versions.
  - **Verify**  Reload the PLY in an independent viewer. Check orientation, bounding box and near/far feature alignment. Compare uncompressed and compressed outputs.
- [ ] **C3** (6 h · needs C1) Write render(camera, scene) returning RGB, alpha and expected camera-Z depth. Use one background color and one color convention. Mask invalid low-opacity depth.
  - **Verify**  Render a flat plane and two overlapping planes. Depth is correct where opaque. A hole is invalid, never a measured distance of zero.
- [ ] **C4** (4 h · needs C2, C3) Render a small horizontal sweep and compare 3k vs longer fitting on the same views. Record artifacts by cause. Pick one baseline configuration and freeze it.
  - **Verify**  Show the mug as you leave the recorded path. Track floaters, missing surfaces and memory use at several offsets.

**Complete when**  One fixed checkpoint can render RGB, expected Z and opacity from the recorder path and a lateral sweep.

### D · Player and camera handoff

Weeks 4–5 · 40 h

[PlayCanvas](https://developer.playcanvas.com/user-manual/gaussian-splatting/) · [SOG](https://developer.playcanvas.com/user-manual/gaussian-splatting/formats/sog/) · [Browser frame callback](https://developer.mozilla.org/en-US/docs/Web/API/HTMLVideoElement/requestVideoFrameCallback)

**In parallel**  D1 can start in week 1. Build the controls on the synthetic room while D2 waits for the track and D3 waits for the export.

- [ ] **D1** (7 h · needs A3, A4) Build a minimal player and PlayCanvas scene in React. Keep the render loop outside React state. Display the synthetic cube with the same K and pose as Python.
  - **Verify**  Check two aspect ratios and pixel densities. Require less than 1 px error on synthetic corners.
- [ ] **D2** (8 h · needs D1, B3) Read the last presented media timestamp, map it to the source frame and resolve its pose. Store a return bookmark. Disable entry across rejected gaps.
  - **Verify**  Seek through ten moments. Check time, frame ID and pose for each. Ignore stale callbacks.
- [ ] **D3** (10 h · needs D1, C2) Load room.sog, apply one world alignment and build the off-axis projection from K. Match the undistorted image, including principal point and the displayed crop.
  - **Verify**  Compare a 50/50 overlay and hard toggle at three poses. Asymmetric landmarks stay on the correct side. Check portrait and letterboxed inputs.
- [ ] **D4** (9 h · needs D2, D3, C4) Implement entry, free look and return. Freeze recorded audio and media time. Keep the first frame at the actual recorder pose before easing to eye height.
  - **Verify**  Re-enter and exit twenty times. The video returns within one presented frame with no double audio, duplicate listeners or accumulating pose offsets.
- [ ] **D5** (6 h · needs D4) Add a diff overlay, FOV adjustment for diagnosis, validity map and short optional transition. Report supported seconds as well as registration count.
  - **Verify**  At ten eligible times, aim for median landmark displacement below 5 px at 1280×720 before any fade. Log exclusions and the worst example.

**Complete when**  At ten supported moments compare entry landmarks, then leave and return. A fade must never conceal a registration failure.

### E · Walking and free camera

Weeks 6–7 · 40 h

[SplatTransform](https://github.com/playcanvas/splat-transform) · [Rapier](https://rapier.rs/docs/user_guides/javascript/character_controller/) · [Streaming](https://developer.playcanvas.com/user-manual/gaussian-splatting/building/lod-streaming/)

**In parallel**  E1 and E3 can run while D2–D5 are built. Start the upload API against a mocked manifest. Defer any optimization that a profiler cannot justify.

- [ ] **E1** (8 h · needs B4, C2) Voxelize the fitted scene with splat-transform. Export a simple collision mesh. Validate the seed in known empty space, inspect slices and add a manual floor or wall where necessary.
  - **Verify**  Overlay collision wireframes. Test a desk, thin wall and open doorway. Mark hand corrections in metadata. A gap in coverage cannot open a shortcut outside the scene.
- [ ] **E2** (9 h · needs D1, E1) Use a Rapier kinematic capsule with mouse yaw and pitch, keyboard movement, gravity and floor snap. Start near 1.6 m eye height, 0.22 m radius and 1.4 m/s. Tune at scene scale.
  - **Verify**  Use a fixed simulation step. Replay a straight path, wall slide and corner collision at different frame rates. Diagonal speed stays constant.
- [ ] **E3** (8 h · needs C3, B4) Build conservative supported cells around registered camera locations. Test a few yaw directions per cell against visible source evidence and depth agreement. Store a coarse warning score.
  - **Verify**  Turning toward an unseen wall triggers a warning even at a valid floor location. Bad geometry cannot become walkable because the model is confident.
- [ ] **E4** (8 h · needs D4, E2, E3) Start at the recorder pose. Cast to the floor and resolve the nearest safe capsule. Ease to it only if close. Switch to bounded free camera at the same eye pose. Return to the last valid stance.
  - **Verify**  Test a recorded camera held over a table. An invalid standing position offers free look. Switching modes never teleports through a wall or resets the bookmark.
- [ ] **E5** (7 h · needs E4, D5) Add pointer lock, Escape, speed limits, reset and a debug overlay for frame time, active bounds and tracking quality. Profile the original and compressed scene.
  - **Verify**  Walk away, turn, revisit the same landmark, switch modes and return to video. Replay the same camera log on two desktop configurations.

**Complete when**  Walk the desk route, turn, switch to free camera, return and exit. A disconnected repair service cannot interrupt movement.

### F · Private product release

Week 8 · 20 h

[COLMAP pipeline](https://colmap.github.io/cli.html)

**In parallel**  F1 can run from week 1. A second UI can poll fake jobs while the real worker runs. For one user, a database-backed worker is enough.

- [ ] **F1** (5 h · needs A4) Implement owner-scoped upload, validation, file size and duration limits, plus a SQLite job record. Decode untrusted media inside a resource-limited worker.
  - **Verify**  Reject unsupported codecs and excessive dimensions with actionable errors. A second test user cannot retrieve any scene or job from the first.
- [ ] **F2** (6 h · needs F1, C4, B3, E1, E3) Wrap the CLI stages in a single durable worker. Cache by input digest, configuration and stage version. Retry from the last verified output. Publish the manifest last.
  - **Verify**  Kill the worker during fitting and resume. Duplicate requests produce one revision. A partial scene never appears ready.
- [ ] **F3** (5 h · needs F2, E5) Connect React upload, progress and viewer states. Distinguish ready, limited, failed and retryable. Include explicit deletion and a fixed sample scene.
  - **Verify**  One new clip runs from upload to Walk without shell intervention. Test interrupted upload and the negative clip.
- [ ] **F4** (4 h · needs F3) Run on five clips from distinct places. Log valid timeline coverage, processing time, GPU cost, user interventions and failures. Document one short demo route.
  - **Verify**  Ship a private preview if at least four of five predeclared good clips work. Show the excluded clip and preserve the original video when reconstruction fails.

**Complete when**  Tag the first private release after four of five predeclared suitable clips complete. Include rejected and failed attempts in the report.

### G · Assisted frozen moment

Weeks 9–10 · 40 h

[Mono4D](https://arxiv.org/abs/2612.14568) · [TracksTo4DGS](https://arxiv.org/abs/2612.00210) · [SAM 2](https://github.com/facebookresearch/sam2) · [DA3](https://github.com/ByteDance-Seed/Depth-Anything-3)

**In parallel**  Start masking after B2. Research on static images does not depend on G5.

- [ ] **G1** (7 h · needs A4, B2) Track one selected object with SAM 2, starting with a click or box. Review a few masks, dilate the background exclusion at edges and remove moving tracks from camera estimation.
  - **Verify**  Keep separate object, shadow and unknown masks. Measure leakage in five reviewed frames. Log the number of prompts and manual fixes.
- [ ] **G2** (9 h · needs G1, C3) Fit the background using valid static pixels only. Exclude the moving subject from initialization points and reconstruction losses. Use genuine views to fill exposed areas.
  - **Verify**  Disable the foreground layer and inspect the sweep. No duplicate ghost of the object should remain. Mark unobserved regions.
- [ ] **G3** (11 h · needs G2, B3) At each of two approved times, estimate depth, align it to the room on static pixels and unproject the masked foreground. Build a textured depth mesh or local splats. Cut triangles across depth jumps.
  - **Verify**  At zero offset, check the silhouette and contacts. Test 5, 10 and 20 cm lateral steps. Stop at the last acceptable offset. Never stretch one view into an invented back surface.
- [ ] **G4** (8 h · needs G3, E4) Load the appropriate foreground at entry. Sort or depth-test jointly against the background. Freeze the subject. Narrow both movement modes and use a conservative keep-out volume.
  - **Verify**  The toy appears in two different states when entering from two times. The table hides it correctly. No pose swaps while walking.
- [ ] **G5** (5 h · needs G4) Compare a second synchronized view or a repeatable robot pose. Test a failure with occlusion. Mark supported frames and unsupported times in the timeline.
  - **Verify**  Report silhouette overlap, holes and correct occlusion at each displacement. Disable exploration for failed moments instead of silently erasing a subject.

**Complete when**  Timebox to 40 hours. Publish two verified moments or mark it an assisted experiment. Continue H–L either way.

### H · Uncertainty implementation

Week 11 · 20 h

[TrustGS](https://arxiv.org/abs/2612.03164) · [Rasterization API](https://docs.gsplat.studio/main/apis/rasterization.html)

**In parallel**  Start H1 once local A1 passes. Run H2 after H1 and C3. Use a development sweep for H3–H4. Repeat the comparison on validation scenes once I4 has produced audited pairs. Reserve final test locations for L2.

- [ ] **H1** (4 h · needs A1 local) Write a float64 CPU compositor. Test an empty ray, identical colors and a half-opaque white layer on black. Include nonblack backgrounds.
  - **Verify**  Weights sum to one. The white layer gives mean 0.5 and variance 0.25. Empty and uniform rays give zero.
- [ ] **H2** (7 h · needs H1, C3) Evaluate spherical harmonics for the requested view using the renderer’s bias and clamp. Pack RGB and squared RGB as six features per Gaussian. Supply the matching six background channels.
  - **Verify**  Use gsplat with sh_degree=None and float32. Match the first three channels to ordinary RGB. Check known layer moments before reducing to one channel.
- [ ] **H3** (5 h · needs H2, B3) For a held-out development sweep, save RGB error, U, alpha, gradient magnitude and source count. Use a fixed color space. Check low-texture regions and strong edges separately.
  - **Verify**  Display all maps on one scale per signal. An empty black region has zero variance and zero coverage. Flag the hole independently.
- [ ] **H4** (4 h · needs H3) Sort by each score and remove the highest-scored fraction. Plot remaining mean absolute RGB error vs fraction removed. Compare with removing actual worst errors first.
  - **Verify**  Integrate the gap to that oracle over the same range, 0–95%. Lower is better. Also log per-view rank correlation and failure examples.

**Complete when**  Raw uncertainty matches analytical examples. Compare against opacity and gradient magnitude before interpreting it.

### I · Training data

Week 12 · 20 h

[DL3DV](https://github.com/DL3DV-10K/Dataset) · [IBRNet](https://arxiv.org/abs/2102.13090) · [Pixel sampling](https://docs.pytorch.org/docs/2.16/generated/torch.nn.functional.grid_sample.html)

**In parallel**  Request access in week 1. Launch fits after C4 and I1. Budget extra elapsed time for capture and GPU queues.

- [ ] **I1** (4 h · needs A2) Build a registry of locations, capture sessions, licenses and content hashes. Pilot 12 static locations split 8 train, 2 validation and 2 test. Keep the demo desk in development.
  - **Verify**  Split by physical place before sampling frames. Block duplicate places and near-duplicate frames across splits. Lock a separate final test list.
- [ ] **I2** (6 h · needs C4, B3, I1) For each location, hide a contiguous part of a lateral path or a second walk. Leave a buffer around it. Fit poses, depth, appearance and splats on sources only.
  - **Verify**  Localize targets against a fixed source map for camera labels only. Audit fit inputs, points, exposure and reference caches. Record failed localizations.
- [ ] **I3** (6 h · needs I2, H2) Render at the target camera. Rank sources by view overlap, baseline and angle. Warp the three best using predicted depth. Reject out-of-frame, hidden, behind-camera and low-alpha samples.
  - **Verify**  Identity and known plane warps agree to subpixel precision. A pole blocks the background. Invalid samples produce a mask, never an accidental black observation.
- [ ] **I4** (4 h · needs I3) Cache shards with scene ID, input frame IDs, camera, tensors, support, target RGB, masks and versions. Stratify near-path, lateral and weakly covered views.
  - **Verify**  Disable access to target RGB during feature generation. Recompute one shard twice and compare. Save rejected counts and representative contact sheets.

**Complete when**  No target image, target feature or target-derived depth may serve as a reconstruction input. Target camera labels are allowed.

### J · Residual repair training

Weeks 13–15 · 60 h

[GaussFusion](https://arxiv.org/html/2603.25053v1) · [LPIPS](https://github.com/richzhang/PerceptualSimilarity)

**In parallel**  Mock the comparison panel. Run GPU experiments serially and summarize on CPU.

- [ ] **J1** (10 h · needs I4) For valid colors, compute mean, absolute deviation and count/3. Normalize inverse Z. Set S to one where depth and a reference agree, zero elsewhere.
  - **Verify**  Fill missing channels with zero. A pixel with no usable reference stays identical to raw RGB. Compare raw splats and a simple masked reference blend.
- [ ] **J2** (10 h · needs J1) Write a three-level U-Net with widths 32/64/128, two convolutions per block, skip connections and bilinear upsampling. Zero-initialize the last layer.
  - **Verify**  Start at identity. Overfit 8–16 crops with L1 on valid static pixels. Check gradients, RGB order, range, masks and output alignment.
- [ ] **J3** (15 h · needs J2) Train on 256 px crops using AdamW at 0.0002 and batch 4 as a starting point. Mix hard and ordinary regions. Try 10k steps with validation every 500 and an early stop.
  - **Verify**  Log seed, throughput, VRAM, curves, per-scene metrics, best checkpoint and fixed crops. Verify resume and full-frame inference.
- [ ] **J4** (15 h · needs J3, H4) Start with RGB. Add depth and alpha, then references, then U. Swap U for gradient magnitude. Zero unused channels and freeze the protocol.
  - **Verify**  Keep S fixed. Tune on validation only. Repeat finalists with three seeds if feasible. Compare to an ungated control.
- [ ] **J5** (10 h · needs J4) If outputs blur, test L1 plus 0.1 times one minus SSIM. If views shimmer, test a masked adjacent-view loss on aligned residual errors. Change one variable per run.
  - **Verify**  Freeze the best checkpoint and simple baseline before opening final test scores. Retain a smaller variant when extra inputs are unhelpful.

**Complete when**  Freeze a model and a simple baseline on validation only. A failed U ablation is a valid experiment.

### K · Serving and comparison

Week 16 · 20 h

[Rasterizer](https://docs.gsplat.studio/main/apis/rasterization.html) · [SOG](https://developer.playcanvas.com/user-manual/gaussian-splatting/formats/sog/)

**In parallel**  Mock K1 and K3 before training. Profile CPU encoding, transfer and CUDA separately.

- [ ] **K1** (4 h · needs D4, F1) Define the view request in the shared schema. Convert app pose back to the worker frame. Validate owner, revision, bounds, image size and intrinsics.
  - **Verify**  Round-trip the synthetic cube. Reject invalid transforms and expired revisions. Use a mock identity response for UI development.
- [ ] **K2** (7 h · needs K1, J3) Load one scene and checkpoint. Reuse the offline renderer, feature builder and source bank. Return raw and corrected images, a mask and per-stage times.
  - **Verify**  Offline and online tensors agree at identical poses. Return raw if coverage fails. Restrict the first model to static scenes and reject subject layers explicitly.
- [ ] **K3** (5 h · needs K1, E5) Show Compare when still. Display a registered wipe between raw and corrected server renders. Include a support toggle. Invalidate the request on movement, seek, mode change or exit.
  - **Verify**  Force responses to arrive out of order. A previous response never covers a new pose. Walking still works when inference is down.
- [ ] **K4** (4 h · needs K2, K3, J5, F3) Connect the chosen checkpoint. Cache by exact pose, lens, dimensions, time, model, scene and revision. Limit concurrency, implement a timeout and remove cached views on deletion.
  - **Verify**  Log cold and warm latency, queue delay, peak memory and cache hit rate. Show one response with a supported change and one where correction is refused.

**Complete when**  Show server raw and corrected images at the same pose. Keep motion responsive and reject every obsolete result.

### L · Evaluation and release

Weeks 17–18 · 40 h

[WorldAtlas](https://arxiv.org/abs/2612.29238) · [DyCheck](https://github.com/KAIR-BAIR/dycheck) · [BulletTime](https://github.com/19reborn/BulletTime)

**In parallel**  Prepare video scripts, consent checks and latency instrumentation during earlier stages. Freeze the evaluation protocol before inspecting held-out model comparisons.

- [ ] **L1** (9 h · needs I4, H4) Finalize the score script on validation. Freeze all settings, target IDs, visibility strata, failure rules, color conversion and baseline selection.
  - **Verify**  Save a signed-off manifest, code version and example report. Include failed scenes in coverage counts even when their pixel scores are undefined.
- [ ] **L2** (12 h · needs L1, J5) Run the locked test once across all preselected systems. Compute per-scene paired gains. Bootstrap locations for intervals if sample size permits.
  - **Verify**  Show absolute scores, relative changes and each location. Include raw, reference blend, best network without U, gradient substitute and full model.
- [ ] **L3** (9 h · needs K4, F4) Repeat recorded input sequences including a loop, fast turns, invalid entry, lost service and deletion. Profile frame times and latency on named hardware.
  - **Verify**  Save p50/p95, resolution, browser, scene size and warm/cold status. Keep a failure montage. Test the optional subject separately if available.
- [ ] **L4** (10 h · needs L2, L3) Package a reproducible demo and a short technical report. Film source, pause, sidestep, comparison with a held-out recording, return, then one failed case.
  - **Verify**  Include setup, a redistributable scene, one training command, checkpoints where permitted, ablation table, hardware and a disclosure of manual fixes.

**Complete when**  Publish results by location, the demo, failure cases, checkpoint conditions, measurements and the exact scope of the paper implementation.

## Research run card

Choose the protocol on validation scenes. Store the following fields next to each run.

| Field | What to record |
|---|---|
| Identity | Run ID, date, Git commit, config digest, seed, hardware |
| Data | Place IDs, split digest, source and target frame IDs, localization rejects, image dimensions |
| Scene | Pose solver, alignment transform, fit steps, splat count, color space, background |
| Model | Active channels, support rule, loss weights, checkpoint, step, crop sampler |
| Cost | Peak VRAM, fit time per scene, training GPU-hours, cold and warm inference time |
| Scores | Per-place LPIPS, PSNR, visibility fraction, masked warp error and failures |
| Inspection | Best, median and worst examples, changed labels or text, high-confidence errors |
| Decision | Keep, remove or test again and why |

### Ablation matrix

Compare identical evaluation views, renderer version, reference budget and resolution. In learned runs keep the same support mask and zero absent feature channels. The RGB feature baseline still has access to the fixed external gate.

| Run | Variant | Question |
|---|---|---|
| R0 | Frozen RGB render | What can the scene already do? |
| R1 | Fixed masked reference blend | How much can simple reprojection recover? |
| R2 | RGB residual network | Does generic correction help? |
| R3 | R2 plus inverse Z and opacity | Does geometry help? |
| R4 | R3 plus warped mean, deviation and count | Do retrieved observations help? |
| R5 | R4 plus edge magnitude | Does a cheap error proxy help? |
| R6 | R4 plus raw TrustGS variance | Does mixture disagreement add information beyond edges? |

R1 can start as 50% raw and 50% mean warped reference on supported pixels and identity elsewhere. Tune blending on validation only. Compare R6 with R4 and R5, then compare the validation-selected repair with the better of R0 and R1. Compare the full system against the same model without gating in a separate diagnostic.

### Paper boundary

Reproduce the mixture moments from TrustGS section 4.2. Keep the paper’s custom differentiable calibration as a separate extension. The small U-Net, fixed evidence gate and cross-scene experiment are project choices.

### Final demo order

1. Start from the original phone clip. Show the seek bar and the selected time.
2. Pause on the book and mug. Switch in place, then move sideways with visible key input.
3. Show the withheld recording from the matching camera. Distinguish a recovered surface from a generated guess.
4. Return to the exact pause time. Resume video and audio.
5. Show the optional frozen subject if it passed G5. Show a learned correction only where it helped and one failure where it did not.
6. End on the held-out scores, tested hardware, processing time and a link to the reproducible example.

## Implementation notes for the highest-risk tasks

These are proposed starting values for the desk test. Adjust them on development clips and record the changes. Leave the evaluation protocol fixed once chosen.

### A4, B3 and D2 · Make one frame authoritative

1. Keep a unique frame ID with the source PTS and rational time base, even when timestamps repeat. Map each playback frame to a source frame after any proxy conversion. Store times as integers in microseconds for lookup.
2. Prefer one undistorted playback proxy and render using its intrinsics. If showing the original lens instead, warp the rendered frame back to that lens. Recalculate the principal point when you crop or letterbox.
3. Record the last presented media time. On a seek, invalidate old callbacks and wait for a fresh frame. Resolve its presentation interval using a binary search. Store time, frame ID, playback speed and volume on entry.
4. For a localized frame, check the number and spatial spread of inliers and the reprojection residual. For missing poses, start with an interpolation limit of 100 ms bracketed by good poses from the same shot. Test that limit by hiding known poses. Do not interpolate across a cut or rapid unverified turn.
5. Keep the user at the exact camera for the first 3D frame. If the camera is too far from a plausible stance, offer stationary free look. On exit discard pending renders, restore the bookmark, wait for the presented frame and let the user press Play.

### B1, C4 and E3 · Define the part that can be explored

- Use one uninterrupted shot. Measure tracks across nonadjacent frames, recovered translation relative to scene depth and triangulation angles. A long stationary pan can have many feature matches with almost no usable depth. Choose cutoffs by comparing the known arc and negative pan first.
- Start from safe floor samples near the recorded path. For the desk, try 25 cm floor cells and eight yaw bins at eye height. Keep only cells reachable from a known start by a collision-free capsule path. Reject edges crossing walls even if both endpoints are clear.
- At each candidate pose, sample a low-resolution depth grid and project visible points into source frames. Count consistent observations. Measure the fraction supported by one or two cameras. Record where a change in look direction exposes missing evidence.
- On development footage, plot held-out image error versus coverage. Choose a warning threshold and an outer boundary. Interpolate conservatively between bins and check pitched views at runtime. Show the last supported pose if the next pose is outside the allowed region. Never expand collision limits using a repaired picture.
- For the static demo, test sidesteps of 5, 10, 20 and 40 cm. Report the largest usable offset for each scene and the fraction of the timeline supporting at least one deliberate step. Mark partial successes separately from full Walk.

### G2–G4 · Make an occlusion prototype before adding subjects to the viewer

For each chosen frame, align the foreground depth estimate to the room using reliable static correspondences away from silhouettes. Fit a robust scale, or scale and shift in inverse depth if the depth model needs it. Verify on unused static points. Unproject valid foreground pixels into world space using that frame’s camera. Build adjacent triangles only where the mask and depth agree. Begin with a CPU or offline composite so that errors are visible.

A splat renderer may blend transparent samples without writing a useful solid depth buffer. Test an object behind a thin table edge. Try jointly sorted foreground splats or a proxy occluder if a mesh draws over everything. Add an unknown mask at exposed boundaries and limit movement. If neither solution passes, restrict this release to verified comparison poses.

### H2, I3 and J1 · Keep the reference branch honest

1. Rank source cameras by projected overlap with valid target points. Use view-angle similarity and baseline to break ties. Reject invalid views and use up to three sources. Measure performance with one source before adding more.
2. Work in a single documented color space. Render source Z maps and masks from the fixed scene. A visibility check on estimated depth can be confidently wrong, so keep source disagreement and support count available for analysis.
3. For an image with pixel centers indexed from zero, the horizontal sampling coordinate for align_corners=False is 2 × (u + 0.5) / width − 1. Use the same rule vertically. For align_corners=True use 2 × u / (width − 1) − 1. Choose one, test it and keep it fixed.
4. Invalidate samples outside the view, with nonpositive depth, low accumulated opacity, a depth mismatch or a dynamic source mask. Use validity-weighted interpolation at boundaries. Never count padding as source evidence.
5. Compute source statistics only over valid observations. If none survive, fill reference features with zero and force identity. Normalize inverse depth using source statistics. Save the support fraction so a model cannot improve its numbers by declining more pixels.
6. Keep reference selection and all thresholds identical across baselines. In the matched comparison, replace the U channel with a normalized edge map computed from raw RGB. A zero-variance transparent hole should still be flagged as unsupported.

### L1–L4 · Define a reproducible score sheet

- For the private demo, declare five short static clips before testing. A pass requires automatic processing after any declared scale input, successful entry at 9 of 10 sampled eligible times, an off-path step, a turn, a return within one presented frame and no wall crossing. Record rejected seconds, manual fixes, browser and hardware. Use a starting target of at least 80% timeline support on these curated clips.
- For image tests, select target IDs before training. Compute PSNR on RGB in [0,1] and use the input range expected by your LPIPS implementation. Report full static frames for both. Use per-pixel L1 for evidence bins. Do not crop away failures or change masks between models.
- For each pair of adjacent target views, use the same fixed warp and mutual-visibility mask for all methods. Compare the change in prediction across that warp with the corresponding change in ground truth. Also compare independent revisits to a saved pose. A static blur can look temporally consistent, so always display sharpness and fidelity alongside this score.
- Compute a mean for each place first. Let B be the mean LPIPS of the validation-selected simple baseline on the test places and M the corresponding model mean. Relative improvement is 100 × (B − M) / B when B is positive. Report both absolute numbers and the paired per-place differences. Use a fixed, nonzero denominator check for relative stability metrics too.
- If no learned method wins, preserve the supported walk and publish the analysis. Investigate the high-error examples by pose quality, disocclusion, specularity and motion. Any new tuning requires a fresh test set to make a new generalization claim.
