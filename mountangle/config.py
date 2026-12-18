"""Read a study config (TOML) and build the pose sets.

A config needs only: a field map, a camera, the lens position, and where the robot stands.
Everything else (pitch range, lens sweeps, aim point, drawing limits) has a default.
"""
from __future__ import annotations

import csv
import json
import math
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

from .model import Camera, Detection, Mount, Tag

FIELDS = Path(__file__).parent / "fields"
CAMERAS = {
    # key: display name, width px, height px, horizontal FOV deg, vertical FOV deg (maker's data sheet)
    "limelight3a": ("Limelight 3A", 640, 480, 54.5, 42.0),
}
UNIT = {"in": 1 / 0.0254, "m": 1.0}           # metres -> config unit
PITCHES = np.arange(-30.0, 90.0 + 1e-9, 0.5)  # every pitch the tool tries
SWEEP_IN = {"forward": np.arange(-9, 9.01, 3), "left": np.arange(-9, 9.01, 3), "height": np.arange(-3, 6.01, 1.5)}


@dataclass
class PoseSet:
    name: str
    label: str
    x: np.ndarray
    y: np.ndarray
    heading: np.ndarray            # radians
    grid: dict | None = None       # for area sets: xs, ys, mask (used by the maps)


@dataclass
class Study:
    path: Path
    title: str
    units: str
    camera: Camera
    camera_name: str
    detection: Detection
    min_tags: int
    mount: Mount
    current_pitch: float | None
    compare_pitches: list[float]
    pitches: np.ndarray
    sweeps: dict[str, list[float]]
    main_set: str
    sets: list[PoseSet]
    tags: list[Tag]
    field_x: tuple[float, float]
    field_y: tuple[float, float]
    shapes: list[dict] = field(default_factory=list)
    side_view: dict = field(default_factory=dict)

    def set(self, name: str) -> PoseSet:
        return next(s for s in self.sets if s.name == name)


def load_fmap(name: str, base: Path, units: str, use: list[int] | None) -> list[Tag]:
    """Tags from a Limelight field map (.fmap): a built-in name or a path.

    Each fiducial has `size` (mm) and a row-major 4x4 `transform` (metres). Its first column is the face normal;
    the other two lie in the tag plane (the convention of the Limelight and WPILib field maps).
    """
    p = FIELDS / f"{name}.fmap"
    if not p.exists():
        p = base / name
    if not p.exists():
        have = ", ".join(sorted(f.stem for f in FIELDS.glob("*.fmap")))
        raise SystemExit(f"field {name!r}: no such file, and not a built-in map ({have})")
    k = UNIT[units]
    tags = []
    for f in json.load(open(p))["fiducials"]:
        if use and f["id"] not in use:
            continue
        T = np.array(f["transform"], float).reshape(4, 4)
        tags.append(Tag(center=T[:3, 3] * k, normal=T[:3, 0], right=T[:3, 1], size=f["size"] / 1000 * k, name=str(f["id"])))
    if not tags:
        raise SystemExit(f"field {name!r}: no tags left (use_tags = {use})")
    return tags


def _heading_for(spec: dict, x: np.ndarray, y: np.ndarray, aim_default) -> np.ndarray:
    if "heading_deg" in spec:
        return np.full_like(x, math.radians(spec["heading_deg"]))
    ax, ay = spec.get("aim", aim_default)               # default: the middle of the tags in use
    return np.arctan2(ay - y, ax - x)


