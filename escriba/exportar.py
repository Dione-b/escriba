"""Exportadores de transcrição."""

import json
from dataclasses import asdict
from pathlib import Path

from .audio import Trecho


def fmt(seg: float) -> str:
    h, r = divmod(int(seg), 3600)
    m, s = divmod(r, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def tempo_srt(seg: float) -> str:
    segundos, ms = divmod(round(seg * 1000), 1000)
    return f"{fmt(segundos)},{ms:03d}"


def exportar(trechos: list[Trecho], destino: Path) -> None:
    with destino.open("w", encoding="utf-8") as arquivo:
        if destino.suffix == ".json":
            json.dump([asdict(t) for t in trechos], arquivo, ensure_ascii=False, indent=2)
            arquivo.write("\n")
            return
        for i, t in enumerate(trechos, 1):
            if destino.suffix == ".srt":
                arquivo.write(f"{i}\n{tempo_srt(t.inicio)} --> {tempo_srt(t.fim)}\n{t.texto}\n\n")
            else:
                arquivo.write(f"[{fmt(t.inicio)}] {t.texto}\n")
