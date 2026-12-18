# limelight-mount-angle

Find the mount angle (pitch) and the lens position for a Limelight on your robot, so that it sees the most AprilTags.

The tool reads Limelight field maps (`.fmap`) and has a Limelight 3A preset. Other cameras work too: give their resolution and FOV in a `[camera]` table. This is a community tool, not an official Limelight product.

You describe the tags, the camera and the places where the robot needs a tag fix. The tool checks every pitch. For each pitch it counts how many of those robot poses see enough whole, readable tags. It then gives the best pitch, a band of good pitches, and how the answer changes when you move the lens.

It is a desk calculation. Use it before you cut a camera bracket, then check on the field.

![Coverage vs pitch on our robot](examples/biobuzz/out/coverage-vs-pitch.png)

## Why

A camera that reads field tags has a fixed vertical field of view. Close to the tags, they are high in the view. Far away, they are low. One pitch cannot cover both ends when the range of tag elevations is larger than the vertical FOV. The pitch picks which end you lose. The lens position (forward, sideways, height) moves that range. This tool puts numbers on the trade-off.

We built it for our FTC robot in BIOBUZZ (2026-27), team 28660. The tags there are on the underside of a tilted CELL, high above the robot. Our first bracket was 9° off the best pitch. The [BIOBUZZ example](examples/biobuzz/README.md) has the full study with our logged robot poses.

## Quick start

