"""Interface de linha de comando."""

import argparse
import sys
from pathlib import Path

from .arquivos import destinos, preparar
from .audio import transcrever
from .exportar import exportar
from .resumo import resumir_transcricao


def processar(origem: Path, arquivos: dict[str, Path], args: argparse.Namespace):
    if not origem.is_file():
        raise FileNotFoundError("Arquivo de entrada não encontrado.")
    with preparar(arquivos, args.sobrescrever) as tmp:
        texto = origem
        if origem.suffix.lower() != ".txt":
            trechos = transcrever(origem, args.modelo, args.gpu)
            texto = tmp / origem.with_suffix(".txt").name
            for formato, alvo in arquivos.items():
                if formato != "docx":
                    exportar(trechos, tmp / alvo.name)
            if args.resumir and "txt" not in arquivos:
                exportar(trechos, texto)
        if args.resumir:
            resumir_transcricao(texto, tmp / arquivos["docx"].name, args.trechos or 8)


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        description="Transcreve áudio em português e gera resumos em Word."
    )
    parser.add_argument("arquivos", nargs="+", type=Path, help="áudios ou arquivos TXT")
    parser.add_argument("--modelo", default="small", help="modelo Whisper (padrão: small)")
    parser.add_argument("--gpu", action="store_true", help="usar GPU NVIDIA com CUDA")
    parser.add_argument("--resumir", action="store_true", help="gerar resumo em DOCX")
    parser.add_argument("--trechos", type=int, help="limite de passagens no resumo (padrão: 8)")
    parser.add_argument("--saida", type=Path, help="pasta dos resultados")
    parser.add_argument("--formato", action="append", choices=["txt", "srt", "json"],
                        help="formato de transcrição, repetível (padrão: txt)")
    parser.add_argument("--sobrescrever", action="store_true", help="substituir resultados existentes")
    args = parser.parse_args(argv)
    if args.trechos is not None and (not args.resumir or args.trechos < 1):
        parser.error("--trechos exige --resumir e um número positivo.")

    usados = {p.resolve() for p in args.arquivos}
    planos = []
    for origem in args.arquivos:
        if origem.suffix.lower() == ".txt" and not args.resumir:
            parser.error("Para resumir uma transcrição .txt, use --resumir.")
        arquivos = destinos(origem, args.saida or origem.parent,
                            args.formato or ["txt"], args.resumir)
        for alvo in arquivos.values():
            chave = alvo.resolve()
            if chave in usados:
                parser.error(f"Conflito entre entradas ou resultados: {alvo}")
            usados.add(chave)
        planos.append((origem, arquivos))

    falhas = 0
    for i, (origem, arquivos) in enumerate(planos, 1):
        print(f"[{i}/{len(planos)}] {origem}", file=sys.stderr, flush=True)
        try:
            processar(origem, arquivos, args)
        except (ImportError, ValueError, OSError, RuntimeError) as erro:
            falhas += 1
            print(f"Erro em {origem}: {erro}", file=sys.stderr)
        else:
            for alvo in arquivos.values():
                print(alvo)
    if falhas:
        parser.exit(1, f"Falhas: {falhas} de {len(planos)} arquivo(s).\n")
