---
name: source
description: Find and download free, rights-clear production assets into the AURA library - 3D models, textures, surface damage, lighting environments, engravings, archive film and fonts. Use when IAMAURA types /source, asks for an asset, texture, prop, place, font or overlay, or when a shot needs something the library does not have.
---
# Source an asset

**Start here:** run `python3.12 Production/connect.py brief source` from the engine folder. It shows the research, references, tools, owned assets and past lessons for this job. Read the parts it names before you begin.

Run from the engine folder (`AURA-CONTENT-EDITING-ENGINE`). `$ARGUMENTS` is what to look for, or an effect id.

1. Confirm the drive: `python3 Production/workspace.py storage`. If it is not connected, stop and say so.
2. If the request names an effect, run `python3 Production/source.py effect <id>`. It shows the recipe and what is missing. Add `--get` to fetch the missing pieces.
3. Otherwise run `python3 Production/source.py find "<two or three plain words>"`. `HAVE` means we own it: use that first. Libraries tag things literally, so try synonyms (wet, asphalt, puddle) before saying nothing exists.
4. Pick for the shot, not the thumbnail: right scale, light and wear. Open the preview or source page before choosing between close options.
5. `python3 Production/source.py get <provider:id> --for <project>:<shot> --effect <id>`. Use `--res 4k` for lighting environments and anything filling the frame, `2k` for the rest.
6. Look at the downloaded file itself. Then tell IAMAURA what it is, where it sits and which shot it serves.

Rules
- `smithsonian:` items are museum scans. The download stops unless the museum's own record says CC0.
- `CHECK` items (Openverse, archive film) are labelled free by whoever uploaded them. Open the source page, and check people, logos and artwork before using one in a video.
- Never take files from music videos, stock previews or sites that need an account, key or payment. Say what is missing and offer to build it.
- Never run, install or open scripts from a download. Open downloaded `.blend` files with `--disable-autoexec`.
- Fonts download to the library only. Installing one on the Mac is IAMAURA's choice.
- Nothing downloaded goes into Git.

Starting values, a worked example, usual faults and the pass mark: [depth.md](depth.md).