def _area_set(spec: dict, bounds, step, aim_default) -> PoseSet:
    (x0, x1), (y0, y1) = spec.get("bounds", bounds)
    step = spec.get("step", step)
    xs = np.arange(x0, x1 + 1e-9, step)
    ys = np.arange(y0, y1 + 1e-9, step)
    X, Y = np.meshgrid(xs, ys)
    kind = spec["type"]
    if kind == "wedge":
        apex = np.array(spec["apex"], float)
        a = math.radians(spec["axis_deg"])
        dx, dy = X - apex[0], Y - apex[1]
        along = dx * math.cos(a) + dy * math.sin(a)
        across = np.abs(dx * math.sin(a) - dy * math.cos(a))
        mask = (along >= spec.get("min_along", 0.0)) & (np.degrees(np.arctan2(across, along)) <= spec["half_angle_deg"])
        if "max_dist" in spec:
            mask &= np.hypot(dx, dy) <= spec["max_dist"]
    elif kind == "polygon":
        from matplotlib.path import Path as MPath
        mask = MPath(np.array(spec["points"], float)).contains_points(np.c_[X.ravel(), Y.ravel()]).reshape(X.shape)
    elif kind == "rect":
        mask = np.ones_like(X, bool)
    else:
        raise SystemExit(f"pose set {spec['name']}: unknown type {kind!r} (rect, wedge, polygon, file)")
    x, y = X[mask], Y[mask]
    return PoseSet(spec["name"], spec.get("label", spec["name"]), x, y, _heading_for(spec, x, y, aim_default),
                   grid={"xs": xs, "ys": ys, "mask": mask, "heading": _heading_for(spec, X, Y, aim_default)})


def _file_set(spec: dict, base: Path) -> PoseSet:
    rows = list(csv.DictReader(open(base / spec["path"])))
    cx, cy, ch = spec.get("columns", ["x", "y", "heading_deg"])
    x = np.array([float(r[cx]) for r in rows])
    y = np.array([float(r[cy]) for r in rows])
    h = np.radians([float(r[ch]) for r in rows])
    return PoseSet(spec["name"], spec.get("label", spec["name"]), x, y, h)


def load(path: str | Path) -> Study:
    path = Path(path)
    c = tomllib.load(open(path, "rb"))
    base = path.parent
    units = c.get("units", "in")
    if units not in UNIT:
        raise SystemExit(f"units must be 'in' or 'm', not {units!r}")
    k = UNIT[units] * 0.0254                    # inches -> config unit

    cam = c.get("camera", "limelight3a")
    if isinstance(cam, str):
        if cam not in CAMERAS:
            raise SystemExit(f"camera {cam!r}: not a preset ({', '.join(CAMERAS)}); give a [camera] table instead")
        cam_name, *spec = CAMERAS[cam]
        camera = Camera(*spec)
    else:
        camera, cam_name = Camera(cam["width_px"], cam["height_px"], cam["hfov_deg"], cam["vfov_deg"]), cam.get("name", "camera")
    det = c.get("detection", {})
    detection = Detection(det.get("edge_margin_px", 8), det.get("min_tag_side_px", 12), det.get("max_view_angle_deg", 65))

    tags = load_fmap(c["field"], base, units, c.get("use_tags"))
    aim_default = tuple(np.mean([t.center[:2] for t in tags], axis=0))

    half = c.get("field_size", 144 * k) / 2     # wall to wall (FTC: about 144 in), origin at the field centre
    margin = 9 * k                              # an 18 in robot stays this far from the walls
    bounds = [[-half + margin, half - margin]] * 2
    step = 1.0 * k
    sets = [_file_set(s, base) if s["type"] == "file" else _area_set(s, bounds, step, aim_default) for s in c["poses"]]

    m = c["mount"]
    mount = Mount(m.get("forward", 0.0), m.get("left", 0.0), m["height"], m.get("yaw_deg", 0.0))
    sweeps = {key: list(np.round(getattr(mount, key) + d * k, 4)) for key, d in SWEEP_IN.items()}
    sweeps["height"] = [h for h in sweeps["height"] if h > 0]

    fld = c.get("field_limits", [[-half, half], [-half, half]])
    return Study(
        path=path, title=c.get("title", path.stem), units=units,
        camera=camera, camera_name=cam_name, detection=detection, min_tags=c.get("min_tags", 1),
        mount=mount, current_pitch=m.get("pitch"), compare_pitches=list(m.get("compare", [])),
        pitches=PITCHES, sweeps=sweeps, main_set=sets[0].name, sets=sets, tags=tags,
        field_x=tuple(fld[0]), field_y=tuple(fld[1]),
        shapes=c.get("shapes", []), side_view=c.get("side_view", {}),
    )
