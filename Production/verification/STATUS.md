# What has been tested

Results for the [acceptance matrix](acceptance-matrix.json). The matrix states the tests; this page states what happened. Only made-up fixtures and sanitized numbers appear here. No case is closed by this page: real use and, where named, IAMAURA's decision are still needed.

Run it: `python3.12 Production/run_tests.py` (everything), `--public` (no media drive), `--mutate` (break the code on purpose). Add `--report file.json` for a record with its run ID, commit, versions and every result. GitHub keeps the same records for its own runs for 90 days.

## Top priority

T1 and T2 use made-up files. "Pass" there means the named tests pass and a reviewer who did not build them agreed, except where a note says the last fix came after that review.

| Case | T1, T2 | T3, T4 | Still open |
|---|---|---|---|
| RV-01 | Pass | Not run | Names and run IDs are typed in. Matching records do not prove who typed them |
| RV-02 | Pass | Not run | No real release packet exists yet |
| RV-03 | Pass | Not run | The first real master. One made-up film goes through every real check; the other delivery tests use stand-ins for the export, movie and sound checks |
| AV-01 | Pass | Pass on one delivered pilot, 65 frames | A long real cut |
| AV-02 | Pass, last fix after review | Pass on the same pilot | A real cut with planned black or flashes |
| AV-03 | Pass, last fix after review | Pilot `.mov` sound matches the original sample for sample at 16 bits; `.mp4` is within the limits below | Blocked: a person watching and listening to the whole file |
| CI-01 | Pass on GitHub, except sound and picture | Does not apply | Blocked: GitHub's machine has no FFmpeg, so those tests are skipped and listed there |
| CI-02 | Pass, last fix after review | Push check is on in the main copy | Work done by hand or inside a script is not seen |
| CI-03 | Pass: every deliberate break is noticed | Does not apply | Same FFmpeg limit on GitHub |
| LY-01 | Pass | One real draft lined up with hand marks | A person checking the words |
| LY-02 | Pass | **Fail on the draft as it stands:** of 121 hand marks, 102 lined up and 25 were within two frames; the middle one was 4.6 frames out | The hand marks are themselves approximate |
| LY-03 | Pass, structure only | Not run | A real brief, three real concepts and IAMAURA's choice |

Two reviewers, each in a separate run, tried to break the first version and the first round of fixes. They found faults both times. The last fixes were checked with the reviewers' own probes, but by the builder.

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

- **Sound:** a sound-only file that stops early is not a fault; the report shows how much of the song is left. Quiet additions, such as a tone 13 dB under the song; removed air above 8 kHz; a light limiter or EQ; gaps under about 10 ms in a compressed copy. Very bright, noisy hi-hats can fail a good compressed copy.
- **Picture:** an `.mp4` can hide damage from its own decoder, so a release in that format must be compared with its render. Without that: one wrong frame of the same brightness, a frame dropped before export, sometimes one repeated frame, and flashes longer than a tenth of a second.
- **Words:** repeated lines are flagged when one copy was not heard, not judged. No word carries type until a person checks it.
- **Push check:** private words in an ordinary text file, media turned into letters in small pieces, unusual keys, and whether a typed licence is true.
- **Command guard:** a safety net, not a lock. It cannot see inside scripts, programs or work done by hand.

None of this shows whether a picture is good, whether a word is right, or whether IAMAURA likes it.
