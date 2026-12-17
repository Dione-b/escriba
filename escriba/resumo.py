"""Seleção cronológica de passagens representativas."""

import re
from collections import Counter
from math import log
from pathlib import Path

PALAVRAS_COMUNS = set("""
ainda agora aí alguma algumas aquele aquela aqui assim até bem cada coisa coisas
como com da das de dela dele depois dessa desse disso do dos ela elas ele eles
então entre era essa essas esse esses esta está estão estava este eu fazer foi
gente isso isto já lá mais mas me mesmo meu minha muito na nas nem nesse nessa
no nos nossa nosso num numa não né onde os ou outra outro para pela pelo pode
por porque pra precisa qual quando que quem são se sem sendo ser seu seus sim
só sobre sua suas também tá tem ter teu teus toda todas todo todos tu tua tuas
tudo um uma umas uns vai vamos você vocês vou certo acho colocar relação
""".split())


def resumir_transcricao(
    transcricao: Path, destino: Path | None = None, limite: int = 8
) -> Path:
    """Seleciona passagens representativas de diferentes partes da transcrição."""
    from docx import Document

    texto = transcricao.read_text(encoding="utf-8-sig")
    blocos = []
    palavras = []
    inicio = ""
    for linha in texto.splitlines():
        marca = re.match(r"^\[(\d+:\d{2}:\d{2})\]\s*", linha)
        horario = marca[1] if marca else ""
        fala = linha[marca.end():] if marca else linha
        for palavra in fala.split():
            if not palavras:
                inicio = horario
            palavras.append(palavra)
            if len(palavras) >= 65 or (
                len(palavras) >= 22 and palavra.endswith((".", "!", "?"))
            ):
                blocos.append((inicio, " ".join(palavras)))
                palavras = []
    if palavras:
        blocos.append((inicio, " ".join(palavras)))
    if not blocos:
        raise ValueError("A transcrição está vazia.")

    termos = [
        Counter(t for t in re.findall(r"[^\W\d_]+", fala.lower())
                if len(t) > 2 and t not in PALAVRAS_COMUNS)
        for _, fala in blocos
    ]
    frequencia = Counter(t for bloco in termos for t in bloco)
    documento = Document()
    documento.add_heading("Resumo da transcrição", 0)
    documento.add_paragraph(transcricao.name)
    selecionados = set()
    partes = min(limite, (len(blocos) + 3) // 4)
    for parte in range(partes):
        indices = range(parte * len(blocos) // partes,
                        (parte + 1) * len(blocos) // partes)
        locais = Counter(t for i in indices for t in termos[i])
        # Favorece temas recorrentes nesta parte e específicos dela.
        def relevancia(i):
            pontos = sum(locais[t] * (1 + log(len(blocos) / frequencia[t]))
                         for t in termos[i])
            return pontos / len(blocos[i][1].split()) ** 0.5

        candidatos = [i for i in indices if blocos[i][1].casefold() not in selecionados]
        if not candidatos:
            continue
        horario, fala = blocos[max(candidatos, key=relevancia)]
        selecionados.add(fala.casefold())
        paragrafo = documento.add_paragraph()
        if horario:
            paragrafo.add_run(f"[{horario}] ").bold = True
        paragrafo.add_run(fala)

    destino = destino or transcricao.with_name(f"{transcricao.stem}_resumo.docx")
    documento.save(destino)
    return destino
