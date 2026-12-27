Pause a phone video, take a first-person step off the filmed path and return to the same frame. Prove the lateral view offline first.

## Task scope

- Work on the assigned task ID. If present, check `docs/STATUS.md` and read the relevant entry in `docs/Implementation_Checklist.md`. Verify proposed commands against the actual repo.
- Preserve unrelated edits. Reproduce failures before changing code. Locate the first stage that disagrees with the reference and rerun the same check after the fix.
- Start on CPU. Stay within the agreed input, run count, timeout and spend for remote jobs. If unspecified, return a proposed command and cost estimate before launching.
- Keep private footage, credentials, location metadata, checkpoints and run outputs out of Git. Use synthetic or approved media for remote runs and reports.

## Conventions

- Use column vectors, camera-to-world rotation R_wc and camera center C_world. Camera axes point right, down and forward. Compute `X_cam = R_wc.T @ (X_world - C_world)`. Reject nonpositive camera Z.
- Match pixel intrinsics to the final undistorted crop and resolution. Apply scale and alignment once. Convert viewer axes at the boundary. Never scale a rotation matrix.
- Join frames, poses and masks by stable frame ID. Resolve the presented frame by timestamp, including variable-rate video.
- Separate visual coverage from collision. Repair may change supported colors only. Preserve the original recording.
- Fit source frames only. Localize evaluation cameras against a frozen map. Keep held-out pixels and derived features out of fitting. Split by physical place. Keep evaluator, reference values and splits fixed during candidate changes.

## Evidence

Add a regression test for changed behavior. For visual changes, compare matched poses. For speed claims, match device, inputs, resolution and warmup.

When the starter fixtures are installed, generate predictions through the real implementation before running the relevant check.

```sh
python3 kit/checks/check.py projection runs/a3.json
python3 kit/checks/check.py moments runs/h1.json
```

Report the ID, changed paths, exact commands, measured results, artifacts, skipped checks and remaining risk. Update `docs/STATUS.md` when present. Distinguish implementation from verification.
