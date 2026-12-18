# FTC DECODE: Limelight 3A, GOAL tags

Camera: Limelight 3A, 640 × 480 px, 54.5° × 42° FOV. Lens 4 in ahead of the reference point, 0 in left, 12 in high, yaw 0°.
A tag counts when all 4 corners are 8 px inside the image, its shortest edge is at least 12 px, and the camera is within 65° of the tag normal.

**Best pitch for "Far launch zone": 26° above horizontal** (88.7 % of poses see ≥ 1 tag). Best = the pitch whose worst coverage within ±2° is highest, so a bracket a little off still works. Pitches from 24.5° to 26° are within 1 point of it in that worst case.

## Coverage at the marked pitches

Each cell: poses that see ≥ 1 tag (%).

| Pose set | 0° | 10° | 25° | 26° (best) | Best for this set |
|---|---|---|---|---|---|
| Far launch zone (4096 poses) | 53 | 76 | 88 | 89 | 26° (88.7 %), band 24.5–26° |
| Audience launch zone (225 poses) | 100 | 100 | 100 | 100 | -8° (100.0 %), band -8–24° |
| Whole field (4096 poses) | 76 | 88 | 94 | 90 | 23.5° (93.5 %), band 20–23.5° |

## Lens position sweeps

One mount value changes at a time; the others stay at the base. Coverage = poses that see ≥ 1 tag.

**forward**, Far launch zone

| forward (in) | Best pitch | Coverage at best | At fixed 0° | At fixed 10° | At fixed 25° |
|---|---|---|---|---|---|
| -5 | 25° | 93.6 % | 64.0 % | 84.1 % | 93.6 % |
| -2 | 25.5° | 92.2 % | 60.4 % | 81.7 % | 92.0 % |
| 1 | 25.5° | 90.5 % | 56.6 % | 79.0 % | 90.3 % |
| 4 | 26° | 88.7 % | 52.6 % | 76.3 % | 88.4 % |
| 7 | 26° | 86.7 % | 48.5 % | 73.3 % | 86.3 % |
| 10 | 26.5° | 84.8 % | 44.3 % | 70.2 % | 84.0 % |
| 13 | 26.5° | 82.4 % | 39.8 % | 66.9 % | 81.6 % |

**forward**, Audience launch zone

| forward (in) | Best pitch | Coverage at best | At fixed 0° | At fixed 10° | At fixed 25° |
|---|---|---|---|---|---|
| -5 | -8.5° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| -2 | -8.5° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| 1 | -8° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| 4 | -8° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| 7 | -7.5° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| 10 | -7.5° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| 13 | -7° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |

**forward**, Whole field

| forward (in) | Best pitch | Coverage at best | At fixed 0° | At fixed 10° | At fixed 25° |
|---|---|---|---|---|---|
| -5 | 23° | 95.9 % | 82.1 % | 92.0 % | 96.2 % |
| -2 | 23° | 95.2 % | 80.3 % | 90.7 % | 95.6 % |
| 1 | 23° | 94.2 % | 78.4 % | 89.6 % | 94.7 % |
| 4 | 23.5° | 93.5 % | 76.5 % | 88.1 % | 93.9 % |
| 7 | 23.5° | 92.5 % | 74.4 % | 86.8 % | 92.8 % |
| 10 | 23.5° | 91.4 % | 72.3 % | 85.2 % | 91.8 % |
| 13 | 23.5° | 90.2 % | 70.0 % | 83.6 % | 90.6 % |

**left**, Far launch zone

| left (in) | Best pitch | Coverage at best | At fixed 0° | At fixed 10° | At fixed 25° |
|---|---|---|---|---|---|
| -9 | 25.5° | 88.6 % | 52.6 % | 76.3 % | 88.4 % |
| -6 | 26° | 88.7 % | 52.6 % | 76.3 % | 88.4 % |
| -3 | 26° | 88.7 % | 52.6 % | 76.3 % | 88.4 % |
| 0 | 26° | 88.7 % | 52.6 % | 76.3 % | 88.4 % |
| 3 | 26° | 88.7 % | 52.6 % | 76.3 % | 88.4 % |
| 6 | 26° | 88.6 % | 52.6 % | 76.3 % | 88.3 % |
| 9 | 25.5° | 88.1 % | 52.6 % | 76.3 % | 87.9 % |

