# Progress

**Last verified state** — A1 local passes: a locked CPU environment, a numerical smoke test and Git ignore checks. A1 stays partial until the CUDA test passes. No application functionality exists yet.

**Next assignment** — A3, CPU geometry. A2, filming the desk, can proceed in parallel. Keep A1 partial until the separate CUDA gradient smoke test passes before C1.

**First milestone** — C4, a convincing offline lateral sweep compared with a separately recorded path. The initial target is a 20 cm step.

**Constraints** — No remote run or personal footage upload is authorized by this template. Record actual approvals, limits and any changes below. Never store credentials or raw imagery here.

## Current session

Replace this block after each session. Use the worktree or the tested code revision if the final commit has not been made.

**A1, partial (2026-12-26).** The local CPU part passes. The A1 GPU check, one Gaussian rendered on CUDA with a finite gradient, has not been run and is required before C1.

- **Tested revision:** uncommitted worktree on `main`, which has no commits yet. `uv.lock` SHA-256 starts `732d6ad9cefd`.
- **Files added:** `pyproject.toml`, `uv.lock`, `.python-version`, `README.md`, `worker/env_report.py`, `worker/tests/test_cpu_smoke.py`, `worker/tests/test_gitignore.py`
- **Files changed:** `.gitignore`, `docs/STATUS.md`
- **Environment:** uv with Python 3.12.11, numpy 2.5.5 and pytest 9.2.0. Transitive packages are hashed in `uv.lock`.
- **Commands:** `uv sync --locked`, then `uv run --locked pytest -v`
- **Result:** 38 passed, exit 0, in the worktree and in a fresh copy with an empty uv cache and a newly downloaded Python. Two tests are the CPU smoke test and 36 check the ignore rules. Changing the expected smoke value made that test fail, as it should.
- **Failure found and fixed:** 8 ignore checks failed at first. Phone video and HEIC files outside `data/`, `.pt` checkpoints, `venv/`, `credentials.json`, `.pem` and `.key` files could have been committed.
- **Artifact:** `runs/a1-local-env.json`, the version and device report (local, ignored by Git)
- **Compute spend:** none. No remote jobs or uploads.

Installed on the Mac (Apple M2, 16 GB, macOS 26.6.2): uv 0.8.14, Git 2.39.5, ffmpeg and ffprobe 8.0, Node 24.13.0, npm 11.8.0, Docker client 29.9.3, Chrome 159.0.8154.113, Safari 26.6.2.

Outstanding GPU requirements:

- A CUDA host. This Mac has no NVIDIA GPU, `nvidia-smi` or `nvcc`.
- A separate pinned Torch, CUDA and gsplat environment, and an approved run count, timeout and spend.
- If Modal is the host, a current client. The installed one is 0.65.66 on Python 3.8 and prints a deprecation warning. Credentials were not checked.
- COLMAP, needed by B1. It is not installed.

Outstanding browser requirements, needed by D1:

- A `web/` package with pinned TypeScript, React and PlayCanvas. None exists and there is no global `tsc`.
- WebGL2, WebGPU and `requestVideoFrameCallback` checks in Chrome and Safari. Only browser versions were recorded.

Skipped: Linux and Intel installs, and the `kit/` checks, which need A3 and H1 implementations. A pass there would not show that application code exists before then.

Next: A3 on CPU, with A2 filming in parallel.

## Verified tasks

Record an ID, the evidence and the date only after its acceptance check passes. Keep partial work in the current session until verified.

## Decisions

Record any approved change to data splits, camera conventions, scope or evaluation, with its reason and date.
