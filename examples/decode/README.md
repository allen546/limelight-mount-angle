# Example: FTC DECODE (2025-26)

This example uses the field of FTC DECODE. The robot and the mount are made-up values; replace them with yours. Run it with:

```sh
uv run mountangle examples/decode/config.toml
```

## Field and tags

- Frame: the FTC field coordinate system for DECODE, in inches. The origin is the field centre on the tiles. +x points to the audience, +y from the red wall toward the blue alliance, z up. The GOALs are at the far end.
- Tags: Limelight's DECODE field map (built in as `decode`). It has tag 20 (blue GOAL) and tag 24 (red GOAL), 6.5 in. The FTC SDK (`AprilTagGameDatabase.getDecodeTagLibrary()`) gives the same poses. The study uses tag 24 only. Both centres are 29.5 in above the tiles. The tags are vertical. They face into the field, 54° from the GOAL wall.
- The obelisk tags (21–23) are not in the map, because they are not fixed field positions.
- The two launch zones are the tape triangles as we read them from the field drawing. Check them against the game manual before you trust the zone numbers.

## Robot

- Reference point: the centre of an 18 × 18 in robot. It stays 9 in from the walls.
- Camera: Limelight 3A, 4 in ahead of the reference point, 12 in high, facing forward.
- The robot turns to face the red GOAL tag. One GOAL tag is all it can see, so a pose counts with 1 tag.

## Results

| Pitch | Far launch zone | Audience launch zone | Whole field |
|---|---|---|---|
| 0° | 53 % | 100 % | 76 % |
| 10° | 76 % | 100 % | 88 % |
| 25° | 88 % | 100 % | 94 % |
| 26° (best for the far zone) | 89 % | 100 % | 90 % |

![Coverage vs pitch](out/coverage-vs-pitch.png)

- **The useful band is narrow, and it has a cliff at the top.** From the audience launch zone, the tag is about 130 in away and only about 8° above the lens. Above about 27° pitch, the bottom of the 42° view passes over it, and the robot loses the tag from the whole audience zone.
- **Near the GOAL, the tag is too high.** In the far zone, the grey area near the red GOAL is where the tag is above the top of the view. More pitch shrinks that area, up to the cliff.
- **The tool picks 26°.** The raw peak is at 27.5°, but it sits just under the cliff, so a bracket 1° high would lose the audience zone. The tool takes the pitch whose worst case within ±2° is best, and that keeps it clear of the cliff.

![Tag maps](out/tag-maps.png)

## Lens position

![Best pitch vs lens position](out/position-best-pitch.png)

![Coverage vs lens position](out/position-coverage.png)

The tool moves the lens around the given mount: 5 in behind to 13 in ahead of the reference point, ±9 in sideways, 9 to 18 in high.

- **Height:** a higher lens is closer to the tag height. The best pitch falls from 27.5° (lens 9 in high) to 22.5° (18 in high), and coverage in the far zone rises from 88 % to 91 %.
- **Forward / back:** a lens further back sees more near the GOAL (94 % at 5 in behind against 82 % at 13 in ahead). The best pitch hardly changes (25° to 26.5°).
