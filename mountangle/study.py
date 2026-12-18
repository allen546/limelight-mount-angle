"""Pitch sweep, best pitch, and lens position sweeps."""
from __future__ import annotations

import math
from dataclasses import replace

import numpy as np

from .config import PoseSet, Study
from .model import Mount, camera_positions, visible_counts


def counts(st: Study, ps: PoseSet, pitches, mount: Mount | None = None) -> np.ndarray:
    """Tags seen, shape (K pitches, N poses)."""
    mount = mount or st.mount
    pos = camera_positions(ps.x, ps.y, ps.heading, mount)
    return visible_counts(st.tags, st.camera, st.detection, pos, ps.heading + math.radians(mount.yaw_deg), pitches)


def coverage(st: Study, ps: PoseSet, pitches, mount: Mount | None = None, need: int | None = None) -> np.ndarray:
    """Fraction of poses that see at least `need` tags, per pitch."""
    need = st.min_tags if need is None else need
    return (counts(st, ps, pitches, mount) >= need).mean(axis=1)


TOLERANCE_DEG = 2.0   # a bracket may end up this far from its design pitch


def robust(pitches: np.ndarray, cov: np.ndarray, tol: float = TOLERANCE_DEG) -> np.ndarray:
    """Worst coverage within ±tol of each pitch (pitches outside the tried range count as 0)."""
    out = np.empty_like(cov)
    for i, e in enumerate(pitches):
        w = np.abs(pitches - e) <= tol + 1e-9
        edge = e - tol < pitches.min() - 1e-9 or e + tol > pitches.max() + 1e-9
        out[i] = 0.0 if edge else cov[w].min()
    return out


def best(pitches: np.ndarray, cov: np.ndarray, band_pts: float = 0.01):
    """Best pitch: the one whose worst coverage within ±TOLERANCE_DEG is highest.

    A pitch next to a cliff scores low, because a bracket a little off would fall over it.
    Returns the pitch, its coverage, and the band of pitches whose worst case is within `band_pts` of the best.
    """
    r = robust(pitches, cov)
    i = int(np.argmax(r + 1e-6 * cov))
    band = pitches[r >= r[i] - band_pts]
    return float(pitches[i]), float(cov[i]), float(band.min()), float(band.max())


def at(pitches: np.ndarray, cov: np.ndarray, e: float) -> float:
    return float(cov[np.argmin(np.abs(pitches - e))])


def pitch_sweep(st: Study) -> dict:
    """For every pose set: coverage for >= 1 tag, >= min_tags, all tags."""
    out = {}
    for ps in st.sets:
        n = counts(st, ps, st.pitches)
        out[ps.name] = {"any": (n >= 1).mean(1), "min": (n >= st.min_tags).mean(1), "all": (n == len(st.tags)).mean(1)}
    return out


def position_sweeps(st: Study, sets: list[str] | None = None) -> dict:
    """For each swept mount value: best pitch and coverage, per pose set. Others stay at the base mount."""
    sets = sets or [s.name for s in st.sets]
    out = {}
    for key, values in st.sweeps.items():
        for name in sets:
            ps = st.set(name)
            rows = []
            for v in values:
                cov = coverage(st, ps, st.pitches, replace(st.mount, **{key: v}))
                rows.append((v, cov))
            out[(key, name)] = rows
    return out


def marked_pitches(st: Study, best_pitch: float) -> list[tuple[str, float]]:
    """The pitches to show in maps and tables: compare pitches, current, best."""
    marks = [(f"{e:g}°", e) for e in st.compare_pitches]
    if st.current_pitch is not None:
        marks.append((f"{st.current_pitch:g}° (current)", st.current_pitch))
    marks.append((f"{best_pitch:g}° (best)", best_pitch))
    seen, out = set(), []
    for lab, e in sorted(marks, key=lambda m: m[1]):
        if round(e, 3) in seen:
            continue
        seen.add(round(e, 3))
        out.append((lab, e))
    return out


def report(st: Study, sweep: dict, pos: dict) -> str:
    P = st.pitches
    main = sweep[st.main_set]["min"]
    b = best(P, main)
    marks = marked_pitches(st, b[0])
    k = st.min_tags
    L = [f"# {st.title}", ""]
    L.append(f"Camera: {st.camera_name}, {st.camera.width_px} × {st.camera.height_px} px, {st.camera.hfov_deg:g}° × {st.camera.vfov_deg:g}° FOV. "
             f"Lens {st.mount.forward:g} {st.units} ahead of the reference point, {st.mount.left:g} {st.units} left, {st.mount.height:g} {st.units} high, yaw {st.mount.yaw_deg:g}°.")
    L.append(f"A tag counts when all 4 corners are {st.detection.edge_margin_px:g} px inside the image, its shortest edge is at least {st.detection.min_tag_side_px:g} px, "
             f"and the camera is within {st.detection.max_view_angle_deg:g}° of the tag normal.")
    L.append("")
    L.append(f"**Best pitch for \"{st.set(st.main_set).label}\": {b[0]:g}° above horizontal** ({b[1] * 100:.1f} % of poses see ≥ {k} tag{'s' if k > 1 else ''}). "
             f"Best = the pitch whose worst coverage within ±{TOLERANCE_DEG:g}° is highest, so a bracket a little off still works. Pitches from {b[2]:g}° to {b[3]:g}° are within 1 point of it in that worst case.")
    L.append("")
    L.append("## Coverage at the marked pitches")
    L.append("")
    cols = [("≥ 1", "any")] + ([(f"≥ {k}", "min")] if k > 1 else []) + ([(f"all {len(st.tags)}", "all")] if len(st.tags) > k > 1 else [])
    L.append("Each cell: poses that see " + " / ".join(c for c, _ in cols) + (" tag (%)." if len(cols) == 1 else " tags (%)."))
    L.append("")
    L.append("| Pose set | " + " | ".join(lab for lab, _ in marks) + " | Best for this set |")
    L.append("|---|" + "---|" * (len(marks) + 1))
    for ps in st.sets:
        s = sweep[ps.name]
        cells = [" / ".join(f"{at(P, s[key], e) * 100:.0f}" for _, key in cols) for _, e in marks]
        bb = best(P, s["min"])
        L.append(f"| {ps.label} ({len(ps.x)} poses) | " + " | ".join(cells) + f" | {bb[0]:g}° ({bb[1] * 100:.1f} %), band {bb[2]:g}–{bb[3]:g}° |")
    if pos:
        L.append("")
        L.append("## Lens position sweeps")
        L.append("")
        L.append(f"One mount value changes at a time; the others stay at the base. Coverage = poses that see ≥ {k} tag{'s' if k > 1 else ''}.")
        fixed = [e for _, e in marks if abs(e - b[0]) > 1e-6]
        for (key, name), rows in pos.items():
            L.append("")
            L.append(f"**{key}**, {st.set(name).label}")
            L.append("")
            L.append(f"| {key} ({st.units}) | Best pitch | Coverage at best | " + " | ".join(f"At fixed {e:g}°" for e in fixed) + " |")
            L.append("|---|---|---|" + "---|" * len(fixed))
            for v, cov in rows:
                bb = best(P, cov)
                L.append(f"| {v:g} | {bb[0]:g}° | {bb[1] * 100:.1f} % | " + " | ".join(f"{at(P, cov, e) * 100:.1f} %" for e in fixed) + " |")
    return "\n".join(L) + "\n"
