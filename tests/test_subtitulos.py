"""El .srt de un vídeo narrado.

Casos límite: líneas y filas que no casan; guion vacío; un `|` sin texto a un lado; una palabra de más de 42; voz en
silencio; archivos que faltan; sin ffmpeg; TSV roto; CRLF y BOM; menos pausas que cortes; dos cortes para la misma
pausa; `--desde` negativo o que no es número; más de una hora; una salida que ya existe.
"""

import contextlib
import io
import os
import shutil
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "tests")]
import media_tools  # noqa: E402
import subtitulos  # noqa: E402

MISSING = next((f"no hay {tool}" for tool in ("ffmpeg", "ffprobe") if not shutil.which(tool)), "")
HEADER = "frase\tinicio_s\tfin_s\n"
LONG = "Ayer por la tarde regamos las macetas del balcón, y después barrimos las hojas secas del patio."


class Cuts(unittest.TestCase):
    def test_sentences_end_at_their_punctuation_only(self):
        self.assertEqual(subtitulos.split_line("Son 3.5 litros en galivelop.com hoy. ¿Vale? Ya… Sí!", 1),
                         ["Son 3.5 litros en galivelop.com hoy.", "¿Vale?", "Ya…", "Sí!"])
        self.assertEqual(subtitulos.split_line("Hay peras, higos, etc. y nada más.", 1),
                         ["Hay peras, higos, etc. y nada más."])

    def test_abbreviations_and_a_following_lowercase_do_not_end_a_sentence(self):
        self.assertEqual(subtitulos.split_line("El Dr. Gil vive en EE. UU. desde el 3. Hoy no.", 1),
                         ["El Dr. Gil vive en EE. UU. desde el 3.", "Hoy no."])
        for line in ("Espera... y mira.", "Espera… y mira.", "¿Ya? pues sí.", "¡Ya! dijo.", "La Sra. Paz, pág. 2."):
            with self.subTest(line):
                self.assertEqual(subtitulos.split_line(line, 1), [line])

    def test_the_first_line_avoids_ending_in_an_article_or_preposition(self):
        self.assertEqual(subtitulos.wrap("Mañana vamos a regar todas las plantas del jardín de la escuela"),
                         ["Mañana vamos a regar todas", "las plantas del jardín de la escuela"])
        self.assertEqual(subtitulos.wrap("We are going to water all of the plants in the garden today"),
                         ["We are going to water all", "of the plants in the garden today"])

    def test_a_long_sentence_is_cut_at_a_comma_else_near_the_middle(self):
        self.assertEqual(subtitulos.split_line(LONG, 1), [
            "Ayer por la tarde regamos las macetas del balcón,", "y después barrimos las hojas secas del patio."])
        first, second = subtitulos.split_line(" ".join(["palabra"] * 14), 1)
        self.assertEqual(first, second)

    def test_marks_by_hand_are_the_only_cuts(self):
        self.assertEqual(subtitulos.split_line("Uno. Dos | tres, cuatro.", 1), ["Uno. Dos", "tres, cuatro."])

    def test_what_cannot_be_cut_is_told(self):
        for line, expected in (("| Hola.", "sin texto"), ("Hola. |", "sin texto"), ("Uno || dos", "sin texto"),
                               ("x" * 43, "más de 42 caracteres"), (f"Sí | {'y ' + 'x' * 43}", "más de 42"),
                               (f"{LONG} | Sí.", "no cabe en dos líneas")):
            with self.subTest(line), self.assertRaisesRegex(subtitulos.Failure, expected):
                subtitulos.split_line(line, 1)

    def test_lines_are_balanced_preferring_punctuation(self):
        self.assertEqual(subtitulos.wrap("Corto."), ["Corto."])
        self.assertEqual(subtitulos.wrap("Trae una cesta grande, con peras y manzanas rojas."),
                         ["Trae una cesta grande,", "con peras y manzanas rojas."])
        lines = subtitulos.wrap("a" * 30 + " b " + "c" * 40)
        self.assertEqual(lines, ["a" * 30 + " b", "c" * 40])
        self.assertIsNone(subtitulos.wrap(LONG))


