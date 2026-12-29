import json
import subprocess
import sys
from pathlib import Path

import numpy as np
import pytest

from worker.geometry import (
    Pose, Similarity, camera_to_world, check_intrinsics, invert_rigid, pose_from_dict,
    pose_to_dict, project, unproject, world_to_camera,
)
from worker.geometry.export_cube import render

ROOT = Path(__file__).resolve().parents[2]
CUBE = ROOT / "contracts" / "cube.json"
K_REF = [[800, 0, 320], [0, 800, 240], [0, 0, 1]]
K_UNEQUAL = [[650, 0, 330.5], [0, 1300, 199.25], [0, 0, 1]]
# Yaw right by atan(3/4), then pitch up by atan(5/12), multiplied out by hand.
R_TILTED = [[4 / 5, 3 / 13, 36 / 65], [0, 12 / 13, -5 / 13], [-3 / 5, 4 / 13, 48 / 65]]
TILTED = Pose(R_TILTED, [1, -2, 0.5])
R_OTHER = [[0, -1, 0], [12 / 13, 0, -5 / 13], [5 / 13, 0, 12 / 13]]


def close(actual, expected, atol=1e-9):
    np.testing.assert_allclose(actual, expected, rtol=0, atol=atol)


def points(count=50):
    """World points spread on both sides of the tilted camera."""
    return np.random.default_rng(3).uniform(-10, 10, (count, 3))


