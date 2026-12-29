# Camera geometry

CPU, float64, NumPy only. Import from `worker.geometry` with the repository root on the Python path.

## Conventions

| Item | Convention |
|---|---|
| Camera axes | +x right, +y down, +z forward, right-handed |
| Vectors | Column vectors in equations. Arrays hold one vector per row, shape `(..., 3)` |
| Lengths | World units, meters once metric scale is applied. Camera z has the same unit |
| Pixels | `[u, v]`, u right and v down, not clipped to the image. `(0, 0)` is the center of the top-left pixel |
| `R_wc` (3, 3) | Rotates camera directions into world. Its columns are the camera's right, down and forward axes in world |
| `C_world` (3,) | Camera center in world |
| `T_ab` (4, 4) | Maps coordinates in b to coordinates in a. `T_wc` is camera-to-world and `T_cw` is world-to-camera |
| `s_ba, R_ba, t_ba` | Similarity from world a to world b |
| `K` (3, 3) | `[[fx, 0, cx], [0, fy, cy], [0, 0, 1]]` in pixels of the final undistorted crop. No skew or distortion |

### Pixel origin

The center of the top-left pixel is `(0, 0)`, so the center of column `i`, row `j` is `(i, j)`. A W by H
image covers u from -0.5 to W - 0.5 and v from -0.5 to H - 0.5. `cx` and `cy` use the same origin, so
the projection equations contain no half-pixel term. Data from tools with another origin must be
converted once, where it enters or leaves this module. The COLMAP and browser conversions belong to
their integration tasks and are not implemented here.

Positive angles follow the right-hand rule about the camera's own axes. For `R_wc`:

| Rotation | Matrix | Positive angle |
|---|---|---|
| Yaw, about +y (down) | `[[c, 0, s], [0, 1, 0], [-s, 0, c]]` | Turns right |
| Pitch, about +x (right) | `[[1, 0, 0], [0, c, -s], [0, s, c]]` | Tilts up |
| Roll, about +z (forward) | `[[c, -s, 0], [s, c, 0], [0, 0, 1]]` | Rolls clockwise as seen by the camera |

## Equations

```text
World to camera     X_cam   = R_wc^T (X_world - C_world)
Camera to world     X_world = R_wc X_cam + C_world
Matrices            T_wc = [R_wc  C_world; 0 1]
                    T_cw = T_wc^-1 = [R_wc^T  -R_wc^T C_world; 0 1]
Projection, z > 0   u = fx x/z + cx,  v = fy y/z + cy   where [x y z]^T = X_cam
Unprojection        X_cam = [(u - cx) z/fx,  (v - cy) z/fy,  z]^T

Similarity, s > 0
  points            X_b = s_ba R_ba X_a + t_ba
  pose              R_wc,b = R_ba R_wc,a
                    C_b = s_ba R_ba C_a + t_ba
  result            X_cam,b = s_ba X_cam,a, so depth scales by s_ba and pixels do not change
  inverse           s_ab = 1/s_ba,  R_ab = R_ba^T,  t_ab = -R_ba^T t_ba / s_ba
```

Scale applies to points and centers, never to a rotation matrix. K does not change.

## Invalid input

- `project` returns `valid = False` and NaN pixels where camera z <= 0. Positive depth is a mathematical
  requirement of the projection, not a near plane. The eventual renderer handles near-plane clipping
  separately. The test is exact, so rounding can leave a point on the camera plane with a tiny positive z.
- `unproject` raises `ValueError` for nonpositive depth.
- Non-finite values, wrong shapes, scaled or mirrored rotations, nonpositive focal lengths and
  nonpositive similarity scales raise `ValueError`. Rotations are never silently repaired.

## Serialized pose

`pose_to_dict` gives `{"convention", "R_wc", "C_world"}`, with `R_wc` as a list of rows. Loading
rejects any other convention string or field set. Attach poses to frames by frame ID in the enclosing record.

## Commands

```sh
uv run --locked python -m worker.geometry.predict_projection kit/checks/projection.json runs/a3.json
uv run --locked python kit/checks/check.py projection runs/a3.json
uv run --locked python -m worker.geometry.export_cube contracts/cube.json
```
