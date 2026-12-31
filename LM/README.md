# LM trajectory

[Timeline](timeline.md) · [Events](trajectory.jsonl) · [Run metadata](run.json) · [Snapshots](images/) · [Model files](../README.md)

On 31 December 2026, the main thread built the head, assembled the scene, and prepared the viewer. Three parallel threads worked on clothing, limbs, and hair. The limbs thread returned for a second turn to check the GLB export. The recording runs from 01:18:15 to 01:41:15 UTC.

| Thread | Events | Commands | Images | Focus |
| --- | ---: | ---: | ---: | --- |
| main | 123 | 80 | 14 | Face fitting, assembly, rendering, viewer, packaging |
| uniform | 43 | 29 | 3 | Collar, scarf, pullover, pleated skirt |
| legs | 50 | 35 | 3 | Hands, legs, stockings, shoes, GLB validation |
| hair | 36 | 25 | 4 | Hair volumes, strands, scalp attachment, hairpins |
| **Total** | **252** | **169** | **24** | |

## Read the events

Each line of [trajectory.jsonl](trajectory.jsonl) contains one completed project event. Lines are sorted by UTC completion time. Commands can overlap. Use `actor` and the one-based `sequence` to follow a single thread. The `turn_id` maps to [run.json](run.json), where turn times are Unix seconds.

- `UserMessage` and `AgentMessage` preserve the task and the 14 progress or completion messages in their original language.
- `CommandExecution` records the argument vector, working directory, output, and exit code. Five commands exited with a nonzero status. The original recorder truncated two outputs at main events 17 and 19. Both events link to the [complete asset inventory](work/base_info.json).
- `ImageView` preserves the file name at the time of viewing and the exact image returned at that step. The `snapshot` path is relative to the repository root. Each record includes pixel dimensions and a SHA-256 digest. Repeated file names can point to different versions.
- `SubAgentActivity` records 44 coordination events, including the target thread and activity type.

The export covers the modeling work only. It excludes runtime internals, unrelated machine information, and publication activity. Local paths and account names use `$PROJECT`, `$HOME`, and `$USER`. Ten command outputs contain marked omissions. The recorded paths describe the original workspace, where `月影/` held the deliverables and `work/` held build files. The repository opens at the deliverable folder. The published Blender file uses a relative default save directory.

## Rebuild the scene

The [work folder](work/) contains the scene scripts, fitted mesh data, and selected checks from the run. Use a scratch copy of this folder. The historical commands in the event log include file writes, downloads, and environment-specific paths.

1. Copy `LM/work/` into an empty directory so that it contains `work/build.py`.
2. Extract [Human Base Meshes 1.4.1](https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip) there. The required file is `work/human-base-meshes-bundle-v1.4.1/human_base_meshes_bundle.blend`.
3. From the directory containing `work/`, run the following with Blender 5.2.3 LTS on the command path.

```sh
SAVE="$PWD/rebuilt.blend" blender -b --factory-startup --offline-mode --disable-autoexec \
  --python-exit-code 1 --python work/build.py
EVAL="$PWD/reopened.json" blender -b --factory-startup --offline-mode --disable-autoexec \
  rebuilt.blend --python-exit-code 1 --python work/export.py
```

The rebuild uses the saved fit. On the original Blender version, the reopened scene matched [the recorded checks](../核对/重开记录.json), including all 99 mesh hashes and the hair data. Some auxiliary fitting and viewer scripts depend on the original workspace, local tools, and intermediate files. Temporary renders, installed packages, and intermediate Blender scenes are excluded.

## Verify the download

From the repository root, run `python3 LM/verify.py`. It checks [the SHA-256 manifest](project.sha256), recorded event counts, ordering, branch references, image snapshots, and the GLB digest. The manifest covers all published files except itself. The verifier uses only the Python standard library.
