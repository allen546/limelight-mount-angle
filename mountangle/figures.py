"""Figures: coverage vs pitch, plan-view tag maps, side view, lens position sweeps."""
from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.patches import Polygon

from .config import Study
from .model import camera_positions, visible_counts
from .study import best, at, marked_pitches

TXT, TXT2, GRID = "#191919", "#666666", "#e6e6e6"
SERIES = ["#257de0", "#f47230", "#00b894", "#f2a600", "#ee7fac", "#008a17", "#6a4ce2", "#ec4647"]
SEQ = ["#d9d9d9", "#9dc8f7", "#519ced", "#2370cd", "#0f4a96", "#0e3d7e"]
plt.rcParams.update({"font.size": 9.5, "axes.edgecolor": "#bbbbbb", "axes.labelcolor": TXT,
                     "xtick.color": TXT2, "ytick.color": TXT2, "figure.dpi": 150})


PITCH_COLORS = ["#257de0", "#f47230", "#00b894", "#f2a600", "#6a4ce2", "#ec4647"]


def pitch_color(st: Study, marks, e: float) -> str:
    """Same pitch, same colour in every figure: marks in sorted order take the slots in order."""
    i = [round(m, 3) for _, m in marks].index(round(e, 3))
    return PITCH_COLORS[i % len(PITCH_COLORS)]


def _clean(ax):
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)


def _mark_lines(ax, st: Study, best_pitch: float, top: float):
    marks = sorted(st.compare_pitches + ([st.current_pitch] if st.current_pitch is not None else []))
    for e in st.compare_pitches:
        ax.axvline(e, color="#999999", lw=1, ls=(0, (3, 3)), label="_")
    if st.current_pitch is not None:
        ax.axvline(st.current_pitch, color="#555555", lw=1.4, label="_")
    if marks:                                 # the marked pitches as tick labels along the top edge
        top_ax = ax.secondary_xaxis("top")
        top_ax.set_xticks(marks, [f"{e:g}°" for e in marks], fontsize=8.5, color=TXT2)
        top_ax.tick_params(length=3, color="#999999")
        top_ax.spines["top"].set_visible(False)


def coverage_vs_pitch(st: Study, sweep: dict, out: Path):
    P = st.pitches
    b = best(P, sweep[st.main_set]["min"])
    fig, ax = plt.subplots(figsize=(7.2, 4.2))
    ax.axvspan(b[2], b[3], color="#cce3fd", alpha=0.7, lw=0)
    ax.text((b[2] + b[3]) / 2, 3, f"best band\n{b[2]:g}–{b[3]:g}°", ha="center", color=TXT2, fontsize=8.5)
    _mark_lines(ax, st, b[0], 99)
    for i, ps in enumerate(st.sets):
        ax.plot(P, sweep[ps.name]["min"] * 100, color=SERIES[i % len(SERIES)], lw=2, label=f"{ps.label} ({len(ps.x)})")
    if st.current_pitch is not None:
        ax.plot([], [], color="#555555", lw=1.4, label="current pitch")
    if st.compare_pitches:
        ax.plot([], [], color="#999999", lw=1, ls=(0, (3, 3)), label="compared pitches")
    used = np.any([sweep[ps.name]["min"] > 0.005 for ps in st.sets], axis=0)   # trim to where something is seen
    lo = P[used].min() - 5 if used.any() else P.min()
    hi = P[used].max() + 5 if used.any() else P.max()
    ax.set_xlim(max(P.min(), lo), min(P.max(), hi))
    ax.set_ylim(0, 100)
    ax.set_xlabel("Camera axis elevation above horizontal (deg)")
    ax.set_ylabel(f"Poses that see ≥ {st.min_tags} tag{'s' if st.min_tags > 1 else ''} (%)")
    _clean(ax)
    ax.legend(frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, -0.19), ncol=1)
    m = st.mount
    ax.set_title(f"Tag coverage vs pitch. {st.camera_name}, lens {m.height:g} {st.units} high, {m.forward:g} {st.units} ahead of the reference point",
                 loc="left", fontsize=10, fontweight="bold", pad=18)
    fig.tight_layout()
    fig.savefig(out / "coverage-vs-pitch.png", bbox_inches="tight")
    plt.close(fig)


