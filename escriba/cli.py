"""Interface de linha de comando."""

import argparse
from pathlib import Path
from subprocess import CalledProcessError

from .audio import transcrever
from .resumo import resumir_transcricao


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Transcreve áudio em português e gera resumos em Word."
    )
    parser.add_argument("arquivo", type=Path, help="áudio ou transcrição em TXT")
    parser.add_argument(
        "--modelo", default="small", help="tiny, base, small (padrão), medium ou large-v3"
    )
    parser.add_argument("--gpu", action="store_true", help="usar GPU NVIDIA com CUDA")
    parser.add_argument("--resumir", action="store_true", help="gerar resumo em DOCX")
    args = parser.parse_args(argv)
    caminho = args.arquivo
    if not caminho.is_file():
        parser.error(f"Arquivo não encontrado: {caminho}")
    texto = caminho.suffix.lower() == ".txt"
    if texto and not args.resumir:
        parser.error("Para resumir uma transcrição .txt, use --resumir.")

    try:
        if not texto:
            caminho = transcrever(caminho, args.modelo, args.gpu)
        if args.resumir:
            print(f"Resumo salvo em {resumir_transcricao(caminho)}")
    except ModuleNotFoundError as erro:
        parser.exit(1, f"Dependência ausente ({erro.name}). Execute pip install -e .\n")
    except CalledProcessError:
        parser.exit(1, "O FFmpeg não conseguiu decodificar o áudio.\n")
    except (ValueError, OSError, RuntimeError) as erro:
        parser.exit(1, f"Erro: {erro}\n")
