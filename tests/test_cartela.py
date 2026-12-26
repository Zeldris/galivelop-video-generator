"""La cartela fija sobre un vídeo ya hecho (`content/marca/cartela`, SM-124): montaje y rechazos."""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from media_tools import playwright_dir, requires

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "content" / "marca" / "cartela" / "cartela.mjs"
PLAYWRIGHT = playwright_dir()
NODE = shutil.which("node")


def _missing() -> str:
    """Qué falta para abrir una página; vacío si está todo."""
    probe = ("const {existsSync}=require('fs');const {createRequire}=require('module');"
             "const p=createRequire(process.argv[1]+'/x.js')('playwright').chromium.executablePath();"
             "process.exit(existsSync(p)?0:1)")
    if NODE and subprocess.run([NODE, "-e", probe, PLAYWRIGHT], capture_output=True, timeout=60).returncode:
        return f"no hay Playwright con Chromium en {PLAYWRIGHT} (GW_PLAYWRIGHT_DIR)"
    return ""


MISSING = _missing()
NO_TOOLS = "" if NODE and shutil.which("ffmpeg") and shutil.which("ffprobe") else "no hay node, ffmpeg y ffprobe"


@requires(NO_TOOLS)
class Cartela(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.piece = self.tmp / "piece"
        (self.piece / "video").mkdir(parents=True)
        (self.piece / "media").mkdir()
        self.work = self.tmp / "work"
        self.work.mkdir()
        self.out = self.tmp / "salida.mp4"

    def video(self, size="1920x1080", fps=30, frames=40):
        subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", f"color=c=red:s={size}:r={fps}", "-frames:v",
                        str(frames), "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                        str(self.piece / "media" / "video.mp4")], check=True, timeout=60)

    def video_with_icc(self, frames=40):
        """Como los de la skill: sus fotogramas son JPEG del navegador, con un perfil ICC que pasa al `.mp4`."""
        jpg = self.tmp / "icc.jpg"
        subprocess.run(["ffmpeg", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=red:s=1920x1080", "-frames:v", "1",
                        str(jpg)], check=True, timeout=60)
        data, profile = jpg.read_bytes(), b"ICC_PROFILE\0\1\1" + (132).to_bytes(4, "big") + bytes(128)
        jpg.write_bytes(data[:2] + b"\xff\xe2" + (len(profile) + 2).to_bytes(2, "big") + profile + data[2:])
        subprocess.run(["ffmpeg", "-loglevel", "error", "-loop", "1", "-framerate", "30", "-i", str(jpg), "-frames:v", str(frames),
                        "-c:v", "libx264", "-preset", "ultrafast", "-pix_fmt", "yuv420p",
                        str(self.piece / "media" / "video.mp4")], check=True, timeout=60)
        info = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream_side_data=side_data_type",
                               str(self.piece / "media" / "video.mp4")], capture_output=True, text=True, timeout=60)
        self.assertIn("ICC", info.stdout, "el vídeo de prueba no lleva el perfil: no prueba nada")

    def run_card(self, color="#6C5CE7", out=None, music=None, **env):
        env = {**os.environ, "GW_PLAYWRIGHT_DIR": PLAYWRIGHT, "TMPDIR": str(self.work), **env}
        args = [str(self.piece), str(out or self.out), color, *(["", str(music)] if music else [])]
        return subprocess.run([NODE, str(SCRIPT), *args], capture_output=True, text=True, timeout=120, cwd=self.tmp, env=env)

    def tone(self, seconds, expr="0.05*sin(2*PI*330*t)", name="montaje.wav"):
        path = self.tmp / name
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-y", "-f", "lavfi", "-i",
                        f"aevalsrc='{expr}|{expr}':s=48000:d={seconds}", str(path)], check=True, timeout=60)
        return path

    def silent(self, value=True):
        (self.piece / "video" / "sound.json").write_text(json.dumps({"silent": value}), encoding="utf-8")

    def streams(self):
        return json.loads(subprocess.run(
            ["ffprobe", "-v", "error", "-count_packets", "-show_entries", "stream=codec_type,nb_read_packets,width,height",
             "-of", "json", str(self.out)], capture_output=True, text=True, check=True, timeout=60).stdout)["streams"]

    def leftovers(self, folder=None):
        return list(Path(folder or self.work).glob("cartela-*"))

    def fails(self, needle, **args):
        done = self.run_card(**args)
        self.assertIn(needle, done.stderr)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(self.leftovers(), [])

    def rejects(self, needle, **args):
        self.fails(needle, **args)
        self.assertFalse(Path(args.get("out") or self.out).exists())

    @requires(MISSING)
    def test_every_frame_is_mounted_and_no_temporary_folder_stays(self):
        self.video_with_icc()
        # Floja, a unos -26 LUFS, y 0,033 s más corta que el montaje (121 fotogramas): dentro de la tolerancia.
        music = self.tone(4.0)
        # Si se puede, la carpeta temporal va a otro sistema de archivos que la salida.
        if os.access("/dev/shm", os.W_OK):
            other = tempfile.TemporaryDirectory(dir="/dev/shm")
            self.addCleanup(other.cleanup)
            self.work = Path(other.name)
        done = self.run_card(music=music)
        self.assertEqual(done.returncode, 0, done.stderr)
        picture, sound = self.streams()
        self.assertEqual((picture["width"], picture["height"], picture["nb_read_packets"]), (1920, 1080, "121"))
        self.assertEqual(sound["codec_type"], "audio")
        color = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v", "-show_entries", "stream=color_space",
                                "-of", "json", str(self.out)], capture_output=True, text=True, check=True, timeout=60).stdout
        self.assertEqual(json.loads(color)["streams"][0]["color_space"], "bt709")
        # -14 LUFS y pico de -1 dBTP o menos, como los vídeos de la skill.
        log = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(self.out), "-map", "0:a", "-af",
                              "ebur128=peak=true:framelog=quiet", "-f", "null", "-"], capture_output=True, text=True,
                             check=True, timeout=60).stderr
        summary = log[log.rindex("Summary:"):]
        self.assertAlmostEqual(float(summary.split("I:")[1].split()[0]), -14, delta=1)
        self.assertLessEqual(float(summary.split("Peak:")[1].split()[0]), -1)
        self.assertEqual(self.leftovers(), [])

    @requires(MISSING)
    def test_a_wrong_frame_count_leaves_no_file(self):
        self.video(fps=25)
        self.silent()
        self.rejects("fotogramas y tenían que ser 121")

    @requires(MISSING)
    def test_a_failure_while_mounting_leaves_no_temporary_folder(self):
        self.video()
        music = self.tone(4.033, "0.9*(random(0)*2-1)*lt(mod(t,0.5),0.02)")
        self.rejects("ask for it more compact", music=music)

    @requires(MISSING)
    def test_a_silent_piece_is_mounted_without_an_audio_track(self):
        self.video()
        self.silent()
        done = self.run_card()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual([(s["codec_type"], s["nb_read_packets"]) for s in self.streams()], [("video", "121")])
        self.assertEqual(self.leftovers(), [])

    def test_the_colour_must_be_rrggbb(self):
        self.rejects("uso: node cartela.mjs", color="violeta")

    def test_an_existing_output_is_left_as_it_was(self):
        self.out.write_bytes(b"mio")
        self.fails("ya existe; usa otro nombre")
        self.assertEqual(self.out.read_bytes(), b"mio")

    def test_a_piece_with_voice(self):
        (self.piece / "video" / "voice.wav").write_bytes(b"")
        self.rejects("la pieza tiene voz")
        self.rejects("la pieza tiene voz", music=self.tone(1))

    def test_a_piece_with_a_score(self):
        (self.piece / "video" / "score.mjs").write_text("throw new Error('partitura usada')", encoding="utf-8")
        needle = "video/score.mjs: music by code was removed"
        self.rejects(needle)
        self.rejects(needle, music=self.tone(1))
        self.silent()
        self.rejects(needle)

    def test_a_silent_piece_with_music(self):
        self.video()
        self.silent()
        self.rejects('declara "silent": true en video/sound.json y se le pasa música', music=self.tone(4.033))

    def test_music_that_declares_more_than_it_sounds(self):
        """Un FLAC cortado a medias y un vídeo cuya pista de audio acaba antes: la cabecera sigue diciendo 4,033 s."""
        self.video()
        cut = self.tone(4.033, "0.05*(random(0)*2-1)", "cortada.flac")
        cut.write_bytes(cut.read_bytes()[:cut.stat().st_size // 3])
        short = self.tmp / "corta.mp4"
        subprocess.run(["ffmpeg", "-nostdin", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=red:s=64x64:r=30:d=4.033", "-i",
                        str(self.tone(0.5)), "-pix_fmt", "yuv420p", str(short)], check=True, timeout=60)
        for music in (cut, short):
            with self.subTest(music.name):
                declared = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(music)],
                                          capture_output=True, text=True, check=True, timeout=60).stdout
                self.assertAlmostEqual(float(declared), 4.033, delta=0.05)
                self.rejects("s y tiene que durar 4.033 s, lo que el montaje", music=music, GW_PLAYWRIGHT_DIR=str(self.tmp))

    def test_music_of_another_length(self):
        self.video()
        for seconds in (3.95, 4.12):
            with self.subTest(seconds):
                self.rejects(f"dura {seconds:.3f} s y tiene que durar 4.033 s", music=self.tone(seconds))

    def test_mute_music(self):
        self.video()
        self.rejects("es silencio: tiene que sonar y durar 4.033 s", music=self.tone(4.033, "0"))

    def test_music_that_cannot_be_read(self):
        self.video()
        broken = self.tmp / "rota.wav"
        broken.write_bytes(b"no es audio")
        for music in (broken, self.tmp / "no-esta.wav"):
            with self.subTest(music.name):
                self.rejects("no se puede leer como audio (tiene que durar 4.033 s)", music=music)

    def test_no_music_says_how_many_seconds_to_ask_for(self):
        self.video()
        ask = "pide una música para el montaje entero, de 4.033 s exactos"
        undeclared = f'la pieza no declara "silent": true en video/sound.json: {ask}'
        self.rejects(undeclared)
        for value in (False, "true"):
            with self.subTest(value):
                self.silent(value)
                self.rejects(undeclared)
        self.silent()
        for name in ("music.wav", "music.flac", "music.ogg", "music.mp3"):
            with self.subTest(name):
                music = self.piece / "video" / name
                music.write_bytes(b"")
                self.rejects(f"la pieza tiene música (video/music.*): {ask}")
                music.unlink()

    def test_a_sound_json_that_is_not_json(self):
        self.video()
        (self.piece / "video" / "sound.json").write_text("{", encoding="utf-8")
        self.rejects("video/sound.json no es JSON válido")

    def test_a_video_shorter_than_the_two_wipes(self):
        self.video(frames=36)
        self.rejects("es demasiado corto")

    def test_another_size(self):
        self.video(size="1280x720")
        self.rejects("mide 1280x720 y la cartela solo se dibuja sobre 1920x1080")

    def test_an_output_folder_that_does_not_exist(self):
        self.video()
        self.rejects("la carpeta de salida no existe", out=self.tmp / "no" / "salida.mp4")

    def test_without_playwright(self):
        self.video()
        self.silent()
        self.rejects("GW_PLAYWRIGHT_DIR", GW_PLAYWRIGHT_DIR=str(self.work))


if __name__ == "__main__":
    unittest.main()
