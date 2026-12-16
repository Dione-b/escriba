# Escriba

[![Testes](https://github.com/Dione-b/escriba/actions/workflows/testes.yml/badge.svg)](https://github.com/Dione-b/escriba/actions/workflows/testes.yml)

Transcreva gravações em português no seu computador e gere um resumo em Word com os horários dos trechos selecionados. Funciona com áudios do WhatsApp, entrevistas e reuniões.

## Início rápido

Use Python 3.10 ou superior com `venv`, Bash e FFmpeg disponível no PATH. Com PyAV 19 ou superior, o Escriba usa o executável `ffmpeg` para decodificar o áudio.

```bash
git clone https://github.com/Dione-b/escriba.git
cd escriba
./scripts/instalar.sh
source .venv/bin/activate
escriba "reunião.ogg" --resumir
```

O instalador cria ou reutiliza o ambiente `.venv` e instala o pacote em modo editável. Se você já usa outro ambiente virtual, execute `python -m pip install -e .` nele.

Na primeira transcrição, o [Faster Whisper](https://github.com/SYSTRAN/faster-whisper) baixa o modelo escolhido. Reserve cerca de 500 MB para o modelo padrão (`small`). O processamento é local. Para resumir um TXT, você pode pular o download do modelo.

## Uso

| Objetivo | Comando |
| --- | --- |
| Transcrever para TXT | `escriba entrevista.mp3` |
| Transcrever e resumir | `escriba aula.m4a --resumir` |
| Resumir texto existente em UTF-8 | `escriba entrevista.txt --resumir` |
| Escolher outro modelo | `escriba palestra.wav --modelo medium` |
| Usar GPU NVIDIA com CUDA configurado | `escriba palestra.wav --gpu` |
| Consultar opções | `escriba --help` |

Por padrão, o Escriba usa CPU e filtra silêncios. Modelos maiores podem melhorar a precisão e exigem mais memória. Para executar sem ativar o ambiente criado pelo instalador, use `./resumir-whatsapp.sh "meu áudio.ogg"`. O script agora recebe o arquivo como argumento. A chamada original `python app.py` aceita os mesmos argumentos de `escriba`.

## Resultados

Ao executar `escriba reunião.ogg --resumir`, você encontra dois arquivos na pasta da gravação.

- **reunião.txt** contém um trecho por linha, como `[00:03:12] Vamos revisar o orçamento.`
- **reunião_resumo.docx** reúne até oito passagens em ordem cronológica, com horários quando disponíveis.

O resumo é extrativo. O Escriba divide o texto em partes e escolhe uma passagem de cada uma com base nas palavras recorrentes e específicas daquela parte. Revise a transcrição antes de usar o documento como ata.

**Atenção** — Uma nova execução pode sobrescrever resultados com o mesmo nome. O terminal também exibe as falas. Guarde arquivos privados em `dados/`, pasta ignorada pelo Git, e evite compartilhar logs com conteúdo sensível.

## Desenvolvimento

Com o ambiente virtual ativo, execute os testes sem baixar modelos.

```bash
python -m unittest discover -s tests -v
```

O pacote separa os argumentos de terminal (`escriba/cli.py`), a transcrição (`escriba/audio.py`) e a seleção de trechos e exportação para Word (`escriba/resumo.py`). O GitHub Actions verifica a instalação, a interface de terminal, os testes e a sintaxe dos scripts em cada push e pull request.
