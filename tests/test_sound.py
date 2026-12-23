"""El sonido del motor de vídeo (GVV-15, GVV-5): guion `sound.json`, mezcla determinista y sus comprobaciones."""

import json
import subprocess
import unittest

import test_video_skill as base
from media_tools import requires

SOUND = (base.SCRIPTS / "sound.mjs").as_uri()
CUTS = {"uno": 1, "dos": 2.5, "fin": 4}
TONE = "0.1*sin(2*PI*330*t)"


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

    def test_a_score_without_sound_json_is_only_warned(self):
        (self.piece / "video" / "score.mjs").write_text(base.SCORE, encoding="utf-8")
        issues, warnings = self.issues()
        self.assertEqual(issues, "")
        self.assertIn("undeclared silence at", warnings)
        self.sound()
        self.assertIn("undeclared silence at", self.issues()[0])

    def test_music_wins_over_the_score(self):
        (self.piece / "video" / "score.mjs").write_text("throw new Error('score used')", encoding="utf-8")
        self.assertEqual(self.prepare()["error"], "score used")
        self.tone("music.flac")
        self.assertTrue(self.prepare()["music"]["file"].endswith("music.flac"))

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
        self.assertIn("the video has no sound", self.issues()[0])
        self.sound(silent=True)
        self.assertEqual(self.issues(), ("", ""))
        self.tone("music.wav")
        self.assertIn('sound.json says "silent": true, but there is music.wav', self.issues()[0])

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
        (self.piece / "video" / "score.mjs").unlink()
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
        self.tone("voice.wav", "0.2*sin(2*PI*220*t)*between(t,1,2)")
        self.sound(cues={"uno": "entra"})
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


if __name__ == "__main__":
    unittest.main()
