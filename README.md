# Escriba

[![Testes](https://github.com/Dione-b/escriba/actions/workflows/testes.yml/badge.svg?branch=master)](https://github.com/Dione-b/escriba/actions/workflows/testes.yml)
![Python 3.10 ou superior](https://img.shields.io/badge/Python-3.10%2B-3776AB)

O Escriba transcreve áudios em português no seu computador. Use a linha de comando para transformar mensagens do WhatsApp, entrevistas e reuniões em **texto com horários, legendas, dados JSON e resumos em Word**.

[Instalação](#instalação) · [Exemplos](#exemplos) · [Formatos de saída](#formatos-de-saída) · [Automação](#automação) · [Desenvolvimento](#desenvolvimento)

## Instalação

Os comandos abaixo usam Git, Bash e Python 3.10 ou superior com `venv`. Para transcrever áudio com PyAV 19 ou superior, instale também o FFmpeg e verifique se `ffmpeg -version` funciona no terminal.

```bash
git clone https://github.com/Dione-b/escriba.git
cd escriba
./scripts/instalar.sh
source .venv/bin/activate
escriba --help
```

O instalador cria ou reutiliza o ambiente `.venv`. Ao abrir outro terminal, execute `source .venv/bin/activate` na raiz do projeto. Se preferir usar um ambiente virtual já ativo, instale o pacote com `python -m pip install -e .`.

### Primeira transcrição

Crie a pasta `dados/` com `mkdir -p dados`, coloque uma gravação nela e ajuste o nome do arquivo no comando.

```bash
escriba "dados/reunião.ogg" --resumir --saida resultados
```

Na primeira transcrição, o [Faster Whisper](https://github.com/SYSTRAN/faster-whisper) baixa o modelo escolhido. Reserve cerca de 500 MB para o modelo padrão (`small`). O Escriba processa a gravação localmente e cria a pasta de destino.

```text
resultados/
├── reunião.txt
└── reunião_resumo.docx
```

O TXT contém uma fala por linha, como `[00:03:12] Vamos revisar o orçamento.` O Word reúne passagens da transcrição em ordem cronológica para facilitar a consulta à gravação.

## Exemplos

| Objetivo | Comando |
| --- | --- |
| Transcrever para TXT ao lado do áudio | `escriba entrevista.mp3` |
| Gerar apenas legendas | `escriba aula.m4a --formato srt` |
| Exportar texto e JSON | `escriba palestra.wav --formato txt --formato json` |
| Resumir uma transcrição existente | `escriba entrevista.txt --resumir --trechos 4` |
| Usar outro modelo | `escriba palestra.wav --modelo medium` |
| Usar GPU NVIDIA com CUDA configurado | `escriba palestra.wav --gpu` |

Por padrão, o Escriba usa a CPU e filtra silêncios. Modelos maiores podem melhorar a precisão e exigir mais memória.

O atalho `./resumir-whatsapp.sh "meu áudio.ogg"` usa o ambiente criado pelo instalador e inclui `--resumir`. Com o ambiente ativo, `python app.py` aceita os mesmos argumentos de `escriba`.

### Testar sem áudio

Para experimentar o resumo sem baixar um modelo, use um arquivo de texto em UTF-8.

```bash
mkdir -p dados
(set -C; echo '[00:03:12] Vamos revisar o orçamento.' > dados/exemplo.txt)
escriba dados/exemplo.txt --resumir --saida resultados
```

Abra `resultados/exemplo_resumo.docx` para conferir o trecho e o horário. Entradas TXT exigem `--resumir` e geram apenas DOCX. O texto também pode vir sem horários.

### Processar várias gravações

O comando abaixo reutiliza o modelo para todos os arquivos OGG da pasta e gera quatro arquivos por gravação.

```bash
escriba dados/*.ogg --saida resultados/lote \
  --formato txt --formato srt --formato json \
  --resumir --trechos 5
```

## Formatos de saída

| Formato | Como gerar | Conteúdo |
| --- | --- | --- |
| TXT | Padrão ou `--formato txt` | Texto com horário inicial de cada fala |
| SRT | `--formato srt` | Legendas numeradas com tempos de entrada e saída com precisão de milissegundos |
| JSON | `--formato json` | Lista de trechos com tempos em segundos e texto em UTF-8 |
| DOCX | `--resumir` | Resumo com até oito passagens por padrão |

Ao usar `--formato`, o Escriba exporta somente os formatos de transcrição solicitados. Repita a opção para combiná-los. O resumo em Word é independente dessa seleção.

Exemplo de um trecho em JSON

```json
[
  {
    "inicio": 192.0,
    "fim": 194.5,
    "texto": "Vamos revisar o orçamento."
  }
]
```

### Como o resumo funciona

O resumo é **extrativo**. O Escriba divide a transcrição em partes, identifica palavras relevantes em cada uma e seleciona passagens do próprio texto. Ele evita repetir passagens idênticas e preserva os horários disponíveis.

Use `--trechos` com um número inteiro positivo para definir o máximo de passagens. Gravações curtas ou repetitivas podem gerar menos trechos. Revise o documento antes de usá-lo como ata.

## Automação

O Escriba escreve os caminhos gerados na saída padrão (`stdout`), um por linha. O progresso e os erros vão para `stderr`. Os nomes dos arquivos aparecem no terminal. As falas ficam nos resultados.

| Código de saída | Significado |
| --- | --- |
| 0 | Todas as entradas foram processadas |
| 1 | Uma ou mais entradas falharam. O lote continua após erros individuais |
| 2 | Argumentos inválidos ou conflito de caminhos detectado antes de iniciar o lote |

### Proteção de arquivos

- **Resultados existentes** — Escolha outra pasta com `--saida` ou use `--sobrescrever` para substituí-los intencionalmente.
- **Nomes repetidos** — Se `aula.mp3` e `aula.wav` gerarem o mesmo `aula.txt`, o Escriba recusa o lote. Renomeie uma das entradas ou execute os comandos com destinos diferentes.
- **Falhas de gravação** — O Escriba prepara os resultados de cada entrada em uma pasta temporária. A publicação é atômica por arquivo. Uma falha de disco nessa etapa pode deixar parte do conjunto atualizada. Sem `--sobrescrever`, o destino precisa aceitar links físicos.
- **Privacidade** — O Git ignora as pastas `dados/` e `resultados/` e as extensões de saída. Confira `git status` antes de compartilhar alterações.

## Desenvolvimento

Execute a suíte de testes com o ambiente virtual ativo. Os testes dispensam o download de modelos.

```bash
python -m unittest discover -s tests -v
```

| Módulo | Responsabilidade |
| --- | --- |
| [cli.py](escriba/cli.py) | Argumentos, execução em lote e códigos de saída |
| [audio.py](escriba/audio.py) | Decodificação, carregamento do modelo e transcrição |
| [exportar.py](escriba/exportar.py) | Geração de TXT, SRT e JSON |
| [resumo.py](escriba/resumo.py) | Seleção de passagens e criação do DOCX |
| [arquivos.py](escriba/arquivos.py) | Destinos, arquivos temporários e proteção contra sobrescrita |

O [GitHub Actions](.github/workflows/testes.yml) valida a instalação, a interface de terminal, os testes e a sintaxe dos scripts com Python 3.10 e 3.12. Também gera e lê um DOCX fora do repositório para verificar o pacote instalado.
