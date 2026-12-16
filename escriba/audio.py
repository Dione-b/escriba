"""Transcrição de áudio em português com Faster Whisper."""

import time
from pathlib import Path


def fmt(seg: float) -> str:
    h, r = divmod(int(seg), 3600)
    m, s = divmod(r, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def transcrever(audio: Path, modelo: str, gpu: bool) -> Path:
    from faster_whisper import WhisperModel

    device, compute = ("cuda", "float16") if gpu else ("cpu", "int8")
    print(f"Carregando modelo '{modelo}' ({device})...")
    model = WhisperModel(modelo, device=device, compute_type=compute)

    import av
    entrada = str(audio.resolve())
    if int(av.__version__.split(".")[0]) >= 19:
        import subprocess
        import numpy as np
        pcm = subprocess.check_output([
            "ffmpeg", "-v", "error", "-i", entrada, "-ac", "1",
            "-ar", "16000", "-f", "f32le", "-"
        ])
        entrada = np.frombuffer(pcm, dtype="<f4")
    segments, info = model.transcribe(
        entrada,
        language="pt",
        vad_filter=True,          # pula silêncios, acelera bastante
        beam_size=5,
    )
    total = info.duration
    saida = audio.with_suffix(".txt")
    t0 = time.monotonic()

    with saida.open("w", encoding="utf-8") as f:
        for seg in segments:
            linha = f"[{fmt(seg.start)}] {seg.text.strip()}"
            f.write(linha + "\n")
            f.flush()
            pct = 100 * seg.end / total if total else 0
            print(f"{pct:5.1f}%  {linha}")

    print(f"\nPronto em {fmt(time.monotonic() - t0)} -> {saida}")
    return saida