def test_reference_checker_accepts_generated_predictions(tmp_path):
    output = tmp_path / "a3.json"
    subprocess.run([sys.executable, "-m", "worker.geometry.predict_projection",
                    "kit/checks/projection.json", output], cwd=ROOT, check=True)
    result = subprocess.run([sys.executable, "kit/checks/check.py", "projection", output],
                            cwd=ROOT, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def test_ten_centimeter_right_step_moves_points_left():
    X = [[0, 0, 2], [0, 0, 4]]
    before = project(K_REF, Pose(np.eye(3), [0, 0, 0]), X).uv
    after = project(K_REF, Pose(np.eye(3), [0.1, 0, 0]), X).uv
    close(after - before, [[-40, 0], [-20, 0]])


def test_rotated_translated_camera_matches_hand_calculation():
    # R_wc @ [1, 1.3, 6.5] = [4.7, -1.3, 4.6]. Adding C = [1, -2, 0.5] gives the world point.
    # u = 330.5 + 650 * 1 / 6.5 = 430.5 and v = 199.25 + 1300 * 1.3 / 6.5 = 459.25.
    X_world = [5.7, -3.3, 5.1]
    close(world_to_camera(TILTED, X_world), [1, 1.3, 6.5])
    uv, z, valid = project(K_UNEQUAL, TILTED, X_world)
    assert valid
    close(z, 6.5)
    close(uv, [430.5, 459.25])


@pytest.mark.parametrize("R_wc, X_world, sign_u, sign_v", [
    # A point straight ahead moves left on a right turn and down on an upward tilt.
    ([[0.8, 0, 0.6], [0, 1, 0], [-0.6, 0, 0.8]], [0, 0, 2], -1, 0),
    ([[1, 0, 0], [0, 0.8, -0.6], [0, 0.6, 0.8]], [0, 0, 2], 0, 1),
    # A point to the right moves up when the camera rolls clockwise.
    ([[0.8, -0.6, 0], [0.6, 0.8, 0], [0, 0, 1]], [1, 0, 2], 1, -1),
])
def test_documented_rotation_directions(R_wc, X_world, sign_u, sign_v):
    uv = project(K_REF, Pose(R_wc, [0, 0, 0]), X_world).uv
    assert np.sign(np.round(uv - [320, 240], 9)).tolist() == [sign_u, sign_v]


def test_unequal_focals_and_off_center_principal_point():
    pose = Pose(np.eye(3), [0, 0, 0])
    close(project(K_UNEQUAL, pose, [0, 0, 5]).uv, [330.5, 199.25])
    close(project(K_UNEQUAL, pose, [1, 1, 5]).uv, [460.5, 459.25])


def test_nonpositive_depth_is_flagged_without_affecting_valid_points():
    X = [[0, 0, 2], [1, 0, 0], [0, 0, 0], [0, 0, -2], [0.5, 0, 4]]
    uv, z, valid = project(K_REF, Pose(np.eye(3), [0, 0, 0]), X)
    assert valid.tolist() == [True, False, False, False, True]
    assert np.isnan(uv[~valid]).all()
    close(uv[valid], [[320, 240], [420, 240]])
    close(z, [2, 0, 0, -2, 4])


@pytest.mark.parametrize("z", [0, -1, np.nan, np.inf])
def test_unproject_rejects_invalid_depth(z):
    with pytest.raises(ValueError):
        unproject(K_REF, TILTED, [320, 240], z)


def test_transform_inversion_round_trips():
    X = points()
    close(camera_to_world(TILTED, world_to_camera(TILTED, X)), X)
    close(world_to_camera(TILTED, camera_to_world(TILTED, X)), X)
    close(TILTED.T_wc @ TILTED.T_cw, np.eye(4))
    close(invert_rigid(TILTED.T_cw), TILTED.T_wc)
    close(TILTED.T_cw, np.linalg.inv(TILTED.T_wc))
    homogeneous = np.c_[X, np.ones(len(X))]
    close((TILTED.T_cw @ homogeneous.T).T[:, :3], world_to_camera(TILTED, X))
    restored = Pose.from_T_cw(TILTED.T_cw)
    close(restored.R_wc, TILTED.R_wc)
    close(restored.C_world, TILTED.C_world)


def test_projection_round_trips_through_unproject():
    X = points()
    uv, z, valid = project(K_UNEQUAL, TILTED, X)
    assert 0 < valid.sum() < len(X)
    close(unproject(K_UNEQUAL, TILTED, uv[valid], z[valid]), X[valid])


def test_pose_json_round_trip_is_exact():
    restored = pose_from_dict(json.loads(json.dumps(pose_to_dict(TILTED))))
    assert restored.R_wc.tobytes() == TILTED.R_wc.tobytes()
    assert restored.C_world.tobytes() == TILTED.C_world.tobytes()


@pytest.mark.parametrize("change", [
    {"convention": "R_cw"}, {"extra": 1}, {"R_wc": (2 * np.eye(3)).tolist()}, {"C_world": [0, 0]},
])
def test_pose_deserialization_rejects_bad_records(change):
    with pytest.raises(ValueError):
        pose_from_dict({**pose_to_dict(TILTED), **change})


def test_pose_deserialization_rejects_missing_field():
    data = pose_to_dict(TILTED)
    del data["convention"]
    with pytest.raises(ValueError):
        pose_from_dict(data)


@pytest.mark.parametrize("scale", [0.01, 1, 2.5, 100])
def test_similarity_preserves_pixels_and_scales_depth(scale):
    similarity = Similarity(scale, R_OTHER, [3, -7, 11])
    X = points()
    before = project(K_UNEQUAL, TILTED, X)
    pose_b = similarity.apply_pose(TILTED)
    after = project(K_UNEQUAL, pose_b, similarity.apply_points(X))
    assert 0 < before.valid.sum() < len(X)
    assert np.array_equal(before.valid, after.valid)
    close(after.uv[after.valid], before.uv[before.valid], atol=1e-6)
    close(after.z / scale, before.z)
    close(pose_b.R_wc.T @ pose_b.R_wc, np.eye(3))


def test_similarity_matches_hand_calculation_and_inverts():
    # R_OTHER @ [1, 2, 3] = [-2, -3/13, 41/13]. Doubling and adding t = [1, 1, 1] gives the result.
    similarity = Similarity(2, R_OTHER, [1, 1, 1])
    close(similarity.apply_points([1, 2, 3]), [-3, 7 / 13, 95 / 13])
    X = points()
    close(similarity.inverse().apply_points(similarity.apply_points(X)), X)
    restored = similarity.inverse().apply_pose(similarity.apply_pose(TILTED))
    close(restored.R_wc, TILTED.R_wc)
    close(restored.C_world, TILTED.C_world)


@pytest.mark.parametrize("scale", [0, -1, np.nan, np.inf])
def test_similarity_rejects_invalid_scale(scale):
    with pytest.raises(ValueError):
        Similarity(scale, np.eye(3), [0, 0, 0])


@pytest.mark.parametrize("R", [1.01 * np.eye(3), np.diag([1, 1, -1]), np.full((3, 3), np.nan)])
def test_pose_rejects_scaled_mirrored_or_nonfinite_rotation(R):
    with pytest.raises(ValueError):
        Pose(R, [0, 0, 0])


def test_rotation_validation_is_transpose_invariant():
    # R.T @ R is within the 1e-6 tolerance (7.4e-7) but R @ R.T is not (1.1e-6).
    R = np.array([
        [0.866025, 0.017450, 0.499695],
        [0.000000, 0.999391, -0.034899],
        [-0.500000, 0.030224, 0.865498],
    ])
    for matrix in (R, R.T):
        with pytest.raises(ValueError):
            Pose(matrix, [0, 0, 0])


def test_accepted_approximate_rotation_can_be_inverted():
    R = np.round(R_TILTED, 6)
    assert 1e-7 < np.abs(R.T @ R - np.eye(3)).max() < 1e-6
    pose = Pose(R, [1, -2, 0.5])
    assert np.array_equal(pose.R_wc, R)  # Accepted as given, not normalized.
    Pose(R.T, [0, 0, 0])
    restored = Pose.from_T_cw(pose.T_cw)
    assert np.array_equal(restored.R_wc, R)
    close(restored.C_world, pose.C_world, atol=1e-5)
    Similarity(2, R, [1, 1, 1]).inverse()


@pytest.mark.parametrize("K", [
    [[0, 0, 320], [0, 800, 240], [0, 0, 1]],
    [[800, 0, 320], [0, -800, 240], [0, 0, 1]],
    [[800, 1, 320], [0, 800, 240], [0, 0, 1]],
    [[800, 0, 320], [0, 800, 240], [0, 0, 2]],
])
def test_invalid_intrinsics_are_rejected(K):
    with pytest.raises(ValueError):
        check_intrinsics(K)


def test_nonfinite_points_are_rejected():
    with pytest.raises(ValueError):
        project(K_REF, TILTED, [0, np.nan, 1])


def test_cube_fixture_is_deterministic_and_current():
    assert render() == render() == CUBE.read_text(encoding="utf-8")


def test_pixel_origin_is_top_left_pixel_center():
    # With cx = cy = 0 the optical axis hits (0, 0) exactly, with no half-pixel offset.
    uv = project([[800, 0, 0], [0, 800, 0], [0, 0, 1]], Pose(np.eye(3), [0, 0, 0]), [0, 0, 2]).uv
    assert uv.tolist() == [0, 0]
    cube = json.loads(CUBE.read_text(encoding="utf-8"))
    assert cube["pixel_convention"].startswith("(0, 0) is the center of the top-left pixel.")


def test_cube_has_exactly_the_expected_cameras():
    cube = json.loads(CUBE.read_text(encoding="utf-8"))
    assert sorted(camera["frame_id"] for camera in cube["cameras"]) == [
        "front", "left_side_facing_right", "near_face_behind", "near_face_on_camera_plane",
        "step_right_10cm", "yaw_right_pitch_up",
    ]


def test_cube_vertices_and_edges_form_a_one_meter_cube():
    cube = json.loads(CUBE.read_text(encoding="utf-8"))
    vertices = cube["vertices"]
    assert len(vertices) == 8
    assert {tuple(vertex) for vertex in vertices} == {
        (-0.5, -0.5, 2.5), (0.5, -0.5, 2.5), (-0.5, 0.5, 2.5), (0.5, 0.5, 2.5),
        (-0.5, -0.5, 3.5), (0.5, -0.5, 3.5), (-0.5, 0.5, 3.5), (0.5, 0.5, 3.5),
    }
    edges = cube["edges"]
    assert len(edges) == 12
    assert len({frozenset(edge) for edge in edges}) == 12
    for start, end in edges:
        assert start in range(8) and end in range(8)
        assert sum((a - b) ** 2 for a, b in zip(vertices[start], vertices[end])) == 1


def test_cube_front_to_step_displacement_at_both_depths():
    # A 0.10 m right step at fx = 800 shifts pixels by -80 / z: -32 at 2.5 m and -160/7 at 3.5 m.
    cube = json.loads(CUBE.read_text(encoding="utf-8"))
    pixels = {camera["frame_id"]: camera["pixels"] for camera in cube["cameras"]}
    expected_du = {2.5: -32, 3.5: -160 / 7}
    layers = []
    for vertex, front, step in zip(cube["vertices"], pixels["front"], pixels["step_right_10cm"],
                                   strict=True):
        layers.append(vertex[2])
        close(np.subtract(step, front), [expected_du[vertex[2]], 0], atol=1e-6)
    assert sorted(layers) == [2.5] * 4 + [3.5] * 4


def test_cube_pixels_match_independent_scalar_projection():
    # Plain Python on the file contents, without worker.geometry.
    cube = json.loads(CUBE.read_text(encoding="utf-8"))
    (fx, _, cx), (_, fy, cy), _ = cube["K"]
    invalid = 0
    for camera in cube["cameras"]:
        R, C = camera["pose"]["R_wc"], camera["pose"]["C_world"]
        assert len(camera["pixels"]) == len(camera["camera_z"]) == len(cube["vertices"]) == 8
        for X, pixel, depth in zip(cube["vertices"], camera["pixels"], camera["camera_z"]):
            x, y, z = (sum(R[row][col] * (X[row] - C[row]) for row in range(3)) for col in range(3))
            assert abs(z - depth) < 1e-8
            if z <= 0:
                assert pixel is None
                invalid += 1
            else:
                assert abs(pixel[0] - (fx * x / z + cx)) < cube["pixel_tolerance"]
                assert abs(pixel[1] - (fy * y / z + cy)) < cube["pixel_tolerance"]
    assert invalid == 8
