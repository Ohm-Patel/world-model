# World model

Pause a phone video, take a first-person step off the filmed path and return to the same frame.
See [docs/STATUS.md](docs/STATUS.md) for progress.

## Local CPU setup

Requires Git and [uv](https://docs.astral.sh/uv/). uv downloads the Python version in `.python-version`
and installs the exact, hashed dependencies in `uv.lock`. Run from the repository root:

```sh
uv sync --locked
uv run --locked pytest -v
```

To save a version and device report with a run (`runs/` is ignored by Git):

```sh
mkdir -p runs
uv run --locked python worker/env_report.py > runs/env.json
```

To change a dependency, edit its pin in `pyproject.toml`, run `uv lock` and keep both files together.

This environment has no Torch, CUDA or gsplat. The A1 GPU smoke test needs a separate environment.
