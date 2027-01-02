---
name: color-pipeline
description: Keep colour the same from phone to Blender to edit to export, with one conversion and correct tags. Use when renders look washed out or too dark in another app, before a new app joins the chain, or before delivery.
---
# Colour that survives the trip

**Start here:** run `python3.12 Production/connect.py brief color-pipeline` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

| Step | What the file is |
|---|---|
| Phone take | Read its tags first with `checks.py source`. HDR or log is converted once, on purpose |
| Blender render, normal | 16-bit PNG, AgX look already baked in |
| Blender render, for heavy grading | EXR, plain light values, no look |
| Finished shot | ProRes, tagged Rec.709 |
| Phone master | h264, yuv420p, tagged Rec.709 |

1. A picture gets **one** look transform. AgX in Blender and a film look on top is two.
2. Test the chain on this Mac whenever Blender, FFmpeg or Resolve changes:

```sh
$BLENDER -b --factory-startup --disable-autoexec --python-exit-code 1 --python Production/effects/colorflow.py -- --out <new folder>
```

3. `checks.py export <file>` refuses untagged colour.
4. Judge skin on a phone at half brightness, and on the Mac. If they disagree, look at the tags before the grade.

OpenColorIO, OpenEXR, OpenImageIO and OpenVDB come inside Blender. Nothing extra is installed.
Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).

**State:** Blender, OpenColorIO and FFmpeg agree within 0.1% on this Mac. Resolve's side needs one import by hand. A skill is proved only when a shot made with it has passed the [exam](../../../Production/benchmark/exam.json) and IAMAURA has said yes.
