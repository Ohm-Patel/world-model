"""Print installed tool versions and compute devices as JSON. Missing tools are null."""
import json
import platform
import shutil
import subprocess
from importlib.metadata import version

TOOLS = {
    "uv": ["uv", "--version"],
    "git": ["git", "--version"],
    "ffmpeg": ["ffmpeg", "-version"],
    "ffprobe": ["ffprobe", "-version"],
    "node": ["node", "--version"],
    "npm": ["npm", "--version"],
    "colmap": ["colmap", "help"],
    "nvcc": ["nvcc", "--version"],
    "nvidia_gpu": ["nvidia-smi", "--query-gpu=name,driver_version,memory.total", "--format=csv,noheader"],
}


def probe(command):
    if shutil.which(command[0]) is None:
        return None
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return f"error: {type(exc).__name__}"
    if result.returncode != 0:
        return f"error: exit {result.returncode}"
    lines = result.stdout.strip().splitlines()
    if command[0] == "nvidia-smi":
        return lines
    # nvcc prints its release on a later line than its banner.
    return next((line for line in lines if "release" in line), lines[0] if lines else "")


def main():
    print(json.dumps({
        "os": platform.platform(),
        "machine": platform.machine(),
        "python": platform.python_version(),
        "packages": {name: version(name) for name in ("numpy", "pytest")},
        "tools": {name: probe(command) for name, command in TOOLS.items()},
    }, indent=2))


if __name__ == "__main__":
    main()
