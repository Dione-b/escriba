import json
import unittest
from contextlib import redirect_stderr, redirect_stdout
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from docx import Document

from escriba.audio import Trecho
from escriba.cli import main


class TestLote(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.pasta = Path(tmp.name)
        self.audio = self.pasta / "a.wav"
        self.audio.touch()
        self.txt = self.audio.with_suffix(".txt")
        mock = patch("escriba.cli.transcrever", return_value=[
            Trecho(59.9998, 62.75, "Reunião privada.")
        ])
        self.transcrever = mock.start()
        self.addCleanup(mock.stop)

    def executar(self, *args):
        log = StringIO()
        with redirect_stderr(log), redirect_stdout(log):
            main(list(map(str, args)))
        self.assertNotIn("Reunião privada.", log.getvalue())

    def test_exportar_sem_txt(self):
        pasta = self.pasta / "saída"
        self.executar(self.audio, "--saida", pasta, "--resumir",
                      "--formato", "srt", "--formato", "json")
        self.assertEqual((pasta / "a.srt").read_text(),
                         "1\n00:01:00,000 --> 00:01:02,750\nReunião privada.\n\n")
        self.assertEqual(json.loads((pasta / "a.json").read_text())[0]["fim"], 62.75)
        self.assertTrue((pasta / "a_resumo.docx").exists())
        self.assertFalse((pasta / "a.txt").exists())

    def test_preservar_existente(self):
        self.txt.write_text("original")
        with self.assertRaises(SystemExit):
            self.executar(self.audio)
        self.transcrever.assert_not_called()
        self.assertEqual(self.txt.read_text(), "original")
        self.executar(self.audio, "--sobrescrever")
        self.assertIn("Reunião", self.txt.read_text())

    @patch("escriba.cli.resumir_transcricao", side_effect=OSError("falha"))
    def test_falha_antes_de_publicar(self, resumo):
        self.txt.write_text("original")
        with self.assertRaises(SystemExit):
            self.executar(self.audio, "--resumir", "--sobrescrever")
        resumo.assert_called_once()
        self.assertEqual(self.txt.read_text(), "original")
        self.assertEqual(set(self.pasta.iterdir()), {self.audio, self.txt})

    def test_colisao_no_lote(self):
        with self.assertRaises(SystemExit) as erro:
            self.executar(self.audio, self.audio.with_suffix(".mp3"), "--sobrescrever")
        self.assertEqual(erro.exception.code, 2)
        self.transcrever.assert_not_called()

    def test_falha_isolada(self):
        with self.assertRaises(SystemExit) as erro:
            self.executar("ausente.mp3", self.audio)
        self.assertEqual(erro.exception.code, 1)
        self.assertTrue(self.txt.exists())

    def test_remover_repeticoes(self):
        self.txt.write_text("projeto " * 650)
        self.executar(self.txt, "--resumir", "--trechos", "2")
        doc = Document(self.pasta / "a_resumo.docx")
        self.assertEqual(len(doc.paragraphs), 3)
