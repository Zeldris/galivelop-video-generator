"""El sonido del motor de vídeo (GVV-15, GVV-5): guion `sound.json`, mezcla determinista y sus comprobaciones."""

import json
import subprocess
import unittest

import test_video_skill as base
from media_tools import requires

SOUND = (base.SCRIPTS / "sound.mjs").as_uri()
CUTS = {"uno": 1, "dos": 2.5, "fin": 4}
TONE = "0.1*sin(2*PI*330*t)"
# A 120 pulsos por minuto, las marcas de CUTS caen en un pulso (cada 0,5 s).
PULSE = {"bpm": 120, "first": 0, "hits": ["uno", "dos"]}
BRIEF = """# Music for pieza

- **Length:** 4 s exactly, the tail of the last note included.
- **Character:** not given
- **Format:** WAV, stereo, 48 kHz, 24-bit, no limiter, peak at -1 dBTP or less. Its volume is set in the edit.
- **Marks fingerprint:** `FINGERPRINT`. Return it with the file: it goes in `musicMarks` of `video/sound.json`.

## Marks

Each change falls on its second, +-0.2 s.

| Second | Mark | What sounds |
|---|---|---|
| 1 | uno | entra |

## Silences

The last note dies away by itself; no cut. Any other gap of 0.5 s or more is rejected.

None: it sounds from the first second to the last.

## Voice

No voice recorded yet.
"""


def hit(at, level=0.6):
    """Un golpe en el segundo `at`, que se apaga deprisa."""
    return f"{level}*sin(2*PI*180*t)*gte(t,{at})*exp(-20*max(0,t-{at}))"


class Case(base.Case):
    def node(self, body, *args):
        """Corre `body` con `s` = sound.mjs y `a` = los argumentos; devuelve lo que retorna o `{"error": …}`."""
        code = ("const s=await import(process.argv[1]);const a=JSON.parse(process.argv[2]);let r;"
                f"try{{r=await (async()=>{{{body}}})()}}catch(e){{r={{error:e.message}}}}console.log(JSON.stringify(r??null))")
        done = subprocess.run([base.NODE, "--input-type=module", "-e", code, SOUND, json.dumps(args)], capture_output=True,
                              text=True, timeout=120)
        self.assertEqual(done.returncode, 0, done.stderr)
        return json.loads(done.stdout)

    def parse(self, sound, cuts=CUTS):
        text = sound if isinstance(sound, str) else json.dumps(sound)
        return self.node("return s.parseSound(a[0],a[1],4)", text, cuts)

    def tone(self, name, expr=TONE, seconds=4.0):
        path = self.piece / "video" / name
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc='{expr}|{expr}':s=48000:d={seconds}",
                        str(path)], check=True, timeout=60)
        return path

    def sound(self, **fields):
        (self.piece / "video" / "sound.json").write_text(json.dumps(fields), encoding="utf-8")

    def prepare(self):
        return self.node("return s.prepare(a[0],4,a[1])", str(self.piece), CUTS)

    def mount(self, expr, env=None):
        """Monta 4 s de `expr` como música sobre una imagen lisa; devuelve el texto de `mount` o `{"error": …}`."""
        picture, music = self.tmp / "picture.mp4", self.tone("music.wav", expr)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=s=64x64:r=30:d=4", str(picture)],
                       check=True, timeout=60)
        return self.node("const m={file:a[0],gain:0};if(a[4])m.env=s.envelope(a[4],12);"
                         "return s.mount({duration:4,music:m},a[1],a[2],a[3])",
                         str(music), str(picture), str(self.tmp / "film.mp4"), str(self.tmp), env)


