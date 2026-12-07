# The shape of an idea

![Four stacked platforms showing fragments, clusters, an explicit graph, and a delegation console](sapiens-layers.jpg)

A 3D interpretation of the [four-layer CEP diagram](../assets/diagrams/cognitive-layers.svg). The geometry shows a conceptual model for human practice. The first three stages describe what CEP helps the practitioner articulate. The fourth begins when someone delegates work and reviews its results.

| Layer | What the geometry represents |
| --- | --- |
| Pre-linguistic thought | Loose fragments with no explicit relationships |
| Conceptual articulation | Local clusters with named relationships |
| Structured cognition | An inspectable representation with room for assumptions, constraints, and open questions |
| Agentic execution | A delegation console, workers, and output slots |

## Inspect and rebuild

Download [the GLB model](sapiens-layers.glb) and open it in a glTF viewer, or import it in Blender with **File → Import → glTF 2.0**. The four layer groups can be hidden individually in the Outliner. The GLB includes the geometry and materials. The studio lighting, camera, and labels are defined in [the Blender source](build_scene.py).

Run from the repository root with Blender 4.3 or later.

```sh
blender -b -t 8 --python-exit-code 1 --python visualization/build_scene.py
```

The script regenerates the GLB and JPEG next to the source. It uses Blender's bundled Python modules and Cycles, with no external assets or services. The model is static. For the sixth-move practice exercise and its evaluation, see [Skill 001](../skills/cognitive-externalization/SKILL.md).
