import unittest
from contextlib import redirect_stderr
from io import StringIO
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from docx import Document

from escriba.exportar import fmt
from escriba.cli import main
from escriba.resumo import resumir_transcricao


class TestEscriba(unittest.TestCase):
    def setUp(self):
        pasta = TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.arquivo = Path(pasta.name) / "reunião geral.txt"

    def test_tempo(self):
        self.assertEqual(fmt(3661.9), "01:01:01")

    def test_transcricao_vazia(self):
        self.arquivo.write_text("  ", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "vazia"):
            resumir_transcricao(self.arquivo)

    def test_resumo_cronologico(self):
        linhas = [f"[00:00:{i:02}] " + f"projeto{i} " * 65 for i in range(36)]
        self.arquivo.write_text("\n".join(linhas), encoding="utf-8-sig")
        resultado = Document(resumir_transcricao(self.arquivo))
        marcas = [p.text[:10] for p in resultado.paragraphs[2:]]
        self.assertEqual(len(marcas), 8)
        self.assertEqual(marcas, sorted(set(marcas)))

    def test_texto_sem_horario(self):
        self.arquivo.write_text("Revisar orçamento.", encoding="utf-8")
        main([str(self.arquivo), "--resumir"])
        doc = Document(self.arquivo.with_name("reunião geral_resumo.docx"))
        self.assertEqual(doc.paragraphs[-1].text, "Revisar orçamento.")

    def test_txt_exige_resumir(self):
        self.arquivo.touch()
        with redirect_stderr(StringIO()), self.assertRaises(SystemExit) as erro:
            main([str(self.arquivo)])
        self.assertEqual(erro.exception.code, 2)

    @patch("escriba.cli.transcrever")
    def test_opcoes_audio(self, transcrever):
        audio = self.arquivo.with_suffix(".ogg")
        audio.touch()
        transcrever.return_value = []
        main([str(audio), "--modelo", "medium", "--gpu"])
        transcrever.assert_called_once_with(audio, "medium", True)