@requires("" if base.NODE else "no hay node")
class Pure(Case):
    def test_marks_become_seconds_in_order(self):
        got = self.parse({"cues": {"dos": "b", "uno": "a"}, "silences": [{"from": "dos", "to": 3}]})
        self.assertEqual([c["at"] for c in got["cues"]], [1, 2.5])
        self.assertEqual((got["silences"], got["margin"], got["silent"]), ([[2.5, 3]], 18, False))

    def test_a_wrong_sound_json_says_why(self):
        cases = ((("{",), "sound.json is not valid JSON"),
                 (({"cues": {"tres": "x"}},), '"tres" is not a mark of cuts.js; there are uno, dos, fin'),
                 (({"silences": [{"from": "nada", "to": 2}]},), '"nada" is not a mark of cuts.js'),
                 (({"cues": {"uno": "x"}}, None), '"uno" needs video/cuts.js'),
                 (({"cues": {"uno": "x"}}, {"uno": 9}), 'mark "uno" is 9; it must be a second from 0 to 4'),
                 (({"silences": [{"from": "dos", "to": "uno"}]},), "silence 1 ends (1) before it starts (2.5)"),
                 (({"silences": [[1, 2]]},), 'silence 1 must be { "from", "to" }'),
                 (({"margin": 3},), '"margin" is 3; it must be a number of LU from 6 to 40'),
                 (({"silence": []},), '"silence" is not a field'))
        for args, needle in cases:
            with self.subTest(needle):
                self.assertIn(needle, self.parse(*args).get("error", ""))

    def test_the_fingerprint_follows_the_times_and_nothing_else(self):
        def mark(sound, cuts=CUTS, duration=4):
            return self.node("return s.fingerprint(a[2],s.parseSound(JSON.stringify(a[0]),a[1],a[2]))", sound, cuts, duration)
        sound = {"cues": {"uno": "a"}, "silences": [{"from": "dos", "to": "fin"}]}
        first = mark(sound)
        self.assertRegex(first, "^[0-9a-f]{8}$")
        self.assertEqual(mark({**sound, "cues": {"uno": "otro texto"}, "character": "x", "margin": 12, "musicMarks": first}), first)
        self.assertEqual(mark(sound, {**CUTS, "ajena": 3}), first)
        for name, args in (("cue", (sound, {**CUTS, "uno": 1.1})), ("silence", (sound, {**CUTS, "dos": 2.6})), ("length", (sound, CUTS, 5))):
            with self.subTest(name):
                self.assertNotEqual(mark(*args), first)

    def test_speech_joins_short_pauses(self):
        got = self.node("return s.speech([[0,1],[3,4],[6,8],[9.5,12]],12)")
        self.assertEqual(got, [[1, 6], [8, 9.5]])
        self.assertEqual(self.node("return s.speech([[0,5]],5)"), [])

    def test_the_music_is_down_when_the_voice_starts_and_waits_to_come_back(self):
        got = self.node("const e=s.envelope([[2,4],[8,9]],12);const {min,pow}=Math,clip=(x,l,h)=>min(h,Math.max(l,x));"
                        "const f=new Function('t','min','pow','clip','return '+e);"
                        "return a[0].map((t)=>Math.round(-200*Math.log10(f(t,min,pow,clip)))/10)", [0, 1.7, 1.85, 2, 4.5, 4.75, 5, 6, 8.5])
        self.assertEqual(got, [0, 0, 6, 12, 12, 6, 0, 0, 12])

    def test_a_silence_has_to_fit_inside_the_declared_ones(self):
        got = self.node("return s.undeclared(a[0],a[1])", [[1.8, 3.2], [1.5, 3], [2, 4.1], [6, 7]], [[2, 3], [3, 4]])
        self.assertEqual(got, [[1.5, 3], [6, 7]])

    def test_the_brief_has_what_the_generator_needs(self):
        got = self.node("const p=s.parseSound(JSON.stringify(a[0]),a[1],4);return [s.brief('pieza',4,p,[[0.5,2]]),s.fingerprint(4,p)]",
                        {"character": "vals lento", "cues": {"uno": "entra | el arpegio"}, "silences": [{"from": "dos", "to": 3}]}, CUTS)
        for needle in ("# Music for pieza", "**Length:** 4 s", "vals lento", "WAV, stereo, 48 kHz", f"`{got[1]}`",
                       "| 1 | uno | entra \\| el arpegio |", "- 2.5-3 s", "- 0.5-2 s: no leading melody"):
            with self.subTest(needle):
                self.assertIn(needle, got[0])


    def test_a_wrong_pulse_says_why(self):
        def pulse(**change):
            return {"pulse": {**PULSE, **change}}
        cases = (({"pulse": None}, 'must be { "bpm", "first", "hits" }'),
                 ({"pulse": [100, 0]}, 'must be { "bpm", "first", "hits" }'),
                 (pulse(beat=1), '"beat" is not a field of "pulse"; there are bpm, first, hits'),
                 (pulse(bpm="100"), '"pulse.bpm" is 100; it must be a number of beats per minute from 40 to 240'),
                 (pulse(bpm=39), '"pulse.bpm" is 39'),
                 (pulse(bpm=241), '"pulse.bpm" is 241'),
                 ('{"pulse":{"bpm":1e999,"first":0,"hits":["uno"]}}', '"pulse.bpm" is Infinity'),
                 ({"pulse": {"bpm": 120, "hits": ["uno"]}}, '"pulse.first" is undefined; it must be a second from 0 to 4'),
                 (pulse(first=-0.5), '"pulse.first" is -0.5'),
                 (pulse(first=4.5), '"pulse.first" is 4.5'),
                 ({"pulse": {"bpm": 120, "first": 0}}, '"pulse.hits" must be a list of marks of cuts.js, at least one'),
                 (pulse(hits=[]), '"pulse.hits" must be a list'),
                 (pulse(hits="uno"), '"pulse.hits" must be a list'),
                 (pulse(hits=[1]), '"pulse.hits" must be a list'),
                 (pulse(hits=["uno", "uno"]), '"pulse.hits" repeats "uno"'),
                 (pulse(hits=["nada"]), '"nada" is not a mark of cuts.js'),
                 ({"silent": True, **pulse()}, '"pulse" asks for music and "silent" is true'))
        for sound, needle in cases:
            with self.subTest(needle):
                self.assertIn(needle, self.parse(sound).get("error", ""))
        self.assertIn('"uno" needs video/cuts.js', self.parse(pulse(), None).get("error", ""))

    def test_each_hit_falls_on_a_beat_within_a_frame(self):
        def parse(at, first=0, bpm=100):
            return self.parse({"pulse": {"bpm": bpm, "first": first, "hits": ["a"]}}, {"a": at})
        # Un pulso, 0,6 s. Un fotograma justo (1/30) vale por los dos lados, también con el error de coma flotante.
        for name, at, first in (("exact", 2.4, 0), ("late", 2.4 + 1 / 30, 0), ("early", 2.4 - 1 / 30, 0), ("zero", 0, 0),
                                ("offset", 1.1, 0.5), ("before the first", 0.5 - 1 / 30, 0.5), ("float", 1.8, 0)):
            with self.subTest(name):
                self.assertNotIn("error", parse(at, first))
        for at, first, needle in ((2.45, 0, 'hit "a" is at 2.45 s, off the pulse: the nearest beat is at 2.4 s'),
                                  (2.36, 0, "the nearest beat is at 2.4 s"),
                                  (0.2, 1.4, 'is at 0.2 s, off the pulse: the nearest beat is at 1.4 s')):
            with self.subTest(needle):
                self.assertIn(needle, parse(at, first).get("error", ""))

    def test_the_pulse_is_part_of_the_fingerprint(self):
        def mark(pulse, at=2.4):
            sound = {"cues": {"uno": "a"}, **({"pulse": pulse} if pulse else {})}
            return self.node("return s.fingerprint(4,s.parseSound(JSON.stringify(a[0]),a[1],4))", sound, {"uno": 1, "x": at, "y": 1.2})
        # Sin pulso, la huella de siempre: las peticiones ya enviadas la llevan.
        self.assertEqual(mark(None), "fc99c6b3")
        pulse = {"bpm": 100, "first": 0, "hits": ["x"]}
        first = mark(pulse)
        self.assertNotEqual(first, mark(None))
        for name, other in (("bpm", mark({**pulse, "bpm": 50})), ("first", mark({**pulse, "first": 0.6})),
                            ("a hit", mark(pulse, 3))):
            with self.subTest(name):
                self.assertNotEqual(other, first)
        both = {**pulse, "hits": ["x", "y"]}
        self.assertEqual(mark(both), mark({**both, "hits": ["y", "x"]}))

    def test_the_brief_gives_one_second_for_each_hit(self):
        # A 97 pulsos, el octavo cae en 4,95 y la marca, a menos de un fotograma, en 4,98.
        e = 60 / 97 * 8 + 0.03
        got = self.node("return s.brief('pieza',18,s.parseSound(JSON.stringify(a[0]),a[1],18))",
                        {"cues": {"e": "golpe"}, "silences": [{"from": "m", "to": "e"}, {"from": "e", "to": 6}],
                         "pulse": {"bpm": 97, "first": 0, "hits": ["e"]}}, {"m": 3, "e": e})
        for needle in ("| 4.95 | e | golpe |", "| 4.95 | e |\n\nDeliver", "- 3-4.95 s\n- 4.95-6 s\n"):
            with self.subTest(needle):
                self.assertIn(needle, got)
        self.assertNotIn("4.98", got)

    def test_the_brief_without_a_pulse_has_not_changed(self):
        got = self.node("const p=s.parseSound(JSON.stringify(a[0]),a[1],4);return [s.brief('pieza',4,p),s.fingerprint(4,p)]",
                        {"cues": {"uno": "entra"}}, CUTS)
        self.assertEqual(got[0], BRIEF.replace("FINGERPRINT", got[1]))

    def test_the_brief_asks_for_the_pulse(self):
        got = self.node("return s.brief('pieza',4,s.parseSound(JSON.stringify(a[0]),a[1],4))",
                        {"pulse": {"bpm": 90, "first": 0.5, "hits": ["dos", "uno"]}}, {"uno": 1.18, "dos": 2.5})
        for needle in ("Each change falls on its second, +-0.2 s; a hit of the pulse, on its beat, +-0.03 s.",
                       "## Pulse\n\n90 beats per minute, steady; the first beat at second 0.5.",
                       "| Second | Hit |\n|---|---|\n| 1.17 | uno |\n| 2.5 | dos |\n",
                       "Deliver with the file its beats per minute and the second of its first beat.\n\n## Silences"):
            with self.subTest(needle):
                self.assertIn(needle, got)


