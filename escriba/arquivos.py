"""Planejamento e publicação de arquivos sem expor resultados parciais."""

import os
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory


def destinos(origem: Path, pasta: Path, formatos: list[str], resumo: bool):
    arquivos = {}
    if origem.suffix.lower() != ".txt":
        for formato in formatos:
            arquivos[formato] = pasta / f"{origem.stem}.{formato}"
    if resumo:
        arquivos["docx"] = pasta / f"{origem.stem}_resumo.docx"
    return arquivos


@contextmanager
def preparar(arquivos: dict[str, Path], substituir: bool):
    """Gera tudo antes de publicar. Cada troca de arquivo é atômica."""
    pasta = next(iter(arquivos.values())).parent
    pasta.mkdir(parents=True, exist_ok=True)
    for alvo in arquivos.values():
        if alvo.is_symlink() or (alvo.exists() and not alvo.is_file()):
            raise ValueError(f"Destino inválido: {alvo}")
        if alvo.exists() and not substituir:
            raise FileExistsError(f"{alvo} já existe. Use --sobrescrever ou --saida.")
    with TemporaryDirectory(dir=pasta) as tmp:
        yield Path(tmp)
        for alvo in arquivos.values():
            fonte = Path(tmp) / alvo.name
            if substituir:
                fonte.replace(alvo)
            else:
                # Evita substituir um arquivo criado durante a transcrição.
                os.link(fonte, alvo)
