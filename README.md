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

## Lotes, legendas e integrações

Para processar todas as gravações OGG de uma pasta, reutilizar o modelo e guardar os resultados separadamente, execute:

```bash
escriba dados/*.ogg --saida resultados --resumir --trechos 5 \
  --formato txt --formato srt --formato json
```

Cada opção `--formato` inclui um formato na saída. Sem essa opção, o padrão é TXT. Ao pedir apenas SRT e DOCX, por exemplo, o TXT intermediário é descartado. Entradas TXT geram apenas DOCX e exigem `--resumir`.

| Arquivo | Conteúdo |
| --- | --- |
| TXT | Fala com horário inicial em horas, minutos e segundos |
| SRT | Legendas numeradas com início e fim em milissegundos |
| JSON | Lista de objetos com `inicio` e `fim` em segundos e `texto` em UTF-8 |
| DOCX | Resumo extrativo com até oito passagens por padrão |

O limite de `--trechos` é um máximo. O resumo pode ser menor quando a gravação é curta ou contém passagens repetidas. As legendas seguem os segmentos do modelo e podem precisar de ajustes de leitura.

## Resultados

Ao executar `escriba reunião.ogg --resumir`, você encontra dois arquivos na pasta da gravação.

- **reunião.txt** contém um trecho por linha, como `[00:03:12] Vamos revisar o orçamento.`
- **reunião_resumo.docx** reúne as passagens em ordem cronológica, com horários quando disponíveis.

O resumo é extrativo. O Escriba divide o texto em partes e escolhe uma passagem de cada uma com base nas palavras recorrentes e específicas daquela parte. Revise a transcrição antes de usar o documento como ata.

## Proteção de arquivos e automação

Por padrão, o Escriba preserva arquivos existentes. Escolha outra pasta com `--saida` ou use `--sobrescrever` para substituir resultados. O programa gera todos os arquivos de cada entrada em uma pasta temporária antes de publicá-los. A publicação é atômica por arquivo. Uma falha de disco durante a publicação pode deixar apenas parte do conjunto atualizado. Sem `--sobrescrever`, o sistema de arquivos precisa aceitar links físicos.

Se duas entradas gerarem o mesmo destino, o lote é recusado antes de começar. Em caso de erro de leitura ou transcrição de uma entrada, o programa continua com as demais. A saída padrão lista os caminhos gerados, um por linha. O progresso e os erros vão para a saída de erro. Os nomes dos arquivos aparecem no terminal, mas as falas ficam nos resultados.

| Código de saída | Significado |
| --- | --- |
| 0 | Todas as entradas foram processadas |
| 1 | Uma ou mais entradas falharam |
| 2 | Argumentos inválidos ou conflito de caminhos |

Guarde materiais privados em `dados/` e resultados em `resultados/`. O Git ignora essas pastas e as extensões de saída, inclusive JSON.

## Desenvolvimento

Com o ambiente virtual ativo, execute os testes sem baixar modelos.

```bash
python -m unittest discover -s tests -v
```

O pacote separa os argumentos de terminal (`escriba/cli.py`), a transcrição (`escriba/audio.py`) e a seleção de trechos e exportação para Word (`escriba/resumo.py`). O GitHub Actions verifica a instalação, a interface de terminal, os testes e a sintaxe dos scripts em cada push e pull request.
