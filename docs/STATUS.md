# Progress

**Last verified state** — A3 passes: CPU camera geometry and the synthetic cube fixture. A1 local passes, and A1 stays partial until the CUDA test passes. No video, reconstruction or viewer functionality exists yet.

**Next assignment** — A2, film the desk clips. A4 needs them. H1, the CPU compositor, can proceed in parallel. The separate CUDA gradient smoke test must pass before C1.

**First milestone** — C4, a convincing offline lateral sweep compared with a separately recorded path. The initial target is a 20 cm step.

**Constraints** — No remote run or personal footage upload is authorized by this template. Record actual approvals, limits and any changes below. Never store credentials or raw imagery here.

## Current session

Replace this block after each session. Use the worktree or the tested code revision if the final commit has not been made.

**A3, verified (2026-12-26).** Python projection, inversion, pose serialization and scene similarity work on CPU in float64.

- **Tested revision:** uncommitted changes on `main` at `41efc80`
- **Files added:** `worker/geometry/` (`__init__.py`, `camera.py`, `predict_projection.py`, `export_cube.py`, `README.md`), `worker/tests/test_geometry.py`, `contracts/cube.json`
- **Files changed:** `pyproject.toml` (pytest now finds the `worker` package), `docs/STATUS.md`
- **Conventions:** column vectors, camera right/down/forward, camera-to-world `R_wc` and camera center `C_world`. Matrices are stored as lists of rows. Pixel (0, 0) is the center of the top-left pixel. Equations and rotation directions are in `worker/geometry/README.md`.

Commands:

```sh
uv run --locked python -m worker.geometry.predict_projection kit/checks/projection.json runs/a3.json
uv run --locked python kit/checks/check.py projection runs/a3.json
uv run --locked python -m worker.geometry.export_cube contracts/cube.json
uv run --locked pytest -v
```

| Check | Measured |
|---|---|
| Reference checker, unmodified | `PASS projection (7 cases)`, exit 0 |
| +0.10 m step at fx=800 px | -40 px at 2 m, -20 px at 4 m |
| Rotated, translated camera against a hand calculation | (430.5, 459.25) px at depth 6.5, error below 1e-9 |
| World to camera and back, 50 points | Largest error 1.8e-15 |
| Pose JSON round trip | Bitwise identical |
| Pixels under similarity, scales 0.01, 1, 2.5 and 100 | Largest change 1.6e-9 px |
| Full test suite, rerun 2026-12-27 after review fixes | 83 passed, exit 0 (45 geometry, 38 from A1) |

Six deliberate errors were each caught by the tests: transposed rotation, center sign, swapped focal length, accepting zero depth, unscaled similarity center and similarity rotation order.

Artifacts: `contracts/cube.json` (SHA-256 starts `9147987d84af`) and `runs/a3.json` (local, ignored by Git). Compute spend: none.

Close-out on 2026-12-27: the pixel origin and depth rule are now documented in the geometry README and the cube fixture metadata. The fixture was regenerated with two added metadata fields. All its other fields, and the checker predictions, are identical to before.

Independent Codex review, 2026-12-27. Both findings were reproduced, then fixed:

- **Rotation validation depended on transposition.** Only `R.T @ R` was checked, so the reported matrix was accepted (error 7.4e-7) while its transpose was rejected (1.10e-6, tolerance 1e-6), and inverting an accepted pose could fail. Both products are now checked against the same tolerance. The matrix and its transpose are both rejected. A rotation rounded to six decimals is accepted unmodified and inverts. Restoring the old check makes the new test fail.
- **Cube tests missed fixture content.** All 40 geometry tests passed with `step_right_10cm` removed. New tests state the six camera IDs, eight vertices, twelve unit edges and the front-to-step shift (-32 px at 2.5 m, -160/7 px at 3.5 m) without using the exporter. Removing that camera now fails two tests. Halving the step, dropping edges and moving the back face also fail.
- **Outputs unchanged:** `contracts/cube.json` and `runs/a3.json` are byte-identical to before the fixes. The reference checker still passes 7 of 7.

Left for later tasks:

- `Similarity.apply_pose` can reject the product of two accepted rotations, because their errors add up. With random rotations rounded to six decimals, 5603 of 8493 accepted pairs failed. It raises an error and never returns a wrong pose. Keep full float64 rotations, and settle how to handle low-precision imports before B2 and B4.

- COLMAP and browser pixel conversions belong to their integration tasks. COLMAP puts the center of the top-left pixel at (0.5, 0.5), so its principal point needs converting once on import.
- The renderer must handle near-plane clipping. Points just in front of the camera plane are valid here and can give very large pixel values.
- The cube fixture has been read only from Python. The TypeScript comparison belongs to D1.

### Carried over from A1

A1 local passed on 2026-12-26 and is committed in `41efc80`. `README.md` has the setup commands. Installs were tested only on this Apple silicon Mac. The A1 GPU check, one Gaussian rendered on CUDA with a finite gradient, has not been run.

Outstanding GPU requirements:

- A CUDA host. This Mac has no NVIDIA GPU, `nvidia-smi` or `nvcc`.
- A separate pinned Torch, CUDA and gsplat environment, and an approved run count, timeout and spend.
- If Modal is the host, a current client. The installed one is 0.65.66 on Python 3.8 and prints a deprecation warning. Credentials were not checked.
- COLMAP, needed by B1. It is not installed.

Outstanding browser requirements, needed by D1:

- A `web/` package with pinned TypeScript, React and PlayCanvas. None exists and there is no global `tsc`.
- WebGL2, WebGPU and `requestVideoFrameCallback` checks in Chrome and Safari. Only browser versions were recorded.

## Verified tasks

Record an ID, the evidence and the date only after its acceptance check passes. Keep partial work in the current session until verified.

- **A3** (2026-12-26): the reference checker passed 7 of 7 cases, and the 0.10 m step moved points 40 px and 20 px left. Tests are in `worker/tests/test_geometry.py`. Tested on uncommitted changes at `41efc80`.

## Decisions

Record any approved change to data splits, camera conventions, scope or evaluation, with its reason and date.

- **2026-12-27, pixel origin:** internally, (0, 0) is the center of the top-left pixel, with u rightward and v downward. K uses the same origin. Reason: the kit did not specify one, and mixing origins shifts results by half a pixel. No numerical output changed.
- **2026-12-27, depth:** camera z > 0 is a mathematical requirement of projection. Near-plane clipping is separate and belongs to the renderer.
