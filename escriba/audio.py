"""Transcrição de áudio em português com Faster Whisper."""

import subprocess
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path


@dataclass(frozen=True)
class Trecho:
    inicio: float
    fim: float
    texto: str


@lru_cache(maxsize=1)
def carregar(modelo: str, gpu: bool):
    from faster_whisper import WhisperModel

    device, compute = ("cuda", "float16") if gpu else ("cpu", "int8")
    return WhisperModel(modelo, device=device, compute_type=compute)


def decodificar(audio: Path):
    import av
    import numpy as np

    entrada = str(audio.resolve())
    if int(av.__version__.split(".")[0]) < 19:
        return entrada
    try:
        pcm = subprocess.check_output([
            "ffmpeg", "-nostdin", "-v", "error", "-i", entrada,
            "-ac", "1", "-ar", "16000", "-f", "f32le", "-"
        ])
    except FileNotFoundError as erro:
        raise RuntimeError("Instale o FFmpeg e confira o PATH.") from erro
    except subprocess.CalledProcessError as erro:
        raise ValueError("O FFmpeg não conseguiu decodificar o áudio.") from erro
    return np.frombuffer(pcm, dtype="<f4")


def transcrever(audio: Path, modelo: str, gpu: bool) -> list[Trecho]:
    entrada = decodificar(audio)
    model = carregar(modelo, gpu)
    segmentos, _ = model.transcribe(
        entrada, language="pt", vad_filter=True, beam_size=5
    )
    trechos = [
        Trecho(float(s.start), float(s.end), s.text.strip())
        for s in segmentos if s.text.strip()
    ]
    if not trechos:
        raise ValueError("Nenhuma fala detectada.")
    return trechos