class Inputs(unittest.TestCase):
    def test_crlf_and_bom(self):
        self.assertEqual(subtitulos.script_lines("\ufeffUno.\r\n\r\nDos.\r\n"), ["Uno.", "Dos."])
        self.assertEqual(subtitulos.parse_times("\ufeff" + HEADER.replace("\n", "\r\n") + "1\t0.00\t2.5\r\n"),
                         [(0, 2500)])

    def test_broken_tsv(self):
        for text, expected in (("", "cabecera"), ("1\t0\t1\n", "cabecera"), (HEADER + "1\t0\n", "fila 1"),
                               (HEADER + "1\t0\tnan\n", "fila 1"), (HEADER + "1\t0\t1\t2\n", "fila 1"),
                               (HEADER + "uno\t0\t1\n", "fila 1")):
            with self.subTest(text), self.assertRaisesRegex(subtitulos.Unreadable, expected):
                subtitulos.parse_times(text)
        for rows, expected in (("2\t0\t1\n", "lleva el número 2"), ("1\t1\t1\n", "menor que el fin"),
                               ("1\t-1\t1\n", "0 o más"), ("1\t0\t2\n2\t1\t3\n", "se pisa")):
            with self.subTest(rows), self.assertRaisesRegex(subtitulos.Failure, expected):
                subtitulos.parse_times(HEADER + rows)

    def test_lines_and_rows_must_match_and_fit_the_audio(self):
        for lines, times, expected in (([], [], "vacío"), (["a"], [(0, 1), (2, 3)], "1 líneas y el TSV 2"),
                                       (["a"], [(0, 9000)], "el audio dura")):
            with self.subTest(expected), self.assertRaisesRegex(subtitulos.Failure, expected):
                subtitulos.make(lines, times, [], 5000)

    def test_unclosed_silence_lasts_to_the_end(self):
        log = "silence_start: -0.01\nsilence_end: 1.5 | silence_duration: 1.51\nsilence_start: 3\n"
        self.assertEqual(subtitulos.parse_silences(log, 4000), [(0, 1500), (3000, 4000)])


    def test_a_click_does_not_split_a_pause(self):
        log = "silence_start: 1\nsilence_end: 1.2\nsilence_start: 1.203\nsilence_end: 1.5\nsilence_start: 1.55\nsilence_end: 2\n"
        self.assertEqual(subtitulos.parse_silences(log, 4000), [(1000, 1500), (1550, 2000)])


class Tools(unittest.TestCase):
    @unittest.skipUnless(hasattr(os, "killpg"), "sin killpg")
    def test_a_timeout_kills_the_whole_group(self):
        with tempfile.TemporaryDirectory() as tmp:
            note = Path(tmp) / "pid"
            with mock.patch.object(subtitulos, "TIMEOUT", 0.5, create=True), \
                    self.assertRaisesRegex(subtitulos.Unreadable, "no se puede ejecutar"):
                subtitulos.run_tool("sh", "-c", f"sleep 5 & echo $! > '{note}'; wait")
            child = int(note.read_text())
            for _ in range(100):
                stat = Path(f"/proc/{child}/stat")
                try:
                    os.kill(child, 0)
                    if stat.exists() and stat.read_text().rpartition(")")[2].split()[0] == "Z":
                        break
                except (ProcessLookupError, FileNotFoundError):
                    break
                time.sleep(0.02)
            else:
                self.fail("el nieto sigue vivo")


