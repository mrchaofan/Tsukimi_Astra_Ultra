# Tsukimi · Astra Ultra

Tsukimi (月影) is a ghost whose head faces backward. From the front, you see her face, the crescent on the back of her collar, and the heels of her shoes. Turn the model sideways to see the red scarf and toes point away from her face.

![Front, side and rear views of Tsukimi](月影_三视图.jpg)

[Download the project](https://github.com/mrchaofan/Tsukimi_Astra_Ultra/archive/refs/heads/main.zip) · [Modeling timeline](LM/timeline.md) · [中文说明](说明.md)

## View or edit

Extract the ZIP and open [index.html](index.html) in a browser with WebGL enabled. Drag to orbit and scroll to zoom. Select **侧面** for the side view or **参考对照** to compare the artwork, clay model, and final render. The viewer runs offline.

| File | Contents |
| --- | --- |
| [月影.blend](月影.blend) | Editable Blender 5.2.3 LTS scene with lights, cameras, and 12,092 hair strands |
| [月影.glb](月影.glb) | Portable model with 99 meshes, 32 materials, vertex colors, and mesh hair |
| [Renders](渲染/) | Nine views, including portraits and close-ups |
| [Reference](核对/来源/参考图.png) · [Comparison](核对/对比图.png) | Original two-view design and comparisons from five camera positions |
| [Modeling notes](核对/制作记录.md) · [GLB checks](核对/GLB.json) | Fitting decisions, geometry checks, and export validation |

The model is static and has no animation rig. The back of the hair and other hidden surfaces were inferred from the original views. The head and hands use the CC0 [Blender Studio Human Base Meshes 1.4.1](https://download.blender.org/demo/asset-bundles/human-base-meshes/) as a starting point. Auxiliary head views made with GPT Image helped guide the fit.

## Follow the modeling run

The [LM archive](LM/) follows the GPT-6.3 Astra run at Ultra effort. It includes the original Chinese task, progress messages, command results, and 24 visual checkpoints across four threads. The [timeline](LM/timeline.md) links directly to the images the agents saw as they refined the model.

Run `python3 LM/verify.py` from the extracted folder to check the files and event data. See [scene reconstruction](LM/README.md#rebuild-the-scene) for the Blender inputs and instructions.
