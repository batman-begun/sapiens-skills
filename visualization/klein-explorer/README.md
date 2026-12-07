# The Second Pass

![A 3D diorama with amber and mint paths starting from the same brief and converging at an evidence check](klein-card.jpg)

The ivory starting block is the brief. Amber follows the first idea and its assumptions. Mint starts again from the goal and constraints. Both routes meet at the same evidence check before a provisional decision.

[Download the GLB](klein-two-passes.glb) and orbit it in a glTF viewer or import it into Blender. The brief, each route and the evidence check have named groups.

Rebuild from the repository root with Blender 4.3+, then generate the promotional card with Python, Pillow and DejaVu fonts.

```sh
blender -b -t 8 --python-exit-code 1 --python visualization/klein-explorer/build_scene.py
python3 visualization/klein-explorer/build_card.py
```

[Uncaptioned render](klein-diorama.jpg) · [Skill 002](../../skills/klein-explorer/SKILL.md)