class Times(unittest.TestCase):
    def make(self, line, pauses, end=8000):
        return subtitulos.make([line], [(0, end)], pauses, end)

    def test_each_cut_takes_its_pause(self):
        subtitles, warnings = self.make("Una frase de ejemplo. | Otra frase de ejemplo.", [(3600, 4400)])
        self.assertEqual([s[:2] for s in subtitles], [(0, 3670), (4330, 8000)])
        self.assertEqual(warnings, [])

    def test_a_short_pause_still_leaves_two_frames(self):
        (first, second), _ = self.make("Una frase de ejemplo. | Otra frase de ejemplo.", [(3950, 4060)])
        self.assertEqual(second[0] - first[1], subtitulos.GAP)

    def test_without_a_pause_near_the_cut_is_proportional_and_told(self):
        (first, second), warnings = self.make("Uno dos tres. | Uno dos tres.", [(1000, 1500)])
        self.assertEqual((first[1], second[0]), (3967, 4034))
        self.assertEqual(len(warnings), 1, warnings)
        self.assertIn("Subtítulo 2: sin pausa cerca", warnings[0])

    def test_two_cuts_wanting_one_pause(self):
        subtitles, warnings = self.make("Diez letras | tres | Diez letras", [(3430, 3830)], 8000)
        self.assertEqual(sum("sin pausa" in w for w in warnings), 1, warnings)
        self.assertTrue(all(start < end for start, end, _ in subtitles), subtitles)
        self.assertTrue(all(b[0] - a[1] >= subtitulos.GAP for a, b in zip(subtitles, subtitles[1:])), subtitles)

    def test_cuts_take_their_pauses_in_order(self):
        times = subtitulos.block_times(["aaaa", "aaaa", "aaaa"], 0, 9000, [(2400, 2800), (6300, 6700)])
        self.assertEqual([t[:2] for t in times], [[0, 2470], [2730, 6370], [6630, 9000]])

    def test_a_readable_subtitle_beats_one_more_pause(self):
        parts = ["Hoy regamos las macetas.", "Fin."]
        times = subtitulos.block_times(parts, 0, 2500, [(1700, 1900), (2250, 2490)])
        self.assertEqual([t[:2] for t in times], [[0, 1767], [1834, 2500]])

    def test_a_long_pause_beats_a_slightly_nearer_click(self):
        parts = ["Regamos las macetas del balcón,", "y luego barrimos el patio."]
        times = subtitulos.block_times(parts, 0, 5000, [(2350, 2460), (2900, 3500)])
        self.assertEqual([t[:2] for t in times], [[0, 2970], [3430, 5000]])

    def test_a_fast_subtitle_stretches_into_the_pause_and_is_told_if_not_enough(self):
        line = "a" * 40
        subtitles, warnings = subtitulos.make([line, "Fin."], [(0, 1000), (5000, 7000)], [], 7000)
        self.assertEqual((subtitles[0][1], warnings), (2000, []))
        subtitles, warnings = subtitulos.make([line, "Fin."], [(0, 1000), (1500, 3000)], [], 3000)
        self.assertEqual(subtitles[0][1], 1500 - subtitulos.GAP)
        self.assertIn("caracteres por segundo", warnings[0])

    def test_a_second_on_screen_at_least(self):
        subtitles, warnings = subtitulos.make(["Sí.", "No."], [(0, 300), (3000, 3300)], [], 3300)
        self.assertEqual(subtitles[0][1], 1000)
        self.assertEqual(subtitles[1][1], 3300)
        self.assertEqual(len(warnings), 1, warnings)
        self.assertIn("Subtítulo 2: solo 0.30 s", warnings[0])

    def test_srt_past_one_hour(self):
        self.assertEqual(subtitulos.render([(0, 1500, ["Uno", "dos"]), (2000, 3000, ["Tres"])], 3_725_004),
                         "1\n01:02:05,004 --> 01:02:06,504\nUno\ndos\n\n2\n01:02:07,004 --> 01:02:08,004\nTres\n")