@requires("no hay node" if not base.NODE else base.NO_FFMPEG)
class Attacks(Case):
    CUTS = {"cero": 0, "uno": 1, "dos": 2.5, "cola": 3.5}

    def warned(self, expr, hits=("dos",), **track):
        """Las marcas de `hits` sin ataque en la música `expr`."""
        if expr is not None:
            self.tone("music.wav", expr)
        self.sound(pulse={**PULSE, "hits": list(hits)}, **track)
        got = self.node("return s.prepare(a[0],4,a[1])", str(self.piece), self.CUTS)
        self.assertNotIn("error", got)
        self.assertNotIn("attack", "".join(got["issues"]))
        return [w.split('"')[1] for w in got["warnings"] if "has no attack" in w]

    def test_a_clear_hit_on_a_quiet_bed_is_found(self):
        for name, at in (("on time", 2.5), ("a bit late", 2.57), ("a bit early", 2.43)):
            with self.subTest(name):
                self.assertEqual(self.warned(f"{TONE}+{hit(at)}"), [])

    def test_a_hit_off_its_second_is_warned(self):
        for at in (2.62, 2.7, 2.3):
            with self.subTest(at):
                self.assertEqual(self.warned(f"{TONE}+{hit(at)}"), ["dos"])

    def test_no_attack_is_warned_and_says_where(self):
        self.tone("music.wav")
        self.sound(pulse={**PULSE, "hits": ["dos"]})
        got = self.node("return s.prepare(a[0],4,a[1])", str(self.piece), self.CUTS)
        self.assertEqual(got["issues"], [])
        self.assertIn('music.wav has no attack within 0.08 s of hit "dos" (2.5 s): listen to it there', got["warnings"])
        for name, expr in (("low drone", "0.2*sin(2*PI*40*t)"), ("noise", "0.1*(random(0)*2-1)"),
                           ("swell", "0.1*sin(2*PI*330*t)*(1+t)"), ("small bump", f"{TONE}*(1+0.4*gte(t,2.5))")):
            with self.subTest(name):
                self.assertEqual(self.warned(expr), ["dos"])

    def test_a_hit_at_the_start_and_after_a_silence(self):
        self.assertEqual(self.warned(TONE, ["cero"]), [])
        self.assertEqual(self.warned(f"{TONE}*(lt(t,1.5)+gte(t,2.5))", silences=[{"from": 1.5, "to": "dos"}]), [])

    def test_a_slow_rise_is_no_attack(self):
        silence = [{"from": "uno", "to": "dos"}]
        for length in (0.5, 1, 2):
            with self.subTest("after a silence", length=length):
                self.assertEqual(self.warned(f"{TONE}*(lt(t,1)+gte(t,2.5)*clip((t-2.5)/{length},0,1))", silences=silence), ["dos"])
            with self.subTest("at the start", length=length):
                self.assertEqual(self.warned(f"{TONE}*clip(t/{length},0,1)", ["cero"]), ["cero"])

    def test_a_sharp_attack_is_found_wherever_it_is(self):
        gap = f"{TONE}*lt(t,1)"
        short = "0.6*sin(2*PI*180*t)*gte(t,2.5)*exp(-60*max(0,t-2.5))"
        soft = f"{TONE}*gte(t,2.5)*clip((t-2.5)/0.03,0,1)"
        for name, expr, marks in (("hit after a silence", f"{gap}+{hit(2.5)}", ["dos"]), ("soft attack", soft, ["dos"]),
                                  ("short hit", f"{TONE}+{short}", ["dos"]), ("short hit alone", short, ["dos"]),
                                  ("hit at the start", hit(0), ["cero"]), ("note at the start", TONE, ["cero"])):
            with self.subTest(name):
                self.assertEqual(self.warned(expr, marks), [])
        self.tone("music.wav", f"{TONE}+{hit(3.5)}", seconds=3.55)
        self.assertEqual(self.warned(None, ["cola"]), [])

    def test_each_hit_is_measured(self):
        self.assertEqual(self.warned(f"{TONE}+{hit(1)}", ["uno", "dos"]), ["dos"])

    def test_the_end_of_a_short_file_is_no_attack(self):
        self.tone("music.wav", f"{TONE}+{hit(1)}", seconds=2)
        self.assertEqual(self.warned(None, ["uno", "dos"]), ["dos"])

    def test_other_rates_and_mono(self):
        path = self.piece / "video" / "music.wav"
        for rate, expr in ((22050, f"{TONE}+{hit(2.5)}"), (96000, f"{TONE}+{hit(2.5)}|{TONE}+{hit(2.5)}")):
            with self.subTest(rate):
                subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", f"aevalsrc='{expr}':s={rate}:d=4",
                                str(path)], check=True, timeout=60)
                self.assertEqual(self.warned(None, ["uno", "dos"]), ["uno"])

    def test_without_music_nothing_is_measured(self):
        self.assertEqual(self.warned(None), [])
        self.tone("voice.wav", "0.2*sin(2*PI*220*t)*between(t,1,2)")
        self.assertEqual(self.warned(None), [])


