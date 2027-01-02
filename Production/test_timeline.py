"""PE-003: exact time, honest losses. Timelines are written here by hand, so nothing needs installing."""
from fractions import Fraction as F
import json
from pathlib import Path
import tempfile
import unittest

import timeline

N24, N30 = 24000 / 1001, 30000 / 1001


def t(v, r):
    return {"OTIO_SCHEMA": "RationalTime.1", "rate": r, "value": v}


def span(a, n, r):
    return {"OTIO_SCHEMA": "TimeRange.1", "start_time": t(a, r), "duration": t(n, r)}


def clip(name, a, n, r=30, file="/m/a.mov", have=(0, 1000), **more):
    return dict({"OTIO_SCHEMA": "Clip.2", "name": name, "source_range": span(a, n, r), "effects": [], "markers": [], "active_media_reference_key": "D",
                 "media_references": {"D": {"OTIO_SCHEMA": "ExternalReference.1", "target_url": "file://" + file, "available_range": span(*have, r)}}}, **more)


def gap(n, r=30):
    return {"OTIO_SCHEMA": "Gap.1", "name": "", "source_range": span(0, n, r)}


def dissolve(a, b, r=30):
    return {"OTIO_SCHEMA": "Transition.1", "name": "mix", "transition_type": "SMPTE_Dissolve", "in_offset": t(a, r), "out_offset": t(b, r)}


def track(*items, kind="Video", **more):
    return dict({"OTIO_SCHEMA": "Track.1", "kind": kind, "name": "", "source_range": None, "effects": [], "children": list(items)}, **more)


