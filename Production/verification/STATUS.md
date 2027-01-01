# What has been tested

Results for the [acceptance matrix](acceptance-matrix.json). The matrix states the tests; this page states what happened. Only made-up fixtures and sanitized numbers appear here. No case is closed by this page: independent review and, where named, real use and IAMAURA's decision are still needed.

Run it: `python3.12 Production/run_tests.py` (everything), `--public` (no media drive), `--mutate` (break the code on purpose). Each run can write a record with its run ID, commit, versions and every result: `--report file.json`. GitHub keeps the same records for its own runs.

## Top priority

| Case | Made-up tests (T1, T2) | Real use (T3, T4) | Still open |
|---|---|---|---|
| RV-01 | Ran | Not run | Names and run IDs are typed in. Matching records do not prove who typed them |
| RV-02 | Ran | Not run | No real release packet exists yet |
| RV-03 | Ran | Not run | The first real master delivery |
| AV-01 | Ran | One delivered pilot, 65 frames, ran clean | A long real cut |
| AV-02 | Ran | Same pilot, ran clean | A real cut with planned black or flashes |
| AV-03 | Ran | Pilot `.mov` sound is sample-exact; `.mp4` is within the declared limits | A person watching and listening to the whole file |
| CI-01 | See the latest GitHub run | Does not apply | Sound and picture tests need FFmpeg on GitHub's machine |
| CI-02 | Ran | Push check is on in the main copy | Work done by hand or hidden inside another script is not seen |
| CI-03 | Ran: every deliberate break must be noticed | Does not apply | Same FFmpeg limit on GitHub |
| LY-01 | Ran | One real draft lined up with hand marks | A person checking the words |
| LY-02 | Ran | **Fails on the draft as it stands:** of 121 hand marks, 102 lined up and 25 were within two frames; the middle one was 4.6 frames out | The hand marks are themselves approximate |
| LY-03 | Ran | Not run | A real brief, three real concepts and IAMAURA's choice |

## Declared limits for sound and picture

| What | Limit | Why |
|---|---|---|
| Exact copy | Every sample the same | Used for masters with untouched sound |
| Sound early or late | Half a frame | Below what lip sync shows |
| Sliding over the length | 5 ms | A 0.04% speed error over 26 seconds is caught |
| Likeness, each half second, each side | 0.93 | AAC at 192 and 256 kb/s stays above it in the fixtures |
| What is left after subtracting the original | -12 dB | The pilot `.mp4` measures about -23 dB |
| Level | 0.85 to 1.18 | About 1.4 dB |
| One planned exception | At most 90 frames, with a reason and a name | So no exception covers a whole video |

More than two sound channels is refused, not guessed. A change of limit needs a reason and a new run.

What these do not show: whether a picture is good, whether a word is right, or whether IAMAURA likes it.
