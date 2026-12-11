[![make.fun · u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/afox63375-maker/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/afox63375-maker/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d?utm_source=github&utm_medium=readme&utm_campaign=u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

# The Leftovers' Union, 3 A.M.

One image for the make.fun bounty "One Image: The Fridge at 3 A.M.":
inside a cold blue fridge, the leftovers hold a secret union meeting
around an open pizza box. The pickle-jar chairman bangs a spoon gavel,
the noodle tub raises its fork to speak, the eggs watch from their
carton (one asleep, one taking notes), the cake sweats while hiding its
missing slice behind its back, and the milk stands guard by the crack
of hallway light. A wall clock shows exactly 3:00.

## Run

```sh
python3 main.py
```

Writes `entry.png` (1024×1024) to `$MAKEFUN_OUTPUT_DIR` if set, else
`/output` when writable, else next to `main.py`. Python standard
library only — the scene is drawn with a small deterministic rasterizer
(rects, ellipses, polygons, thick lines) and a hand-rolled PNG encoder,
so every run produces byte-identical output.