def _draw_context(ax, st: Study):
    for sh in st.shapes:
        pts = np.array(sh["points"], float)
        ax.add_patch(Polygon(pts, closed=True, fc=sh.get("fill", "none"), ec=sh.get("edge", TXT), lw=1.0))
        if sh.get("name"):
            c = pts.mean(axis=0)
            ax.text(c[0], c[1], sh["name"], ha="center", va="center", fontsize=7.5, color=TXT)
    span = max(st.field_x[1] - st.field_x[0], st.field_y[1] - st.field_y[0])
    for t in st.tags:
        c = t.corners()[:, :2]                       # plan footprint: a flat line for a vertical tag
        ax.add_patch(Polygon(c, closed=True, fc=TXT, ec=TXT, lw=2.5))
        n = t.normal[:2] / max(np.linalg.norm(t.normal), 1e-9)
        if np.linalg.norm(n) > 0.2:                  # show which way it faces
            ax.annotate("", xy=t.center[:2] + 0.05 * span * n / np.linalg.norm(n), xytext=t.center[:2],
                        arrowprops=dict(arrowstyle="->", color=TXT, lw=1.1))


def tag_maps(st: Study, sweep: dict, out: Path):
    ps = st.set(st.main_set)
    if ps.grid is None:
        return
    P = st.pitches
    b = best(P, sweep[st.main_set]["min"])
    marks = marked_pitches(st, b[0])
    g = ps.grid
    xs, ys = g["xs"], g["ys"]
    X, Y = np.meshgrid(xs, ys)
    H = g["heading"]
    ntag = min(len(st.tags), 4)                  # colour steps 0..4; "4+" when the map has more tags
    cmap = ListedColormap(SEQ[: ntag + 1])
    norm = BoundaryNorm(np.arange(-0.5, ntag + 1), ntag + 1)
    pos = camera_positions(X.ravel(), Y.ravel(), H.ravel(), st.mount)
    n_all = visible_counts(st.tags, st.camera, st.detection, pos, H.ravel() + math.radians(st.mount.yaw_deg), [e for _, e in marks])
    w = (st.field_x[1] - st.field_x[0])
    ylo = min(Y[g["mask"]].min(), min(t.center[1] for t in st.tags)) - 8
    yhi = max(Y[g["mask"]].max(), max(t.center[1] for t in st.tags)) + 8
    ylo, yhi = max(ylo, st.field_y[0]), min(yhi, st.field_y[1])
    hgt = yhi - ylo
    fig, axs = plt.subplots(len(marks), 1, figsize=(6.4, 0.4 + len(marks) * 6.0 * hgt / w + 0.5), sharex=True, layout="constrained", squeeze=False)
    step = xs[1] - xs[0] if len(xs) > 1 else 1.0
    for ax, (lab, e), n in zip(axs[:, 0], marks, n_all):
        n = n.reshape(X.shape).astype(float)
        frac = (n[g["mask"]] >= st.min_tags).mean()
        n = np.minimum(n, ntag)
        n[~g["mask"]] = np.nan
        ax.pcolormesh(xs, ys, n, cmap=cmap, norm=norm, shading="nearest")
        _draw_context(ax, st)
        ax.set_xlim(*st.field_x)
        ax.set_ylim(ylo, yhi)
        ax.set_aspect("equal")
        ax.set_title(f"Pitch {lab}: {frac * 100:.0f} % of the area sees ≥ {st.min_tags} tag{'s' if st.min_tags > 1 else ''}", loc="left", fontsize=10)
        ax.set_ylabel(f"y ({st.units})")
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
    axs[-1, 0].set_xlabel(f"x ({st.units})")
    cb = fig.colorbar(plt.cm.ScalarMappable(norm=norm, cmap=cmap), ax=axs[:, 0], ticks=range(ntag + 1),
                      orientation="horizontal", fraction=0.04, pad=0.02, aspect=40)
    if len(st.tags) > ntag:
        cb.set_ticklabels([str(i) for i in range(ntag)] + [f"{ntag}+"])
    cb.set_label("Tags fully seen")
    fig.suptitle(f"{ps.label}. Reference point on each square, robot front aimed as the config says. Arrows: tag facing. White = outside the area.",
                 fontsize=8, color=TXT2, x=0.02, ha="left")
    fig.savefig(out / "tag-maps.png", bbox_inches="tight")
    plt.close(fig)


