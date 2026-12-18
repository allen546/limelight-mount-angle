"""Run a study: python -m mountangle CONFIG.toml [--out DIR] [--no-sweeps]"""
import argparse
import time
from pathlib import Path

from . import config, figures, study


def main():
    ap = argparse.ArgumentParser(prog="mountangle", description="Find the camera pitch that sees the most AprilTags.")
    ap.add_argument("config", help="study config (TOML)")
    ap.add_argument("--out", help="output folder (default: 'out' next to the config)")
    ap.add_argument("--no-sweeps", action="store_true", help="skip the lens position sweeps (faster)")
    a = ap.parse_args()
    t0 = time.time()
    st = config.load(a.config)
    out = Path(a.out) if a.out else st.path.parent / "out"
    out.mkdir(parents=True, exist_ok=True)
    sweep = study.pitch_sweep(st)
    pos = {} if a.no_sweeps else study.position_sweeps(st)
    rep = study.report(st, sweep, pos)
    (out / "report.md").write_text(rep)
    figures.coverage_vs_pitch(st, sweep, out)
    figures.tag_maps(st, sweep, out)
    figures.side_view(st, sweep, out)
    if pos:
        figures.position_sweeps(st, sweep, pos, out)
    print(rep)
    print(f"wrote {out} in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