class Exact(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.dir, self.n = Path(d.name), 0

    def save(self, *tracks, **more):
        self.n += 1
        p = self.dir / f"{self.n}.otio"
        p.write_text(json.dumps(dict({"OTIO_SCHEMA": "Timeline.1", "name": "t", "global_start_time": None,
                                      "tracks": {"OTIO_SCHEMA": "Stack.1", "children": list(tracks)}}, **more)))
        return p

    def notes(self, *tracks, level="blocked"):
        return [f"{a}: {b}" for k, a, b in timeline.Reader(self.save(*tracks)).notes if k == level]

    def test_pe003a_rates_are_exact(self):
        for written, real in ((24, F(24)), (25.0, F(25)), (30, F(30)), (60, F(60)), (48000, F(48000)), ("24000/1001", F(24000, 1001)),
                              (N24, F(24000, 1001)), (N30, F(30000, 1001))):
            self.assertEqual(timeline.exact_rate(written), (real, 0), written)
        for label, real in ((23.976, F(24000, 1001)), (23.98, F(24000, 1001)), (29.97, F(30000, 1001)), (59.94, F(60000, 1001))):
            got, off = timeline.exact_rate(label)
            self.assertEqual(got, real)
            self.assertGreater(off, 0)  # accepted, and said to be a label
        for bad in (23.9, 29.5, 0, -24, None, True, float("nan"), float("inf"), "23.976", "1/0"):
            with self.assertRaises(ValueError, msg=bad):
                timeline.exact_rate(bad)
        with self.assertRaises(ValueError):
            timeline.build_rate(23.976)

    def test_pe003a_an_hour_at_23976_does_not_drift(self):
        shots = [clip(f"S{i}", 7, 101, N24) for i in range(900)]
        r = timeline.Reader(self.save(track(*shots)))
        self.assertEqual((r.rate, r.notes), (F(24000, 1001), []))
        self.assertEqual([x["at"] for x in r.tracks[0]["items"]], [101 * i for i in range(900)])

    def test_pe003a_one_frame_is_noticed(self):
        for rate in (24, N24, 30, N30, 60):
            a = self.save(track(clip("S1", 0, 50, rate), clip("S2", 10, 50, rate)))
            b = self.save(track(clip("S1", 0, 49, rate), clip("S2", 10, 50, rate)))
            self.assertEqual(timeline.compare(a, a), [])
            self.assertEqual(timeline.compare(a, b), ["Picture length: 100 to 99 frames", "S1: frames 50 to 49", "S2: at 50 to 49"])
        self.assertEqual(timeline.compare(self.save(track(clip("S1", 0, 50, 24))), self.save(track(clip("S1", 0, 50, N24)))), ["Frame rate: 24 to 24000/1001"])

    def test_pe003a_two_uses_of_one_name(self):
        a = self.save(track(clip("S1", 0, 10), clip("S1", 50, 20), clip("S1", 90, 5)))
        b = self.save(track(clip("S1", 50, 20), clip("S1", 90, 5)))
        self.assertEqual(timeline.compare(a, b), ["Picture length: 35 to 25 frames", "S1 was removed", "S1 (use 2): at 10 to 0", "S1 (use 3): at 30 to 20"])
        self.assertIn("S1 (use 3): in 90 to 91", timeline.compare(a, self.save(track(clip("S1", 0, 10), clip("S1", 50, 20), clip("S1", 91, 5)))))

    def test_pe003a_transitions_are_read_not_skipped(self):
        cut = (clip("S1", 0, 50), clip("S2", 10, 50))
        a = self.save(track(cut[0], dissolve(5, 5), cut[1]))
        r = timeline.Reader(a)
        self.assertEqual([x["at"] for x in r.tracks[0]["items"]], [0, 50, 50])  # it takes no time of its own
        self.assertEqual(r.notes, [])
        self.assertEqual(timeline.compare(a, self.save(track(*cut))), ["Transitions changed: 1 to 0"])
        self.assertEqual(timeline.compare(a, self.save(track(cut[0], dissolve(5, 6), cut[1]))), ["Transitions changed"])
        self.assertEqual(len(timeline.parity(a, self.save(track(*cut)))), 1)
        short = self.notes(track(clip("S1", 0, 50, have=(0, 52)), dissolve(5, 5), clip("S2", 2, 50)))
        self.assertEqual(short, ["mix: needs 5 spare frames of S1, which has 2", "mix: needs 5 spare frames of S2, which has 2"])
        self.assertEqual(self.notes(track(dissolve(1, 1), cut[0])), ["mix: a transition that is not between two clips"])

    def test_pe003a_spare_frames_and_gaps(self):
        p = self.save(track(clip("S1", 10, 50, have=(0, 100)), gap(4), clip("S2", 60, 41, have=(0, 100))))
        items = timeline.Reader(p).tracks[0]["items"]
        self.assertEqual([x.get("spare") for x in items], [(10, 40), None, (60, -1)])
        found = timeline.check(p)
        self.assertIn("Gap at frame 50: empty space of 4 frames", found)
        self.assertIn("S2 at frame 54: asks for frames its file does not have", found)

    def test_pe003a_missing_and_strange_media(self):
        real = self.dir / "my take.mov"
        real.write_bytes(b"x")
        self.assertEqual(timeline.check(self.save(track(clip("S1", 0, 5, file=str(real).replace(" ", "%20"))))), [])
        self.assertEqual(timeline.check(self.save(track(clip("S1", 0, 5)))), ["S1 at frame 0: its media is missing"])
        for url in ("https://example.com" + str(real), "file://elsewhere" + str(real), None):
            c = clip("S1", 0, 5)
            c["media_references"]["D"]["target_url"] = url
            self.assertEqual(timeline.check(self.save(track(c))), ["S1 at frame 0: its media is missing"], url)
        c = clip("S1", 0, 5)
        c["media_references"] = {}
        c["media_reference"] = None
        self.assertEqual(timeline.check(self.save(track(c))), ["S1 at frame 0: its media is missing"])

    def test_pe003a_song_trim_at_sound_rate(self):
        v = track(clip("S1", 0, 50, N30))
        def song(a, have=10 ** 7, file="/m/s.wav"):
            return self.save(v, track(clip("Song", a, 80080, 48000, file, (0, have)), kind="Audio"))
        a = song(1000)
        item = timeline.Reader(a).tracks[1]["items"][0]
        self.assertEqual((item["in"], item["frames"]), (F(1000, 48000) * F(30000, 1001), 50))
        for other in (song(1001), song(1000, file="/m/other.wav"), self.save(v, track(gap(1, N30), clip("Song", 1000, 80080, 48000, "/m/s.wav"), kind="Audio"))):
            self.assertTrue(any("SONG CHANGED" in x for x in timeline.compare(a, other)))
        self.assertEqual(timeline.compare(a, song(1000)), [])
        self.assertTrue(any("SONG CHANGED" in x for x in timeline.compare(a, self.save(v))))

    def test_pe003a_nothing_is_flattened_quietly(self):
        warp = {"OTIO_SCHEMA": "LinearTimeWarp.1", "time_scalar": 2.0}
        plain = self.save(track(clip("S1", 0, 50)))
        fast = self.save(track(clip("S1", 0, 50, effects=[warp])))
        self.assertIn("S1: effect LinearTimeWarp x2.0", timeline.check(fast))
        self.assertEqual(timeline.compare(fast, plain), ["S1: effects LinearTimeWarp x2.0 to none"])
        self.assertTrue(timeline.parity(fast, fast))  # unchanged, but still not something we can vouch for
        self.assertEqual(self.notes(track(clip("S1", 0, 50, enabled=False))), ["S1: switched off"])
        self.assertEqual(self.notes(track(clip("S1", 0, 50), source_range=span(0, 9, 30))), ["V1: the track itself is trimmed"])
        self.assertEqual(self.notes(track(clip("S1", 0, 50)), track(kind="Subtitle")), ["S1: Track Subtitle is not a picture or sound track"])
        self.assertEqual(self.notes(track(clip("S1", 0, 50.5))), ["S1: is 101/2 frames long, so it ends between frames"])
        with self.assertRaises(ValueError):
            timeline.Reader(self.save(track(clip("S1", 0, 50), {"OTIO_SCHEMA": "Stack.1", "name": "nest", "children": []})))

    def test_pe003a_rounding_is_reported(self):
        self.assertEqual(self.notes(track(clip("S1", 0, 50, 23.976)), level="mapped")[0][:42], "S1: rate 23.976 read as 24000/1001, off by")
        self.assertEqual(self.notes(track(clip("S1", 0, 49.9999999)), level="mapped"), ["S1: 49.9999999 read as 50"])

    def test_pe003a_layers_and_markers(self):
        m = {"OTIO_SCHEMA": "Marker.2", "name": "OUT", "marked_range": span(27, 1, 30)}
        a = self.save(track(clip("S1", 0, 50, markers=[m])), track(gap(5), clip("S1", 0, 20)))
        self.assertEqual(timeline.compare(a, a), [])
        self.assertIn("S1 on V2: at 5 to 0", timeline.compare(a, self.save(track(clip("S1", 0, 50, markers=[m])), track(clip("S1", 0, 20)))))
        self.assertEqual(timeline.compare(a, self.save(track(clip("S1", 0, 50)), track(gap(5), clip("S1", 0, 20)))), ["S1: markers changed"])
        self.assertIn("V1 S1: at 0 to 50, source 0 to 50, spare 0 before and 950 after", timeline.report(a))

    def test_pe003a_broken_files_stop(self):
        for text in ("{}", "[]", '{"OTIO_SCHEMA": "Clip.1"}'):
            p = self.dir / "bad.otio"
            p.write_text(text)
            with self.assertRaises(ValueError):
                timeline.Reader(p)
        for tracks in ((), (track(),), (track(clip("S1", 0, 0)),), (track(clip("S1", 0, 5, 23.5)),)):
            with self.assertRaises(ValueError):
                timeline.Reader(self.save(*tracks))

    def test_pe003a_shortened_sound_is_heard(self):
        v, long = track(clip("S1", 0, 50)), clip("Song", 0, 50, file="/m/s.wav")
        a = self.save(v, track(long, kind="Audio"), track(clip("Hit", 0, 40), kind="Audio"))
        quiet = self.save(v, track(clip("Song", 0, 10, file="/m/s.wav"), gap(40), kind="Audio"), track(clip("Hit", 0, 40), kind="Audio"))
        self.assertTrue(any("SONG CHANGED" in x for x in timeline.compare(a, quiet)))
        short = self.save(v, track(long, kind="Audio"), track(clip("Hit", 0, 5), kind="Audio"))
        self.assertEqual(timeline.parity(a, short), ["A2 length: 40 to 5 frames", "Sound Hit on A2: frames 40 to 5"])
        b = self.save(track(clip("S1", 0, 30)), track(clip("Song", 0, 30, file="/m/s.wav"), kind="Audio"))
        c = self.save(v, track(long, kind="Audio"))
        self.assertFalse(any("SONG CHANGED" in x for x in timeline.compare(c, b)))  # a shorter cut is not another song

    def test_pe003a_the_song_alarm_rings_only_for_the_song(self):
        def save(pic, *song, name="S1"):
            return self.save(track(clip(name, 0, pic)), track(*song, kind="Audio"))

        def s(a, n, name="Song"):
            return clip(name, a, n, file="/m/s.wav")

        def rings(a, b):
            return any(x.startswith(timeline.SONG) for x in timeline.compare(a, b))
        base = save(50, s(0, 50))
        self.assertTrue(rings(base, save(50, s(0, 10))))  # nothing after frame 10, and no gap to show it
        self.assertEqual(timeline.check(save(50, s(0, 10)))[-1], "The song ends 40 frames before the picture")
        self.assertTrue(rings(base, save(50, s(0, 20), s(21, 30))))  # one frame skipped
        self.assertFalse(rings(base, save(50, s(0, 20), s(20, 30))))  # split, same sound
        deep = [self.save(track(clip("S1", 0, 50)), track(s(0, n), kind="Audio"), track(clip("Street", 0, 50), kind="Audio")) for n in (50, 10)]
        self.assertTrue(rings(*deep))  # street noise running on does not hide it
        self.assertIn("The song ends 40 frames before the picture", timeline.check(deep[1]))
        self.assertFalse(rings(save(60, gap(10), s(0, 50)), save(60, gap(4), gap(6), s(0, 50))))
        self.assertFalse(rings(save(60, s(0, 50), gap(10)), save(60, s(0, 50), gap(12))))
        self.assertFalse(rings(save(50, s(0, 50), name="SONG"), save(40, s(0, 40), name="SONG")))

    def test_pe003a_nothing_slips_past_parity(self):
        v, m = track(clip("S1", 0, 50)), {"OTIO_SCHEMA": "Marker.2", "name": "HIT", "marked_range": span(3, 1, 30)}
        def sound(*items):
            return self.save(v, track(*items, kind="Audio"))
        a = sound(gap(5), clip("Song", 0, 45, markers=[m]))
        self.assertEqual(timeline.parity(a, sound(gap(5), clip("New", 0, 45))), ["Sound Song: renamed to New, markers changed"])
        self.assertEqual(timeline.parity(sound(dict(gap(5), markers=[m]), clip("Song", 0, 45)), sound(gap(5), clip("Song", 0, 45))), ["Silences changed"])
        x = self.save(track(clip("S1", 0, 5), dict(gap(5), metadata={"app": 1}), clip("S2", 0, 5)))
        self.assertIn("Empty spaces changed", timeline.parity(x, self.save(track(clip("S1", 0, 5), gap(5), clip("S2", 0, 5)))))
        two, one = clip("S1", 0, 5), clip("S1", 0, 5)
        two["media_references"]["proxy"] = {"OTIO_SCHEMA": "ExternalReference.1", "target_url": "file:///m/small.mov"}
        self.assertEqual(timeline.parity(self.save(track(two)), self.save(track(one))), ["S1: made or second media changed"])
        blur = [self.save(track(clip("S1", 0, 5, effects=[{"OTIO_SCHEMA": "Effect.1", "effect_name": "Blur", "size": n}]))) for n in (1, 2)]
        self.assertEqual(timeline.compare(*blur), ["S1: effect settings changed"])
        kept = [self.save(track(clip("S1", 0, 5, effects=[{"OTIO_SCHEMA": "Effect.1", "effect_name": "Blur", "metadata": n}]))) for n in ({"app": 1}, {})]
        self.assertEqual(timeline.compare(*kept), ["S1: notes lost or changed from app"])
        noted = clip("S1", 0, 5, markers=[dict(m, metadata={"app": 1})])
        plain = clip("S1", 0, 5, markers=[m])
        self.assertEqual(timeline.compare(self.save(track(plain)), self.save(track(noted))), [])
        self.assertEqual(timeline.compare(self.save(track(noted)), self.save(track(plain))), ["S1: notes lost or changed from app"])

    def test_pe003a_markers_and_notes_everywhere(self):
        def mark(n=1, **more):
            return dict({"OTIO_SCHEMA": "Marker.2", "name": "OUT", "color": "RED", "comment": "", "marked_range": span(27, n, 30)}, **more)

        def save(on_clip=(), on_track=(), on_song=(), on_all=(), notes=None):
            p = self.save(track(clip("S1", 0, 50, markers=list(on_clip), metadata=notes or {}), markers=list(on_track)), track(clip("Song", 0, 50, markers=list(on_song)), kind="Audio"))
            d = json.loads(p.read_text())
            d["tracks"]["markers"] = list(on_all)
            p.write_text(json.dumps(d))
            return p
        bare = save()
        for where in ("on_clip", "on_track", "on_song", "on_all"):
            self.assertEqual(len(timeline.parity(save(**{where: [mark()]}), bare)), 1, where)
        for other in (mark(2), mark(color="BLUE"), mark(comment="x")):
            self.assertEqual(timeline.parity(save([mark()]), save([other])), ["S1: markers changed"])
        noted = save(notes={"Resolve_OTIO": {"a": 1}})
        self.assertEqual(timeline.parity(noted, bare), ["S1: notes lost or changed from Resolve_OTIO"])
        self.assertEqual(timeline.parity(bare, noted), [])
        self.assertIn(("unread", "S1", "notes from Resolve_OTIO"), timeline.Reader(noted).notes)

    def test_pe003a_whole_tracks_and_the_whole_edit(self):
        warp = {"OTIO_SCHEMA": "Effect.1", "effect_name": "Blur"}
        plain = self.save(track(clip("S1", 0, 50)))
        for more in (dict(enabled=False), dict(source_range=span(0, 9, 30)), dict(effects=[warp])):
            self.assertEqual(len(timeline.compare(plain, self.save(track(clip("S1", 0, 50), **more)))), 1, more)
        p = self.save(track(clip("S1", 0, 50)))
        d = json.loads(p.read_text())
        d["tracks"]["effects"] = [warp]
        p.write_text(json.dumps(d))
        self.assertEqual(timeline.compare(plain, p), ["The whole edit: effects none to Effect Blur"])
        self.assertEqual(timeline.compare(plain, self.save(track(clip("S1", 0, 50)), track())), ["Picture tracks: 1 to 2"])
        self.assertEqual(timeline.compare(plain, self.save(track(clip("S1", 0, 50)), track(kind="Subtitle"))), ["Tracks we cannot read changed"])
        self.assertEqual(timeline.compare(plain, self.save(track(clip("S1", 0, 50)), global_start_time=t(86400, 24))), ["Start time: 0 to 3600 seconds"])

    def test_pe003a_impossible_transitions(self):
        one = self.notes(track(clip("S1", 100, 4), dissolve(20, 20), clip("S2", 100, 4)))
        self.assertEqual(one, ["S1: is 4 frames long, but transitions use 20 of it", "S2: is 4 frames long, but transitions use 20 of it"])
        two = self.notes(track(clip("S1", 100, 50), dissolve(6, 6), clip("S2", 100, 10), dissolve(6, 6), clip("S3", 100, 50)))
        self.assertEqual(two, ["S2: is 10 frames long, but transitions use 12 of it"])
        sides = self.notes(track(clip("S1", 100, 50, have=(0, 153)), dissolve(7, 3), clip("S2", 7, 50)))
        self.assertEqual(sides, [])  # 3 spare after the first, 7 before the second: exactly enough
        self.assertEqual(len(self.notes(track(clip("S1", 100, 50, have=(0, 153)), dissolve(3, 7), clip("S2", 7, 50)))), 1)
        v = track(clip("S1", 0, 50))
        pair = clip("A", 100, 25), clip("B", 100, 25)
        x, y = self.save(v, track(pair[0], dissolve(2, 2), pair[1], kind="Audio")), self.save(v, track(*pair, kind="Audio"))
        self.assertEqual(timeline.compare(x, y), ["Sound transitions changed: 1 to 0"])

    def test_pe003a_unknown_length_rate_and_path(self):
        c = clip("S1", 999999, 5)
        del c["media_references"]["D"]["available_range"]
        self.assertEqual(len(self.notes(track(c))), 1)
        made = clip("S1", 0, 5)
        made["media_references"]["D"]["OTIO_SCHEMA"] = "GeneratorReference.1"
        self.assertEqual(self.notes(track(made)), ["S1: media is a GeneratorReference"])
        a, b = self.save(track(clip("S0", 0, 30), clip("S1", 0, 60, 60))), self.save(track(clip("S0", 0, 30), clip("S1", 0, 30)))
        self.assertIn("S1: its frames are counted at 60, the edit at 30", [f"{w}: {x}" for _, w, x in timeline.Reader(a).notes])
        self.assertTrue(timeline.parity(a, b))
        self.assertEqual(timeline.check(self.save(track(clip("S1", 0, 5, file="/usr/../etc/hosts")))), ["S1 at frame 0: unsafe media path"])

    def test_pe003b_one_file_written_two_ways(self):
        f = self.dir / "a #1 100%25.mov"
        f.write_bytes(b"x")
        link = clip("S1", 0, 10)
        link["media_references"]["D"]["target_url"] = f.as_uri()
        plain = clip("S1", 0, 10)
        plain["media_references"]["D"]["target_url"] = str(f)
        a, b = (self.save(track(c), track(dict(c, name="Song"), kind="Audio")) for c in (link, plain))
        self.assertEqual((timeline.parity(a, b), timeline.check(a), timeline.check(b)), ([], [], []))
        for other in ("file://elsewhere" + str(f), "https://example.com/a.mov", "", None):
            plain["media_references"]["D"]["target_url"] = other
            self.assertTrue(any("media is missing" in x for x in timeline.check(self.save(track(plain)))), other)

    def test_pe003b_an_effect_resolve_left_switched_off(self):
        def zoom(on, scale=0.8):
            return {"OTIO_SCHEMA": "Effect.1", "name": "", "effect_name": "Resolve Effect",
                    "metadata": {"Resolve_OTIO": {"Effect Name": "Dynamic Zoom", "Enabled": on, "Parameters": [scale]}}}
        none, off, other, on = (self.save(track(clip("S1", 0, 10, effects=e))) for e in ([], [zoom(False)], [zoom(False, 0.5)], [zoom(True)]))
        self.assertEqual(timeline.parity(none, off), [])  # it changes no picture, so gaining one is no loss
        self.assertIn(("mapped", "S1", "effect Effect Dynamic Zoom is there but switched off"), timeline.Reader(off).notes)
        for back in (none, other):
            self.assertEqual(timeline.parity(off, back), ["S1: a switched-off effect was lost or changed"])
        self.assertIn("returned, S1: effect Effect Dynamic Zoom", timeline.parity(off, on))
        odd = zoom(False)
        odd["metadata"]["Resolve_OTIO"]["Enabled"] = None  # only a plain "off" counts as off
        self.assertTrue(timeline.parity(none, self.save(track(clip("S1", 0, 10, effects=[odd])))))
        warp = dict(zoom(False), OTIO_SCHEMA="LinearTimeWarp.1", time_scalar=2.0)
        self.assertTrue(timeline.parity(none, self.save(track(clip("S1", 0, 10, effects=[warp])))))

    def test_pe003b_a_still_can_be_held(self):
        for name, have, fine in (("a.PNG", (0, 1), True), ("a.png", (0, 5), False), ("a.mov", (0, 1), False)):
            f = self.dir / name
            f.write_bytes(b"x")
            found = timeline.check(self.save(track(clip("S1", 0, 10, file=str(f), have=have))))
            self.assertEqual(found == [], fine, (name, have, found))

    def test_pe003b_a_renamed_clip_is_not_a_lost_clip(self):
        a = self.save(track(clip("S1", 0, 10), clip("S2", 50, 10)))
        b = self.save(track(clip("a.mov", 0, 10), clip("a.mov", 50, 10)))
        self.assertEqual(timeline.parity(a, b), ["S1: renamed to a.mov", "S2: renamed to a.mov"])
        moved = timeline.compare(a, self.save(track(clip("a.mov", 1, 10), clip("S2", 50, 10))))
        self.assertEqual(moved, ["S1 was removed", "a.mov is new"])  # a new name and a new trim is not assumed to be the same clip


if __name__ == "__main__":
    unittest.main()
