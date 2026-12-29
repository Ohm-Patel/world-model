"""Pinhole cameras, rigid poses and scene similarities.

Camera axes are +x right, +y down, +z forward. R_wc maps camera directions to world directions and
C_world is the camera center in world units. Pixel (0, 0) is the center of the top-left pixel, with u
increasing rightward and v downward. Equations are written for column vectors. Batches are
arrays of shape (..., 3) holding one vector per row, so ``R @ x`` is computed as ``x @ R.T``.
"""
from dataclasses import dataclass
from typing import NamedTuple

import numpy as np

POSE_CONVENTION = "R_wc,C_world;column-vectors;camera=right,down,forward"
ROTATION_TOLERANCE = 1e-6


def _array(value, shape, name):
    """Return a read-only float64 copy, checking shape and finiteness."""
    out = np.array(value, dtype=np.float64)
    if out.shape != shape:
        raise ValueError(f"{name} must have shape {shape}, got {out.shape}")
    if not np.isfinite(out).all():
        raise ValueError(f"{name} must be finite")
    out.setflags(write=False)
    return out


def _vectors(value, size, name):
    out = np.asarray(value, dtype=np.float64)
    if out.ndim < 1 or out.shape[-1] != size:
        raise ValueError(f"{name} must have shape (..., {size}), got {out.shape}")
    if not np.isfinite(out).all():
        raise ValueError(f"{name} must be finite")
    return out


def _rotation(value, name):
    """Accept only proper rotations. Scaled or mirrored matrices are errors, never repaired."""
    R = _array(value, (3, 3), name)
    # Near the tolerance R.T @ R can pass while R @ R.T fails. Checking both means that a rotation
    # and its inverse are accepted or rejected together.
    error = max(np.abs(R.T @ R - np.eye(3)).max(), np.abs(R @ R.T - np.eye(3)).max())
    if error > ROTATION_TOLERANCE or np.linalg.det(R) < 0:
        raise ValueError(f"{name} must be orthonormal with determinant +1")
    return R


@dataclass(frozen=True, eq=False)
class Pose:
    """Camera-to-world pose. R_wc has shape (3, 3) and C_world has shape (3,)."""

    R_wc: np.ndarray
    C_world: np.ndarray

    def __post_init__(self):
        object.__setattr__(self, "R_wc", _rotation(self.R_wc, "R_wc"))
        object.__setattr__(self, "C_world", _array(self.C_world, (3,), "C_world"))

    @property
    def T_wc(self):
        """4x4 camera-to-world matrix [[R_wc, C_world], [0, 1]]."""
        T = np.eye(4)
        T[:3, :3], T[:3, 3] = self.R_wc, self.C_world
        return T

    @property
    def T_cw(self):
        """4x4 world-to-camera matrix [[R_wc.T, -R_wc.T @ C_world], [0, 1]]."""
        return invert_rigid(self.T_wc)

    @classmethod
    def from_T_wc(cls, T_wc):
        T = _rigid(T_wc, "T_wc")
        return cls(T[:3, :3], T[:3, 3])

    @classmethod
    def from_T_cw(cls, T_cw):
        return cls.from_T_wc(invert_rigid(T_cw))


def _rigid(value, name):
    T = _array(value, (4, 4), name)
    if not np.array_equal(T[3], [0, 0, 0, 1]):
        raise ValueError(f"{name} must have last row [0, 0, 0, 1]")
    _rotation(T[:3, :3], f"{name} rotation")
    return T


def invert_rigid(T):
    """Invert a 4x4 rigid transform: [[R, t], [0, 1]] becomes [[R.T, -R.T @ t], [0, 1]]."""
    T = _rigid(T, "T")
    out = np.eye(4)
    out[:3, :3] = T[:3, :3].T
    out[:3, 3] = -T[:3, :3].T @ T[:3, 3]
    return out


def world_to_camera(pose, X_world):
    """X_cam = R_wc.T @ (X_world - C_world), for points of shape (..., 3)."""
    return (_vectors(X_world, 3, "X_world") - pose.C_world) @ pose.R_wc


def camera_to_world(pose, X_cam):
    """X_world = R_wc @ X_cam + C_world, for points of shape (..., 3)."""
    return _vectors(X_cam, 3, "X_cam") @ pose.R_wc.T + pose.C_world