class Command(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.script, self.table = self.tmp / "guion.txt", self.tmp / "tiempos.tsv"
        self.voice, self.output = self.tmp / "voz.wav", self.tmp / "salida.srt"
        self.script.write_bytes("\ufeffLa primera frase. | La segunda frase.\r\nY la última.\r\n".encode())
        self.table.write_bytes((HEADER + "1\t0.00\t4.00\n2\t5.00\t7.00\n").replace("\n", "\r\n").encode())

    def tone(self, expression="0.3*sin(440*PI*t)*not(between(t,1.7,2.3)+between(t,4,5))", seconds=7):
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i",
                        f"aevalsrc='{expression}':d={seconds}:s=16000", str(self.voice)], check=True, timeout=60)

    def run_main(self, *extra):
        out, err = io.StringIO(), io.StringIO()
        paths = [str(p) for p in (self.script, self.table, self.voice, self.output)]
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err), \
                mock.patch.object(sys.stdout, "reconfigure", create=True), \
                mock.patch.object(sys.stderr, "reconfigure", create=True):
            code = subtitulos.main(["subtitulos", *paths, *extra])
        return code, out.getvalue(), err.getvalue()

    def fails(self, code, expected, *extra):
        done, _, err = self.run_main(*extra)
        self.assertEqual(done, code, err)
        self.assertIn(expected, err)
        self.assertEqual(list(self.tmp.glob("*.tmp")), [])

    def test_bad_offset_and_arguments(self):
        for extra in (("--desde", "-1"), ("--desde=dos",), ("--desde", "nan"), ("--desde",)):
            with self.subTest(extra):
                self.fails(2, "--desde pide segundos", *extra)
        self.fails(2, "Sale en 0", "--otra")

    def test_missing_files_and_tools(self):
        self.table.unlink()
        self.fails(2, "no se puede leer")
        self.setUp()
        with mock.patch.object(subtitulos.shutil, "which", return_value=None):
            self.fails(2, "ffmpeg no está instalado")
        self.script.write_bytes(b"\xff\xfe")
        self.fails(2, "no se puede leer")

    @media_tools.requires(MISSING)
    def test_missing_audio(self):
        self.fails(2, "no existe el audio")

    @media_tools.requires(MISSING)
    def test_writes_the_srt_once_and_the_same_each_time(self):
        self.tone()
        code, out, err = self.run_main("--desde", "3.2")
        self.assertEqual(code, 0, err)
        self.assertIn("3 subtítulos, de 00:00:03,200 a 00:00:10,200", out)
        written = self.output.read_bytes()
        self.assertNotIn(b"\r", written)
        blocks = written.decode().split("\n\n")
        self.assertEqual([b.split("\n")[2] for b in blocks], ["La primera frase.", "La segunda frase.", "Y la última."])
        first_end = blocks[0].split("\n")[1].split(" --> ")[1]
        self.assertAlmostEqual(float(first_end[6:].replace(",", ".")), 3.2 + 1.77, delta=0.05)
        self.fails(1, "ya existe", "--desde", "3.2")
        self.assertEqual(self.output.read_bytes(), written)
        self.assertEqual(self.run_main("--desde", "3.2", "--rehacer")[0], 0)
        self.assertEqual(self.output.read_bytes(), written)

    @media_tools.requires(MISSING)
    def test_silent_voice_leaves_nothing(self):
        self.tone("0")
        self.fails(1, "en silencio")
        self.assertFalse(self.output.exists())

    @media_tools.requires(MISSING)
    def test_a_voice_too_short_to_measure_is_told(self):
        self.tone("0.3*sin(440*PI*t)", 0.3)
        self.fails(1, "demasiado corta para medirla")

    @media_tools.requires(MISSING)
    def test_not_audio(self):
        self.voice.write_text("esto no es audio")
        self.fails(2, "no puede leer el audio")

    @media_tools.requires(MISSING)
    def test_a_failed_write_leaves_no_half_file(self):
        self.tone()
        with mock.patch.object(subtitulos.os, "replace", side_effect=OSError("disco lleno")):
            self.fails(1, "disco lleno")
        self.assertFalse(self.output.exists())

    def test_the_output_is_never_an_input(self):
        self.output = self.script
        self.fails(1, "una de las entradas", "--rehacer")


if __name__ == "__main__":
    unittest.main()