@requires("no hay node" if not base.NODE else base.NO_FFMPEG)
class Tracks(Case):
    def issues(self):
        got = self.prepare()
        self.assertNotIn("error", got)
        return "\n".join(got["issues"]), "\n".join(got["warnings"])

    def test_music_that_does_not_cover_the_video(self):
        self.tone("music.wav", seconds=2.5)
        self.sound()
        self.assertEqual(self.issues()[0], "music.wav lasts 2.5 s and the video 4 s: it does not cover 2.5-4 s")
        self.sound(silences=[{"from": "dos", "to": "fin"}])
        self.assertEqual(self.issues()[0], "")

    def test_an_undeclared_silence(self):
        self.tone("music.wav", f"{TONE}*(lt(t,1)+gt(t,2.5))")
        self.assertRegex(self.issues()[0], r"^undeclared silence at 1-2\.5 s: [^\n]*$")
        self.sound(silences=[{"from": "uno", "to": "dos"}])
        self.assertEqual(self.issues()[0], "")

    def test_a_score_is_rejected_whatever_else_there_is(self):
        # Si se ejecutara, el error sería el suyo.
        (self.piece / "video" / "score.mjs").write_text("throw new Error('score used')", encoding="utf-8")
        needles = ("video/score.mjs: music by code was removed", "delete that file", "`video.mjs brief <piece>`")
        for name in ("alone", "with music", "silent"):
            with self.subTest(name):
                if name == "with music":
                    self.tone("music.wav")
                if name == "silent":
                    (self.piece / "video" / "music.wav").unlink()
                    self.sound(silent=True)
                got = self.issues()[0]
                for needle in needles:
                    self.assertIn(needle, got)
        self.sound(cues={"uno": "x"})
        got = self.node("return s.request(a[0],'pieza',4,a[1])", str(self.piece), CUTS)
        self.assertIn(needles[0], got.get("error", ""))

    def test_music_made_for_other_marks(self):
        self.tone("music.wav")
        self.sound(cues={"uno": "x"})
        issues, warnings = self.issues()
        self.assertEqual(issues, "")
        self.assertIn("nobody knows which marks music.wav was made for", warnings)
        now = self.node("return s.fingerprint(4,s.parseSound(JSON.stringify(a[0]),a[1],4))", {"cues": {"uno": "x"}}, CUTS)
        self.sound(cues={"uno": "x"}, musicMarks=now)
        self.assertEqual(self.issues(), ("", ""))
        self.sound(cues={"dos": "x"}, musicMarks=now)
        self.assertIn(f"music.wav was made for other marks ({now}; now ", self.issues()[0])

    def test_a_voice_longer_than_the_video(self):
        self.tone("music.wav")
        self.tone("voice.wav", seconds=4.5)
        self.assertIn("voice.wav lasts 4.5 s and the video 4 s: the end would be cut", self.issues()[0])

    def test_music_too_close_to_the_voice(self):
        self.tone("voice.wav", "0.2*sin(2*PI*220*t)*between(t,1,2)")
        self.tone("music.wav")
        got = self.prepare()
        self.assertEqual(got["issues"], [])
        self.assertAlmostEqual(got["distance"], 18, delta=1.5)
        self.sound(margin=12)
        self.assertAlmostEqual(self.prepare()["distance"], 12, delta=1.5)
        self.tone("music.wav", f"{TONE}*if(between(t,0.9,2.1),4,1)")
        self.assertRegex(self.issues()[0], r"^the music is [\d.]+ LU under the voice and it must be 12: ")

    def test_no_sound_has_to_be_declared(self):
        got = self.issues()[0]
        self.assertIn("the video has no sound", got)
        self.assertIn("`video.mjs brief <piece>`", got)
        self.sound(silent=True)
        self.assertEqual(self.issues(), ("", ""))
        self.tone("music.wav")
        self.assertIn('sound.json says "silent": true, but there is music.wav', self.issues()[0])

    def test_a_silent_track_is_rejected(self):
        self.tone("music.wav", "0")
        self.assertRegex(self.issues()[0], r"^music\.wav is silent; if that is on purpose")
        self.tone("music.wav")
        self.tone("voice.wav", "0")
        self.assertEqual(self.issues()[0], "voice.wav is silent")

    def test_music_longer_than_the_video_is_warned(self):
        self.tone("music.wav", seconds=5)
        issues, warnings = self.issues()
        self.assertEqual(issues, "")
        self.assertIn("music.wav lasts 5.0 s and the video 4 s: its end is cut", warnings)

    def test_a_long_pause_of_a_lone_voice(self):
        self.tone("voice.wav", f"{TONE}*(lt(t,1)+gt(t,3.2))")
        self.assertRegex(self.issues()[0], r"^undeclared silence at 1-3\.2 s: ")
        self.sound(silences=[{"from": "uno", "to": 3.2}])
        self.assertEqual(self.issues()[0], "")

    def test_a_quiet_voice_is_raised_over_the_music(self):
        self.tone("voice.wav", "0.02*sin(2*PI*220*t)*between(t,1,2)")
        self.tone("music.wav")
        picture = self.tmp / "picture.mp4"
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=s=64x64:r=30:d=4", str(picture)],
                       check=True, timeout=60)
        speaking, pause = self.node(
            "const p=await s.prepare(a[0],4,null);s.mount(p,a[1],a[2],a[3]);"
            "return ['atrim=1.1:1.9','atrim=3:4'].map((f)=>s.measure(a[2],[f]).loud)",
            str(self.piece), str(picture), str(self.tmp / "film.mp4"), str(self.tmp))
        self.assertAlmostEqual(speaking - pause, 6, delta=1.5)

    def test_hundreds_of_stretches_of_voice(self):
        # Una suma plana deja de leerse hacia los 93 tramos.
        spans = [[i / 75, i / 75 + 1 / 150] for i in range(300)]
        self.assertIn("-14 LUFS", self.mount(TONE, spans))

    def test_a_short_hit_is_limited(self):
        self.assertIn("LUFS", self.mount("0.1*sin(2*PI*330*t)+0.8*between(t,1,1.001)"))

    def test_what_the_limiter_takes_off_is_given_back(self):
        # Con una sola vuelta de nivelado se queda en -15.2 LUFS.
        self.assertIn("LUFS", self.mount("0.12*sin(2*PI*997*t)*if(lt(mod(t,0.5),0.01),8.25,1)"))

    def test_a_peak_raised_by_the_encoder_lowers_the_ceiling(self):
        # Con el techo fijo, el AAC la deja en 0.1 dBTP.
        got = self.mount("0.1*sin(2*PI*330*t)+0.9*(random(0)*2-1)*lt(mod(t,0.25),0.01)")
        self.assertRegex(got, r"^-1[34](\.\d)? LUFS, peak -")

    def test_hits_too_loud_to_level_say_what_to_do(self):
        got = self.mount("0.9*(random(0)*2-1)*lt(mod(t,0.5),0.02)")["error"]
        self.assertRegex(got, r"it is at -\d+(\.\d)? LUFS")
        self.assertIn("the music has hits far louder than the rest: ask for it more compact", got)

    def test_the_finished_video_is_measured(self):
        def verify(sound, *cut, silent=False):
            film = self.tmp / "film.mp4"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "color=s=64x64:r=30:d=4", *sound, *cut, str(film)],
                           check=True, timeout=60)
            return "\n".join(self.node("return s.verify(a[0],a[1])", str(film), silent)["issues"])

        def sine(level, extra="0", seconds=4):
            expr = f"{level}*sin(2*PI*997*t)+{extra}"
            return ["-f", "lavfi", "-i", f"aevalsrc='{expr}|{expr}':s=48000:d={seconds}", "-b:a", "384k"]

        # Un seno estéreo de 997 Hz y amplitud A mide 20·log10(A) LUFS.
        self.assertEqual(verify(sine(0.2)), "")
        self.assertRegex(verify(sine(0.14)), r"^it is at -17\.\d LUFS; it must be -14 \+-1$")
        self.assertRegex(verify(sine(0.18, "0.95*between(t,1,1.0005)")), r"^its peak is -?[\d.]+ dBTP; it must be -1 or less$")
        self.assertEqual(verify(sine(0.2, seconds=3.9)), "its sound lasts 3.90 s and its image 4.00 s")
        self.assertEqual(verify([]), "it has no sound")
        self.assertEqual(verify([], silent=True), "")
        self.assertEqual(verify(sine(0.2), silent=True), 'it has sound and sound.json says "silent": true')


