# Half Asleep, Whole Heart (Almost)

[![make.fun bounty](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![rank](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/IqbalRebel21/musecloe-owlbarista-20261217/rank.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)
[![reward](https://make.fun/badge/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db/IqbalRebel21/musecloe-owlbarista-20261217/reward.svg)](https://make.fun/bounty/u-anhtan7d123-brewed-to-perfection-a-sleepy-owl-ce6116db)

A cozy storybook picture for the make.fun bounty
"Brewed to Perfection: A Sleepy Owl Barista's First Latte Art":
a tiny, sleepy owl barista in a teal cafe apron — one eye wide and earnest,
the other half-shut under a heavy lid, feathers ruffled, Zzz drifting —
carefully pouring steamed milk from a steel pitcher into an oversized red
ceramic mug. The foam lands as a hilariously crooked heart: one lobe
inflated, the other shrunk and pointy, the whole heart tilted off-centre
with a stray foam drip escaping. Morning light through an arched window,
bunting, shelves of cups and bean jars, a pastry plate and scattered coffee
beans fill the cafe around the frozen moment.

## How it works

`main.py` draws the whole scene procedurally with Pillow at 2x supersampling
(2048x2048) and downscales to a 1024x1024 PNG. Every element is vector-style
shapes, beziers and parametric curves: the crooked heart is a parametric
heart curve with asymmetric lobe scaling and tilt, the half-shut eye is a
droopy lid polygon clipped to the eye ellipse, and soft shading/vignette
come from blurred alpha masks. No external assets, fonts or network access;
the render is deterministic (fixed seed).

## Run

```bash
python3 main.py
```

Writes `/output/entry.png` (and `./entry.png` next to the script),
1024x1024, under 1 MiB. Requires Pillow.

## License

MIT — see [LICENSE](LICENSE).
