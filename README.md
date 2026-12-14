# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

[![make.fun](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/c/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/stfu-onad/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7-fresh-1002/rank.svg)](https://make.fun/c/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/stfu-onad/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7-fresh-1002/reward.svg)](https://make.fun/c/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

A tiny, earnest kitchen robot has clearly lost a fight with a bag of flour —
and won the loaf. Apron and face dusted white, one glowing eye wide with hope
and the other squinting with pride, it hoists a hilariously lopsided
sourdough on a tilted board: proud golden dome on the left, heavy lobe
sagging off the right edge, crumbs escaping, one small hand propping the
droop up. Warm morning kitchen, string lights, jars on the shelf, flour
everywhere.

## How it works

`main.py` is a fully procedural PIL illustration (no image assets, no
network): layered shapes, gradients, soft-blur glows and flour clouds,
rendered at 2x supersampling and downscaled for smooth edges. Seeded
randomness makes every run byte-identical.

```bash
python3 -P -s main.py            # writes /output/entry.png
python3 -P -s main.py out.png    # or a path of your choice
```

Output: one PNG, 1024x1024, under 1 MiB, in a few seconds.

Entry for the make.fun bounty
[u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7).
