"""Camera model and tag visibility.

Frame: a right-handed field frame. x and y lie on the floor, z points up. All lengths use one unit (the config says which).
Robot pose: (x, y, heading) of the robot reference point. Any point on the robot works, if the lens offsets and the poses use the same one. The geometric centre of the footprint is the usual choice; logged poses use the point the log records (for example an odometry tracking point). Heading 0 points the robot front along +x; it grows counter-clockwise.
Camera: a pinhole on the robot. It sits `forward` ahead of the reference point, `left` to its left, `height` above the floor. It turns `yaw` from the robot front and tilts `pitch` up from horizontal. It has no roll.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

import numpy as np


@dataclass
class Camera:
    width_px: int
    height_px: int
    hfov_deg: float
    vfov_deg: float

    @property
    def fx(self) -> float:
        return (self.width_px / 2) / math.tan(math.radians(self.hfov_deg / 2))

    @property
    def fy(self) -> float:
        return (self.height_px / 2) / math.tan(math.radians(self.vfov_deg / 2))


@dataclass
class Detection:
    edge_margin_px: float = 8      # all 4 tag corners must be this far inside the image
    min_tag_side_px: float = 12    # shortest projected tag edge needed to decode
    max_view_angle_deg: float = 65  # angle between the tag normal and the ray to the camera


@dataclass
class Tag:
    center: np.ndarray   # (3,)
    normal: np.ndarray   # (3,) unit, points out of the printed face
    right: np.ndarray    # (3,) unit, one tag edge direction, in the tag plane
    size: float          # black square edge length
    name: str = ""

    def corners(self) -> np.ndarray:
        n = self.normal / np.linalg.norm(self.normal)
        r = self.right - (self.right @ n) * n
        r = r / np.linalg.norm(r)
        u = np.cross(n, r)
        h = self.size / 2
        return np.array([self.center + sr * h * r + su * h * u for sr, su in ((-1, -1), (1, -1), (1, 1), (-1, 1))])


@dataclass
class Mount:
    forward: float = 0.0
    left: float = 0.0
    height: float = 10.0
    yaw_deg: float = 0.0


def camera_positions(x, y, heading, mount: Mount) -> np.ndarray:
    """Lens positions (N,3) for robot poses x, y (N,), heading (N,) in radians."""
    c, s = np.cos(heading), np.sin(heading)
    return np.stack([x + mount.forward * c - mount.left * s,
                     y + mount.forward * s + mount.left * c,
                     np.full_like(np.asarray(x, float), mount.height)], -1)


def visible_counts(tags: list[Tag], cam: Camera, det: Detection, pos: np.ndarray, yaw: np.ndarray,
                   pitch_deg: np.ndarray) -> np.ndarray:
    """Number of tags fully seen.

    pos (N,3) lens positions, yaw (N,) camera yaw in radians, pitch_deg (K,) pitches.
    Returns an int array (K, N).
    """
    pos = np.asarray(pos, float)[None]                       # (1,N,3)
    yaw = np.asarray(yaw, float)[None]                       # (1,N)
    p = np.radians(np.atleast_1d(np.asarray(pitch_deg, float)))[:, None]   # (K,1)
    cy, sy, cp, sp = np.cos(yaw), np.sin(yaw), np.cos(p), np.sin(p)
    f = np.stack(np.broadcast_arrays(cy * cp, sy * cp, sp + 0 * cy), -1)  # forward (K,N,3)
    r = np.stack(np.broadcast_arrays(sy + 0 * p, -cy + 0 * p, 0 * cy + 0 * p), -1)  # image right
    u = np.cross(r, f)                                       # image up
    fx, fy = cam.fx, cam.fy
    hw, hh = cam.width_px / 2 - det.edge_margin_px, cam.height_px / 2 - det.edge_margin_px
    cos_max = math.cos(math.radians(det.max_view_angle_deg))
    n = np.zeros(f.shape[:2], int)
    for tag in tags:
        d = tag.center - pos[0]                              # (N,3)
        cosv = -(d @ (tag.normal / np.linalg.norm(tag.normal))) / np.linalg.norm(d, axis=-1)
        ok = np.broadcast_to(cosv > cos_max, n.shape).copy()
        pts = []
        for corner in tag.corners():
            q = corner - pos                                 # (1,N,3)
            z = np.sum(q * f, -1)
            ok &= z > 1e-3
            z = np.maximum(z, 1e-6)
            px = fx * np.sum(q * r, -1) / z
            py = fy * np.sum(q * u, -1) / z
            ok &= (np.abs(px) <= hw) & (np.abs(py) <= hh)
            pts.append((px, py))
        side = np.min([np.hypot(pts[k][0] - pts[(k + 1) % 4][0], pts[k][1] - pts[(k + 1) % 4][1]) for k in range(4)], axis=0)
        ok &= side >= det.min_tag_side_px
        n += ok
    return n