@requires(base.MISSING or base.NO_FFMPEG)
class Engine(Case):
    def stream(self, kind):
        done = subprocess.run(["ffmpeg", "-v", "error", "-i", str(self.piece / "media" / "video.mp4"), "-map", f"0:{kind}", "-c", "copy",
                               "-f", "md5", "-"], capture_output=True, text=True, timeout=60)
        return done.stdout.strip() or None

    def test_render_brief_and_mix(self):
        self.write('<script src="cuts.js"></script>' + base.CARD, duration="4")
        (self.piece / "video" / "cuts.js").write_text(f"globalThis.CUTS={json.dumps(CUTS)};", encoding="utf-8")
        self.fails("video.mp4 does not exist: render it first", "mix")

        self.tone("music.wav", seconds=2.5)
        self.sound(cues={"uno": "entra"}, musicMarks="00000000")
        done = self.run_video("check")
        self.assertEqual(done.returncode, 1)
        for needle in ("2 to fix", "it does not cover 2.5-4 s", "was made for other marks (00000000"):
            self.assertIn(needle, done.stderr)
        self.assertIn("| 1 | uno | entra |", self.passes("brief"))

        self.tone("music.wav")
        # El volumen sube y baja como en el habla: en un tono liso no se sabe dónde empieza la grabación.
        self.tone("voice.wav", "0.2*sin(2*PI*220*t)*between(t,1,2)*(0.2+abs(sin(9*t*t)))")
        self.sound(cues={"uno": "entra"})
        self.fails("voices.json is missing", "render")
        (self.piece / "video" / "voices.json").write_text('["voice.wav"]', encoding="utf-8")
        self.assertRegex(self.passes("render"), r"120 frames, 4\.00 s, .*-1[34](\.\d)? LUFS, .* LU under the voice")
        image, first = self.stream("v"), self.stream("a")
        for _ in range(2):
            self.passes("mix")
            self.assertEqual((self.stream("v"), self.stream("a")), (image, first))
        self.sound(cues={"uno": "entra"}, margin=10)
        self.passes("mix")
        self.assertEqual(self.stream("v"), image)
        self.assertNotEqual(self.stream("a"), first)

        before = (self.piece / "media" / "video.mp4").read_bytes()
        self.tone("music.wav", seconds=2.5)
        self.fails("it does not cover 2.5-4 s", "mix")
        self.assertEqual((self.piece / "media" / "video.mp4").read_bytes(), before)

        for name in ("music.wav", "voice.wav"):
            (self.piece / "video" / name).unlink()
        self.sound(silent=True)
        self.assertIn("silent on purpose", self.passes("mix"))
        self.assertEqual((self.stream("v"), self.stream("a")), (image, None))

    def film(self, *args):
        """Cambia media/video.mp4 por lo que haga ffmpeg con `args`; devuelve sus bytes."""
        media = self.piece / "media"
        subprocess.run(["ffmpeg", "-v", "error", "-y", *args, str(media / "new.mp4")], check=True, timeout=60)
        (media / "new.mp4").replace(media / "video.mp4")
        return (media / "video.mp4").read_bytes()

    def test_check_hears_the_voice_of_the_video(self):
        self.write(duration="4")
        self.tone("voice.wav", "(random(1)*2-1)*0.3*abs(sin(11*t)*sin(3.1*t*t)+0.05)*between(t,0.5,3)")
        self.tone("music.wav")
        (self.piece / "video" / "voices.json").write_text('["voice.wav"]', encoding="utf-8")
        self.passes("render")
        self.passes("check")
        film = str(self.piece / "media" / "video.mp4")
        self.film("-i", film, "-c:v", "copy", "-af", "volume=0:enable='between(t,2.5,4)'")
        done = self.run_video("check")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertRegex(done.stderr, r"media/video\.mp4: .*voice\.wav does not sound as recorded near second")

    def test_a_sound_that_cannot_be_levelled_stops_render_before_the_frames(self):
        self.write()
        self.tone("music.wav", "0.9*(random(0)*2-1)*lt(mod(t,0.5),0.02)", seconds=1.2)
        self.fails("ask for it more compact", "render")
        self.assertFalse((self.piece / "video" / "work" / "picture.mp4").exists())
        self.assertFalse((self.piece / "media").exists())

    def test_the_old_video_is_checked_and_a_failed_mix_leaves_it(self):
        self.write()
        self.tone("music.wav", seconds=1.2)
        self.passes("render")
        film = self.piece / "media" / "video.mp4"
        quiet = self.film("-i", str(film), "-c:v", "copy", "-af", "volume=-10dB")
        done = self.run_video("check")
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertRegex(done.stderr, r"media/video\.mp4: it is at -2\d(\.\d)? LUFS; it must be -14 \+-1; render it again, or mix")
        self.tone("music.wav", "0.9*(random(0)*2-1)*lt(mod(t,0.5),0.02)", seconds=1.2)
        self.fails("ask for it more compact", "mix")
        self.assertEqual(film.read_bytes(), quiet)
        self.tone("music.wav", seconds=1.2)
        self.passes("mix")
        self.passes("check")

        # Los mismos 36 fotogramas a 25 por segundo: solo se ve al medir el MP4 ya montado.
        slow = self.film("-f", "lavfi", "-i", "color=s=320x180:r=25", "-frames:v", "36")
        self.fails("its sound lasts 1.20 s and its image 1.44 s", "mix")
        self.assertEqual(film.read_bytes(), slow)


if __name__ == "__main__":
    unittest.main()