def side_view(st: Study, sweep: dict, out: Path):
    """Vertical slice along the robot heading at one reference pose."""
    sv = st.side_view
    tc = np.mean([t.center[:2] for t in st.tags], axis=0)
    if "robot" in sv:
        rx, ry = sv["robot"]
        if "heading_deg" in sv:
            hd = math.radians(sv["heading_deg"])
        else:
            ax_, ay_ = sv.get("aim", tc)
            hd = math.atan2(ay_ - ry, ax_ - rx)
    else:                                  # default: the pose of the main set at its median distance from the tags
        ps = st.set(st.main_set)
        dist = np.hypot(ps.x - tc[0], ps.y - tc[1])
        i = int(np.argsort(dist)[len(dist) // 2])
        rx, ry, hd = float(ps.x[i]), float(ps.y[i]), float(ps.heading[i])
    d = np.array([math.cos(hd), math.sin(hd)])
    cam = camera_positions(np.array([rx]), np.array([ry]), np.array([hd]), st.mount)[0]
    c0 = (cam[:2] - np.array([rx, ry])) @ d
    b = best(st.pitches, sweep[st.main_set]["min"])
    marks = marked_pitches(st, b[0])
    half = st.camera.vfov_deg / 2
    # only tags ahead of the robot and inside the horizontal view belong in this slice
    side = np.array([-d[1], d[0]])
    half_h = math.radians(st.camera.hfov_deg / 2)
    shown = []
    for t in st.tags:
        v = t.center[:2] - cam[:2]
        if v @ d > 0 and abs(math.atan2(v @ side, v @ d)) <= half_h:
            shown.append(t)
    shown = shown or st.tags
    tz = max(t.center[2] for t in shown)
    td = max((t.center[:2] - np.array([rx, ry])) @ d for t in shown)
    L = math.hypot(td - c0, tz - cam[2]) * 1.25
    xmax, zmax = td, tz
    for sh in sv.get("shapes", []):
        pts = np.array(sh["points"], float)
        xmax = max(xmax, ((pts[:, :2] - np.array([rx, ry])) @ d).max())
        zmax = max(zmax, pts[:, 2].max())
    fig, ax = plt.subplots(figsize=(7.2, 4.6))
    ax.axhline(0, color="#888888", lw=2)
    front = sv.get("robot_front", 9.0)   # outline ahead of / behind the reference point: drawing only
    back = sv.get("robot_back", 9.0)
    ax.add_patch(plt.Rectangle((-back, 0), front + back, sv.get("robot_height", 9.0), fc="#dddddd", ec="#888888"))
    ax.axvline(0, color="#bbbbbb", lw=0.8, ls=":")
    for sh in sv.get("shapes", []):
        pts = np.array(sh["points"], float)
        pts = np.c_[(pts[:, :2] - np.array([rx, ry])) @ d, pts[:, 2]]
        ax.add_patch(Polygon(pts, closed=True, fc=sh.get("fill", "#f0eeee"), ec=sh.get("edge", "#c0392b"), lw=1.2))
        if sh.get("name"):
            ax.text(*pts.mean(axis=0), sh["name"], ha="center", va="center", fontsize=8, color=TXT)
    for t in shown:
        p = np.array([(t.center[:2] - np.array([rx, ry])) @ d, t.center[2]])
        nv = np.array([t.normal[:2] @ d, t.normal[2]])
        ax.plot(*p, "s", color=TXT, ms=6)
        ax.annotate("", xy=p + 0.12 * L * nv / max(np.linalg.norm(nv), 1e-9), xytext=p, arrowprops=dict(arrowstyle="->", color=TXT, lw=1.1))
    ax.plot(c0, cam[2], "o", color=TXT, ms=5)
    for lab, e in marks:
        col = pitch_color(st, marks, e)
        for s in (-half, half):
            a = math.radians(e + s)
            ax.plot([c0, c0 + L * math.cos(a)], [cam[2], cam[2] + L * math.sin(a)], color=col, lw=1.1, ls="-" if s > 0 else (0, (4, 2)))
        a = math.radians(e)
        ax.plot([c0, c0 + 0.25 * L * math.cos(a)], [cam[2], cam[2] + 0.25 * L * math.sin(a)], color=col, lw=2.5, label=f"{lab} axis ± {half:g}°")
    ax.set_aspect("equal")
    pad = 0.1 * L
    ax.set_xlim(-back - pad, xmax + pad)
    ax.set_ylim(-0.05 * L, max(zmax, cam[2]) + pad)
    xr = ax.get_xlim()[1] - ax.get_xlim()[0]
    yr = ax.get_ylim()[1] - ax.get_ylim()[0]
    fig.set_size_inches(7.2, min(6.0, max(2.8, 6.0 * yr / xr + 1.2)))   # height follows the slice shape
    ax.set_xlabel(f"Distance ahead of the reference point ({st.units})")
    ax.set_ylabel(f"Height ({st.units})")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    h, l = ax.get_legend_handles_labels()
    fig.legend(h, l, frameon=False, fontsize=8, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=min(3, len(marks)))
    ax.set_title(f"Side view along the robot heading, reference point at ({rx:.4g}, {ry:.4g}). Dashed = lower FOV edge. Arrows = tag normals.",
                 loc="left", fontsize=9.5)
    fig.tight_layout()
    fig.savefig(out / "side-view.png", bbox_inches="tight")
    plt.close(fig)


def position_sweeps(st: Study, sweep: dict, pos: dict, out: Path):
    keys = [k for k in ("forward", "left", "height") if (k, st.main_set) in pos]
    if not keys:
        return
    P = st.pitches
    words = {"forward": "Lens ahead of reference point", "left": "Lens left of reference point", "height": "Lens height"}
    area = [s for s in st.sets if s.grid is not None]
    base = {k: getattr(st.mount, k) for k in keys}

    # a. best pitch per area set, coloured like the coverage chart
    fig, axs = plt.subplots(1, len(keys), figsize=(3.3 * len(keys), 3.4), squeeze=False, sharey=True)
    for j, key in enumerate(keys):
        ax = axs[0, j]
        for ps in area:
            rows = pos.get((key, ps.name))
            if not rows:
                continue
            col = SERIES[st.sets.index(ps) % len(SERIES)]
            ax.plot([v for v, _ in rows], [best(P, c)[0] for _, c in rows], color=col, lw=2, marker="o", ms=4, label=ps.label)
        ax.axvline(base[key], color="#999999", lw=1, ls=(0, (3, 3)))
        ax.set_xlabel(f"{words[key]} ({st.units})")
        if j == 0:
            ax.set_ylabel("Best elevation (deg)")
        _clean(ax)
    h, l = axs[0, 0].get_legend_handles_labels()
    fig.legend(h, l, frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=2)
    fig.suptitle(f"Best pitch vs lens position. One value changes; the others stay at the base mount (dotted line).",
                 x=0.01, ha="left", fontsize=10, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out / "position-best-pitch.png", bbox_inches="tight")
    plt.close(fig)

    # b. coverage of the main set: best pitch for each position against fixed pitches
    b0 = best(P, sweep[st.main_set]["min"])[0]
    marks = marked_pitches(st, b0)
    fixed = [(lab, e) for lab, e in marks if "(best)" not in lab]
    fig, axs = plt.subplots(1, len(keys), figsize=(3.3 * len(keys), 3.4), squeeze=False, sharey=True)
    for j, key in enumerate(keys):
        ax = axs[0, j]
        rows = pos[(key, st.main_set)]
        vs = [v for v, _ in rows]
        ax.plot(vs, [best(P, c)[1] * 100 for _, c in rows], color=TXT, lw=2, marker="o", ms=4, label="best pitch for that position")
        for lab, e in fixed:
            ax.plot(vs, [at(P, c, e) * 100 for _, c in rows], color=pitch_color(st, marks, e), lw=2, marker="o", ms=4, label=f"fixed {lab}")
        ax.axvline(base[key], color="#999999", lw=1, ls=(0, (3, 3)))
        ax.set_xlabel(f"{words[key]} ({st.units})")
        if j == 0:
            ax.set_ylabel(f"Poses that see ≥ {st.min_tags} tag{'s' if st.min_tags > 1 else ''} (%)")
        _clean(ax)
    h, l = axs[0, 0].get_legend_handles_labels()
    fig.legend(h, l, frameon=False, fontsize=8.5, loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=2)
    fig.suptitle(f"Coverage vs lens position: {st.set(st.main_set).label}", x=0.01, ha="left", fontsize=10, fontweight="bold")
    fig.tight_layout()
    fig.savefig(out / "position-coverage.png", bbox_inches="tight")
    plt.close(fig)

