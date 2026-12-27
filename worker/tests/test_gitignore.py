"""Private media, run outputs, environments and secrets must stay out of Git."""
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]

IGNORED = [
    # Private footage, inside and outside data/, including upper-case phone names
    "data/desk/source.mov", "IMG_1234.MOV", "worker/clip.mp4", "docs/IMG_0001.HEIC",
    # Generated outputs and checkpoints
    "runs/a3.json", "artifacts/sheet.png", "checkpoints/step_3000.ckpt",
    "worker/model.pt", "worker/model.safetensors", "mlruns/0/meta.yaml",
    # Environments and caches
    ".venv/bin/python", "venv/bin/python", "web/node_modules/x/index.js",
    "worker/__pycache__/a.cpython-312.pyc", ".pytest_cache/README.md",
    # Secrets
    ".env", ".env.local", "api/.env", ".modal.toml", "credentials.json", "deploy.pem",
    "deploy.key", ".claude/settings.local.json",
]
TRACKABLE = [
    "AGENTS.md", "CLAUDE.md", "README.md", "docs/STATUS.md", "pyproject.toml", "uv.lock",
    ".python-version", ".env.example", "kit/checks/check.py", "kit/checks/projection.json",
    "worker/env_report.py", "worker/tests/test_cpu_smoke.py", "contracts/cube.json",
]


def is_ignored(path):
    # Case-sensitive and without the user's global excludes, so results match any machine.
    result = subprocess.run(
        ["git", "-c", "core.ignorecase=false", "-c", "core.excludesFile=/dev/null",
         "check-ignore", "--quiet", "--no-index", path],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert result.returncode in (0, 1), result.stderr
    return result.returncode == 0


@pytest.mark.parametrize("path", IGNORED)
def test_private_or_generated_path_is_ignored(path):
    assert is_ignored(path)


@pytest.mark.parametrize("path", TRACKABLE)
def test_source_path_is_trackable(path):
    assert not is_ignored(path)
