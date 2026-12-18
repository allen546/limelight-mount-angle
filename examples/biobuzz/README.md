# Example: our robot in FTC BIOBUZZ

This is the study we ran for our robot in the FTC 2026-27 game BIOBUZZ. Run it again with:

```sh
uv run mountangle examples/biobuzz/config.toml
```

The figures and `out/report.md` in this folder come from that command.

## The problem

Our robot shoots balls into the open CELL of the HIVE. A Limelight 3A reads the 4 AprilTags on the CELL and corrects the odometry position. The robot aims by turning the chassis, so the camera faces the CELL when the robot shoots.

The geometry makes the pitch hard to choose:

- The HIVE turns on a pivot 43.95 in above the tiles and stops at ±30°. The open CELL tilts 30° up.
- The tags are on the outside of the CELL floor, about 49.9 in up. They face 30° from straight down, toward the shooter.
- From the lens (about 10.6 in up), the tags are 25° above horizontal at the far corners and 70° above horizontal close to the CELL. The Limelight 3A sees only 42° vertically. So one pitch cannot cover the whole range.

![Side view](out/side-view.png)

## Reference point

Our reference point is the Pinpoint odometry tracking point, because our logs record that point. It is not the middle of the robot: the outline is 15.99 in ahead of it, 6.84 in behind, 7.84 in to the left and 8.70 in to the right. The lens position (7.2 in forward, 10.62 in up) is measured from the same point. We got it from a camera calibration against the same logs.

## Pose sets

| Set | What it is |
|---|---|
| Shootable, ±60° | Every reference point position (1 in grid) at least 4 in in front of the CELL opening and within 60° of its axis, 9 in from the walls. The robot front aims at the CELL. This set picks the best pitch. |
| Shootable, ±45° | The same, within 45°: no wide-angle shots. |
| Logged shots | 1332 shot starts from our practice and match logs, folded onto one CELL. |
| Logged TeleOp driving | Every 80th row of our TeleOp logs (10 545 poses), folded onto one CELL. |

Tag positions come from the game manual drawings, not from a measured field. They are in the built-in field map `biobuzz` (`mountangle/fields/biobuzz.fmap`, Limelight format): the 4 tags of the audience-side open CELL, IDs 34–37, in a frame with its origin at the field centre. No official map exists for this season yet.

## Results

With the lens where it is now (7.2 in ahead of the reference point, 10.62 in up):

| Pitch | Shootable ±60°: ≥ 2 tags | Shootable ±45°: ≥ 2 tags | Logged shots: ≥ 2 tags |
|---|---|---|---|
| 37.1° (first bracket, one reading) | 73 % | 67 % | 92 % |
| **46.4° (bracket we built)** | **87 %** | **85 %** | **93 %** |
| 50.5° (best for ±60°) | 89 % | 89 % | 93 % |
| 52.9° (first bracket, other reading) | 88 % | 92 % | 93 % |

![Coverage vs pitch](out/coverage-vs-pitch.png)

What this means:

- **37.1° is too low.** The camera loses the tags when the robot is close to the CELL (the grey area under the CELL in the tag maps).
- **Our 46.4° bracket is within 2 points of the best.** We chose it for a lens at the reference point, where the best pitch is 46.5°. The lens ended up 7.2 in forward, so the best pitch moved to 50.5°.
- **Logged shots hardly care.** We shoot near the wall, nearly straight on. Every pitch from 38° to 53° sees ≥ 2 tags in 92–93 % of logged shots. The other 7 % (88 shots) have the robot turned about 124° away from the CELL; no pitch helps there.
- **Driving time is limited by heading, not pitch.** Only about 34 % of TeleOp poses see ≥ 2 tags at any pitch, because the camera often does not face the CELL.

![Tag maps](out/tag-maps.png)

## Lens position

![Best pitch vs lens position](out/position-best-pitch.png)

![Coverage vs lens position](out/position-coverage.png)

The tool moves the lens around where it is now: 1.8 in behind to 16.2 in ahead of the reference point, ±9 in sideways, 7.6 to 16.6 in high.

- **Forward / back matters most.** The best pitch rises about 0.6° for each inch forward: 45.5° at 1.8 in behind, 56.5° at 16.2 in ahead. A lens further back also sees more: 95 % at 1.8 in behind against 81 % at 16.2 in ahead, each at its best pitch. Further back, the camera is further from the CELL, so the tags stay inside the 42° window over more of the area.
- **Sideways does not matter.** A sideways shift moves the tags left or right in the image. The horizontal FOV has room to spare.
- **Height matters a little.** The best pitch falls about 0.7° for each inch higher (52.5° at 7.6 in, 46° at 16.6 in). Coverage stays within 1.5 points.
- **A fixed pitch is robust near the centre.** 46.4° stays within 2 points of the best for any lens from 1.8 in behind to 7.2 in ahead.

## Advice for a bracket

1. Decide the forward position first. Then read the best pitch from `position-best-pitch.png`.
2. If you can, give the bracket slots or holes over about ±5° around that pitch. Then you can tune on the field without a new part.
3. Keep the camera facing forward with no roll. Put it sideways where it is easiest to mount.
4. After you fit it, measure the real lens position and pitch, put them in the config, and run the study again.

## 3D demo

Open `3d-demo.html` in a browser (it loads three.js from unpkg.com). It draws the BIOBUZZ HIVEs to the manual dimensions. You can drag the robot, change the pitch and lens position, and see the Limelight image and the coverage update. It has its own JavaScript copy of the model and only knows the BIOBUZZ field.