**left**, Audience launch zone

| left (in) | Best pitch | Coverage at best | At fixed 0° | At fixed 10° | At fixed 25° |
|---|---|---|---|---|---|
| -9 | -8° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| -6 | -8° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| -3 | -8° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| 0 | -8° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| 3 | -8° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| 6 | -8° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| 9 | -8° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |

**left**, Whole field

| left (in) | Best pitch | Coverage at best | At fixed 0° | At fixed 10° | At fixed 25° |
|---|---|---|---|---|---|
| -9 | 23.5° | 90.8 % | 75.8 % | 86.3 % | 91.1 % |
| -6 | 23.5° | 91.9 % | 76.2 % | 87.2 % | 92.3 % |
| -3 | 23.5° | 92.8 % | 76.5 % | 87.8 % | 93.2 % |
| 0 | 23.5° | 93.5 % | 76.5 % | 88.1 % | 93.9 % |
| 3 | 23.5° | 93.8 % | 76.5 % | 88.2 % | 94.3 % |
| 6 | 23.5° | 93.8 % | 76.5 % | 88.2 % | 94.3 % |
| 9 | 23.5° | 93.8 % | 76.5 % | 88.2 % | 94.2 % |

**height**, Far launch zone

| height (in) | Best pitch | Coverage at best | At fixed 0° | At fixed 10° | At fixed 25° |
|---|---|---|---|---|---|
| 9 | 27.5° | 87.7 % | 41.2 % | 71.2 % | 86.3 % |
| 10.5 | 26.5° | 88.1 % | 47.0 % | 73.7 % | 87.3 % |
| 12 | 26° | 88.7 % | 52.6 % | 76.3 % | 88.4 % |
| 13.5 | 25° | 89.3 % | 58.0 % | 78.6 % | 89.3 % |
| 15 | 24° | 89.8 % | 62.9 % | 80.9 % | 90.3 % |
| 16.5 | 23.5° | 90.6 % | 67.6 % | 83.0 % | 91.1 % |
| 18 | 22.5° | 91.2 % | 71.9 % | 85.0 % | 88.9 % |

**height**, Audience launch zone

| height (in) | Best pitch | Coverage at best | At fixed 0° | At fixed 10° | At fixed 25° |
|---|---|---|---|---|---|
| 9 | -6.5° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| 10.5 | -7° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| 12 | -8° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| 13.5 | -8.5° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| 15 | -9.5° | 100.0 % | 100.0 % | 100.0 % | 100.0 % |
| 16.5 | -10° | 100.0 % | 100.0 % | 100.0 % | 3.1 % |
| 18 | -11° | 100.0 % | 100.0 % | 100.0 % | 0.0 % |

**height**, Whole field

| height (in) | Best pitch | Coverage at best | At fixed 0° | At fixed 10° | At fixed 25° |
|---|---|---|---|---|---|
| 9 | 24.5° | 92.6 % | 70.7 % | 85.7 % | 92.7 % |
| 10.5 | 24° | 93.0 % | 73.7 % | 87.0 % | 93.3 % |
| 12 | 23.5° | 93.5 % | 76.5 % | 88.1 % | 93.9 % |
| 13.5 | 23° | 93.9 % | 79.1 % | 89.2 % | 93.6 % |
| 15 | 22.5° | 94.3 % | 81.5 % | 90.5 % | 89.1 % |
| 16.5 | 21.5° | 94.6 % | 83.9 % | 91.5 % | 77.8 % |
| 18 | 21° | 95.0 % | 86.1 % | 92.4 % | 56.9 % |
