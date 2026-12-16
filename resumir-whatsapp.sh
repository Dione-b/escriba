#!/usr/bin/env bash
set -euo pipefail
raiz="$(cd -- "$(dirname -- "$0")" && pwd)"
if (( $# == 0 )); then
    echo "Uso: $0 ARQUIVO [--modelo small] [--gpu]" >&2
    exit 2
fi
if [[ ! -x "$raiz/.venv/bin/python" ]]; then
    echo "Execute scripts/instalar.sh na raiz do projeto." >&2
    exit 1
fi
exec "$raiz/.venv/bin/python" -u "$raiz/app.py" --resumir "$@"
