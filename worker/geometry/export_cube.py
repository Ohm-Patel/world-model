"""Write the synthetic cube fixture shared with the TypeScript viewer."""
import argparse
import json
from pathlib import Path

from worker.geometry import Pose, pose_to_dict, project

WIDTH, HEIGHT = 640, 480
K = [[800, 0, 330], [0, 760, 236], [0, 0, 1]]
# A 1 m cube centered at (0, 0, 3). Vertex i takes its x, y and z signs from bits 0, 1 and 2.
VERTICES = [[x, y, z] for z in (2.5, 3.5) for y in (-0.5, 0.5) for x in (-0.5, 0.5)]
EDGES = [[i, i | bit] for bit in (1, 2, 4) for i in range(8) if not i & bit]

IDENTITY = [[1, 0, 0], [0, 1, 0], [0, 0, 1]]
YAW_RIGHT_90 = [[0, 0, 1], [0, 1, 0], [-1, 0, 0]]
# Yaw right by atan(3/4), then pitch up by atan(5/12) about the camera's own x axis.
YAW_RIGHT_PITCH_UP = [[4 / 5, 3 / 13, 36 / 65], [0, 12 / 13, -5 / 13], [-3 / 5, 4 / 13, 48 / 65]]

CAMERAS = {
    "front": (IDENTITY, [0, 0, 0]),
    "step_right_10cm": (IDENTITY, [0.1, 0, 0]),
    "left_side_facing_right": (YAW_RIGHT_90, [-3, 0, 3]),
    "yaw_right_pitch_up": (YAW_RIGHT_PITCH_UP, [-1.6, 1.2, 0.8]),
    "near_face_on_camera_plane": (IDENTITY, [0, 0, 2.5]),
    "near_face_behind": (IDENTITY, [0, 0, 3]),
}


def _rounded(values):
    # Nine decimals hides last-bit differences between platforms. Adding 0.0 removes -0.0.
    return [round(value, 9) + 0.0 for value in values]


def build():
    cameras = []
    for frame_id, (R_wc, C_world) in CAMERAS.items():
        pose = Pose(R_wc, C_world)
        uv, z, valid = project(K, pose, VERTICES)
        cameras.append({
            "frame_id": frame_id,
            "pose": pose_to_dict(pose),
            "camera_z": _rounded(z.tolist()),
            "pixels": [_rounded(p) if ok else None for p, ok in zip(uv.tolist(), valid)],
        })
    return {
        "schema": "synthetic-cube/1",
        "notes": "Lengths in meters, pixels as [u, v] with u right and v down. Matrices are lists of "
                 "rows. X_cam = R_wc^T (X_world - C_world). A pixel is null when camera_z <= 0. "
                 "Pixels are not clipped to the image. Compare within pixel_tolerance.",
        "pixel_convention": "(0, 0) is the center of the top-left pixel. u increases rightward and v "
                            "downward. K uses the same origin.",
        "depth_convention": "camera_z > 0 is required by the projection. It is not a near plane. "
                            "Renderers clip separately.",
        "pixel_tolerance": 1e-6,
        "image": {"width": WIDTH, "height": HEIGHT},
        "K": K,
        "vertices": VERTICES,
        "edges": EDGES,
        "cameras": cameras,
    }


def render():
    return json.dumps(build(), indent=2) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(render(), encoding="utf-8")


if __name__ == "__main__":
    main()