You need [uv](https://docs.astral.sh/uv/) (or Python 3.11+ with numpy and matplotlib).

```sh
git clone https://github.com/allen546/limelight-mount-angle
cd limelight-mount-angle
uv run mountangle examples/biobuzz/config.toml
```

The BIOBUZZ run takes under a minute. It writes `report.md` and the figures to `examples/biobuzz/out/`. Add `--no-sweeps` to skip the lens position sweeps (a few seconds), or `--out DIR` to write somewhere else.

To study your own robot, copy `examples/decode/config.toml` (FTC DECODE, tags on the GOALs) or the BIOBUZZ config, and change the values.

## What it gives

You do not need a field CAD model. Every output comes from the tag poses (the field map), the camera, the lens position and the robot poses. Field parts appear in the figures only as outlines that you type in yourself (`shapes`, `side_view`), and they do not change the numbers. For the same reason, the model does not know when a field part hides a tag.

| Output | What it shows |
|---|---|
| `report.md` | Best pitch and its band; coverage at your current and compared pitches for each pose set; tables for each lens position sweep |
| `coverage-vs-pitch.png` | Share of poses that see enough tags, against pitch, one line per pose set |
| `tag-maps.png` | Plan view of the main area: how many tags each robot position sees, at each marked pitch |
| `side-view.png` | Vertical slice along the robot heading at one pose: lens, FOV edges for each marked pitch, tags and their normals |
| `position-best-pitch.png` | Best pitch when the lens moves forward, sideways or up |
| `position-coverage.png` | Coverage when the lens moves, at the best pitch for each position and at your fixed pitches |

![Tag maps](examples/biobuzz/out/tag-maps.png)

## The reference point

Choose one fixed point on the robot. Measure the lens position from it, and give every robot pose as the position of that point. That is all the tool needs.

Any fixed point works: the centre of the robot footprint, one corner, or the point that your odometry reports. Use the point that is easiest for you:

- With no logs, the footprint centre or a corner is easy to measure on the robot.
- With logged poses, use the point that the log records (for example the odometry tracking point). Then measure the lens from that point too.

The robot size and outline do not change the numbers. They only change the drawings (`side_view`) and the area limits that you set yourself (`bounds`, `min_along`).

## The model

- **Camera**: a pinhole with the given resolution and FOV. No lens distortion. No roll.
- **Mount**: the lens sits `forward` ahead of the reference point, `left` to its left, `height` above the floor. It turns `yaw_deg` from the robot front and tilts up by the pitch.
- **A tag counts** when all of these are true:
  - all 4 corners are in front of the camera and at least `edge_margin_px` inside the image;
  - the shortest projected edge is at least `min_tag_side_px` (a proxy for range and decode limits);
  - the ray from the tag to the camera is within `max_view_angle_deg` of the tag normal.
- **A pose counts** when it sees at least `min_tags` tags.
- **Best pitch** = the pitch in the main pose set (the first one) whose worst coverage within ±2° is highest. A bracket can end up a degree or two off, and some curves have a cliff right next to their peak, so the tool does not take the raw peak. The **band** is every pitch whose worst case is within 1 point of the best.

Not modelled: occlusion (field parts, other robots, your own robot), motion blur, lighting, lens distortion, detection that degrades with distance before it fails. The detection limits are assumptions. In our study they changed the coverage numbers a little but did not move the best pitch.

## Config

A config is one short TOML file. This is the whole DECODE example:

```toml
title = "FTC DECODE: Limelight 3A, GOAL tags"
field = "decode"           # Limelight's DECODE field map (tags 20 and 24)
use_tags = [24]            # optional: only these tags count
camera = "limelight3a"

[mount]
forward = 4.0              # lens ahead of the reference point
height = 12.0              # lens above the tiles
compare = [0, 10, 25]      # optional: pitches to mark

[[poses]]                  # where the robot stands; the first set picks the best pitch
name = "far"
label = "Far launch zone"
type = "polygon"
points = [[-72, 72], [-72, -72], [0, 0]]
```

### Required

| Key | Meaning |
|---|---|
| `field` | The tags. A built-in map (`decode`, `intothedeep`, `biobuzz`) or the path to a Limelight field map (`.fmap`), the same file you upload to the Limelight. Make your own with the Limelight map builder. |
| `[mount] height` | Lens height above the tiles. |
| `[[poses]]` | One or more sets of robot poses (see below). |

### Optional

| Key | Default | Meaning |
|---|---|---|
| `camera` | `"limelight3a"` | A preset, or a table: `[camera] width_px, height_px, hfov_deg, vfov_deg` |
| `units` | `"in"` | `"in"` or `"m"`, for every length in the config and the output. The field map is in metres; the tool converts it. |
| `min_tags` | `1` | A pose counts when it sees at least this many tags. |
| `use_tags` | all tags | Only these tag IDs count. |
| `field_size` | 144 in | Wall to wall. Area sets keep the reference point 9 in from the walls. |
| `[mount] forward, left` | `0` | Lens position from the reference point. |
| `[mount] yaw_deg` | `0` | Camera turned from the robot front (left is positive). |
| `[mount] pitch` | none | Your current pitch, marked on every figure. |
| `[mount] compare` | none | More pitches to mark. |
| `[detection]` | 8 px, 12 px, 65° | `edge_margin_px`, `min_tag_side_px`, `max_view_angle_deg` (see The model). |

The tool picks the rest itself. It tries every pitch from −30° to 90° in 0.5° steps. It moves the lens 9 in forward, back and sideways, and from 3 in lower to 6 in higher.

### Pose sets

The frame is the field map's frame: origin at the field centre, z up. Heading 0° points the robot front along +x and grows counter-clockwise. Area sets are grids of reference point positions. File sets are logged poses of the reference point.

| `type` | Keys | Poses |
|---|---|---|
| `rect` | none | the whole field (inside the wall margin) |
| `polygon` | `points = [[x, y], ...]` | inside the polygon |
| `wedge` | `apex = [x, y]`, `axis_deg`, `half_angle_deg`, `min_along`, `max_dist` | inside a wedge that opens from `apex` along `axis_deg` |
| `file` | `path`, `columns` (default `["x", "y", "heading_deg"]`) | one pose per CSV row |

Area sets aim the robot front at the middle of the tags in use, because the robot faces the tags when it lines up to score (BIOBUZZ, DECODE). If the tags are not on a scoring target (for example the wall tags in INTO THE DEEP), pick the tag the robot locks onto with `use_tags`: the robot then turns to that tag. Set `aim = [x, y]` for another fixed point, or `heading_deg` for a fixed heading. Set `bounds = [[x0, x1], [y0, y1]]` to change the grid limits, and `step` to change the grid spacing (default 1 in).

### Drawing only

These keys change the figures, not the numbers.

```toml
[[shapes]]                 # outlines on the tag maps
name = "goal"
points = [[-22.75, -19.26], [-2.75, -19.26], [-2.75, -13.05], [-22.75, -13.05]]

[side_view]                # default: a typical pose from the first set
robot = [-12.75, -48.75]   # reference point position for the slice
robot_front = 15.99        # outline ahead of the reference point
robot_back = 6.84          # outline behind it

[[side_view.shapes]]       # 3D points, projected onto the slice
name = "goal"
points = [[-12.75, -19.26, 53.5], [-12.75, -8.83, 47.48], [-12.75, -1.83, 59.6], [-12.75, -12.26, 65.62]]
```

## Examples

- [`examples/biobuzz`](examples/biobuzz/README.md): our robot in FTC BIOBUZZ. Limelight 3A, 4 tags under a tilted CELL, shootable wedges, 1332 logged shots and 10 545 logged TeleOp poses. It also has a 3D field demo (`examples/biobuzz/3d-demo.html`).
- [`examples/decode`](examples/decode/README.md): FTC DECODE (2025-26). Limelight 3A, the two GOAL tags on the wall from the FTC SDK tag library, launch zones. A template for other fields.

## License

MIT
