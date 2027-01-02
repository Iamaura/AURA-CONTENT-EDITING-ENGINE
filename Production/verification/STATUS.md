# What has been tested

Results for the [acceptance matrix](acceptance-matrix.json). The matrix states the tests; this page states what happened. Only made-up fixtures and sanitized numbers appear here. No case is closed by this page: real use and, where named, IAMAURA's decision are still needed.

Run it: `python3.12 Production/run_tests.py` (everything), `--public` (no media drive), `--mutate` (break the code on purpose). Add `--report file.json` for a record with its run ID, commit, versions and every result. GitHub keeps the same records for its own runs for 90 days.

## Top priority

T1 (single parts) and T2 (parts working together) use made-up files. "Pass" there means the named tests pass and a reviewer who did not build them agreed, at commit `7d34a66`. Smaller fixes after that are listed below the table.

| Case | T1, T2 | T3, T4 | Still open |
|---|---|---|---|
| RV-01 | Pass | Not run | Names and run IDs are typed in. Matching records do not prove who typed them |
| RV-02 | Pass | Not run | No real release packet exists yet |
| RV-03 | Pass | Not run | The first real master. One made-up film goes through every real check; the other delivery tests use stand-ins for the export, movie and sound checks |
| AV-01 | Pass | Pass on one delivered pilot, 65 frames | A long real cut |
| AV-02 | Pass | Pass on the same pilot | A real cut with planned black or flashes |
| AV-03 | Pass | Pilot `.mov` sound matches the original sample for sample at 16 bits; `.mp4` is within the limits below | Blocked: a person watching and listening to the whole file |
| CI-01 | Pass on GitHub, sound and picture included, with nothing skipped | Does not apply | GitHub uses FFmpeg 6.1 and the Mac 8.1. Effects that need more than plain Python run only on the Mac |
| CI-02 | Pass | Push check is on in the main copy | Work done by hand or inside a script is not seen |
| CI-03 | Pass: every deliberate break noticed on the Mac and on GitHub | Does not apply | Nothing for the listed breaks. New checks need new breaks |
| LY-01 | Pass | One real draft lined up with hand marks | A person checking the words |
| LY-02 | Pass | **Fail on the draft as it stands:** of 121 hand marks, 102 lined up and 25 were within two frames; the middle one was 4.6 frames out | The hand marks are themselves approximate |
| LY-03 | Pass, structure only | Not run | A real brief, three real concepts and IAMAURA's choice |

Two reviewers, each in separate runs, tried to break the work three times. They found serious faults in the first two rounds and small ones in the third. After the third round the builder fixed these, and no reviewer has looked at them again. Re-run with a reviewer's own probes: unknown folders and lists in the command guard, and everyday commands blocked by mistake. Checked only with new tests by the builder: an out-of-date memory of what GitHub holds, and false repeats in handheld shots.

## Declared limits for sound and picture

| What | Limit |
|---|---|
| Exact copy | Every sample the same, at 24 bits when either file has them |
| Sound early or late | Half a frame |
| Sliding over the length | 5 ms |
| Likeness, each half second, each side | 0.93 |
| What is left after subtracting the original, each half second | -12 dB |
| Clicks and tiny gaps, each 10 ms | -6 dB; -1 dB in a compressed copy, because compression smears drum hits |
| Level | 0.85 to 1.18 |
| Light or colour damage, when the render is given | 10 of 219 in any small square |
| One planned exception | The exact moment, under half the film; or a range of up to 90 frames. Always with a reason and a name |

More than two sound channels is refused, not guessed. A change of limit needs a reason and a new run.

## What gets through

- **Sound:** a sound-only file that stops early is not a fault; the report shows how much of the song is left. Quiet additions, such as a tone 13 dB under the song; removed air above 8 kHz; a light limiter or EQ; in a compressed copy, gaps up to about 30 ms and softer clicks (the uncompressed render catches gaps from 10 ms, so a release checks that first). Very bright, noisy hi-hats can fail a good compressed copy.
- **Picture:** a handheld shot that almost stops can be reported as a repeated frame unless it is compared with its render. Even then, specks under about 12 pixels on a 1080-wide picture and mild tints pass. An `.mp4` can hide damage from its own decoder, so a release in that format must be compared with its render. Without that: one wrong frame of the same brightness, a frame dropped before export, sometimes one repeated frame, and flashes longer than a tenth of a second.
- **Words:** repeated lines are flagged when one copy was not heard, not judged. No word carries type until a person checks it.
- **Push check:** private words in an ordinary text file, media turned into letters in small pieces, unusual keys and some passwords without quotes, and whether a typed licence is true.
- **Command guard:** a safety net, not a lock. It cannot see inside scripts, programs or work done by hand. When it cannot work out what would be removed, it stops and asks, which sometimes blocks harmless cleanup.

None of this shows whether a picture is good, whether a word is right, or whether IAMAURA likes it.