def check_intrinsics(K):
    """Return K as float64 [[fx, 0, cx], [0, fy, cy], [0, 0, 1]], or raise ValueError."""
    K = _array(K, (3, 3), "K")
    if K[0, 0] <= 0 or K[1, 1] <= 0:
        raise ValueError("fx and fy must be positive")
    if K[0, 1] != 0 or K[1, 0] != 0 or not np.array_equal(K[2], [0, 0, 1]):
        raise ValueError("K must be [[fx, 0, cx], [0, fy, cy], [0, 0, 1]]")
    return K


class Projection(NamedTuple):
    """uv has shape (..., 2) in pixels. z is camera depth and valid is z > 0, both shape (...)."""

    uv: np.ndarray
    z: np.ndarray
    valid: np.ndarray


def project(K, pose, X_world):
    """Project world points of shape (..., 3) to pixels without clipping to the image.

    Points with camera z <= 0 have valid False and uv NaN, so they cannot pass as pixels. Positive
    depth is a requirement of the projection, not a near plane. The renderer clips separately.
    """
    K = check_intrinsics(K)
    X_cam = world_to_camera(pose, X_world)
    z = X_cam[..., 2]
    valid = z > 0
    safe_z = np.where(valid, z, np.nan)
    uv = np.stack([
        K[0, 0] * X_cam[..., 0] / safe_z + K[0, 2],
        K[1, 1] * X_cam[..., 1] / safe_z + K[1, 2],
    ], axis=-1)
    return Projection(uv, z, valid)


def unproject(K, pose, uv, z):
    """Return the world point at pixel uv (..., 2) and camera depth z (...). Depth must be > 0."""
    K = check_intrinsics(K)
    uv = _vectors(uv, 2, "uv")
    z = np.asarray(z, dtype=np.float64)
    if z.shape != uv.shape[:-1]:
        raise ValueError(f"z must have shape {uv.shape[:-1]}, got {z.shape}")
    if not (np.isfinite(z) & (z > 0)).all():
        raise ValueError("z must be finite and positive")
    X_cam = np.stack([
        (uv[..., 0] - K[0, 2]) * z / K[0, 0],
        (uv[..., 1] - K[1, 2]) * z / K[1, 1],
        z,
    ], axis=-1)
    return camera_to_world(pose, X_cam)


@dataclass(frozen=True, eq=False)
class Similarity:
    """Map world a to world b by X_b = s_ba * R_ba @ X_a + t_ba, with s_ba > 0."""

    s_ba: float
    R_ba: np.ndarray
    t_ba: np.ndarray

    def __post_init__(self):
        s = float(self.s_ba)
        if not (np.isfinite(s) and s > 0):
            raise ValueError("s_ba must be finite and positive")
        object.__setattr__(self, "s_ba", s)
        object.__setattr__(self, "R_ba", _rotation(self.R_ba, "R_ba"))
        object.__setattr__(self, "t_ba", _array(self.t_ba, (3,), "t_ba"))

    def apply_points(self, X_a):
        return self.s_ba * (_vectors(X_a, 3, "X_a") @ self.R_ba.T) + self.t_ba

    def apply_pose(self, pose_a):
        """Move the center as a point and rotate the axes. Scale never enters the rotation."""
        return Pose(self.R_ba @ pose_a.R_wc, self.apply_points(pose_a.C_world))

    def inverse(self):
        R_ab = self.R_ba.T
        return Similarity(1 / self.s_ba, R_ab, -(R_ab @ self.t_ba) / self.s_ba)


def pose_to_dict(pose):
    """Return a JSON-ready pose. R_wc is a list of rows and floats round-trip exactly."""
    return {
        "convention": POSE_CONVENTION,
        "R_wc": pose.R_wc.tolist(),
        "C_world": pose.C_world.tolist(),
    }


def pose_from_dict(data):
    """Rebuild a pose, rejecting missing or extra fields and any other convention."""
    if not isinstance(data, dict) or data.keys() != {"convention", "R_wc", "C_world"}:
        raise ValueError("Pose must have exactly the fields convention, R_wc and C_world")
    if data["convention"] != POSE_CONVENTION:
        raise ValueError(f"Unsupported pose convention {data['convention']!r}")
    return Pose(data["R_wc"], data["C_world"])
