#!/usr/bin/env bash
# Instala lo necesario en Mac (Apple Silicon o Intel).
# Uso, desde la carpeta del repo:   bash setup_mac.sh
#      con overlays (playwright):   bash setup_mac.sh --overlays
set -euo pipefail
cd "$(dirname "$0")"

if [[ "$(uname)" != "Darwin" ]]; then
  echo "Este script es para Mac. En Windows/Linux sigue el README."; exit 1
fi

if ! command -v brew >/dev/null 2>&1; then
  echo "Falta Homebrew. Instálalo con el comando de https://brew.sh y vuelve a correr este script."
  exit 1
fi

echo "→ Instalando Python, ffmpeg y git con Homebrew…"
brew install python ffmpeg git

echo "→ Instalando la fuente DejaVu (para captions)…"
brew install --cask font-dejavu || echo "  (no se pudo instalar DejaVu; usa Arial Bold en canal.yaml)"

echo "→ Creando entorno de Python en .venv…"
python3 -m venv .venv
# shellcheck disable=SC1091
source .venv/bin/activate
pip install --upgrade pip >/dev/null
pip install -r requirements.txt

if [[ "${1:-}" == "--overlays" ]]; then
  echo "→ Instalando playwright para renderizar overlays…"
  pip install playwright
  python -m playwright install chromium
fi

echo
python scripts/check_entorno.py
echo
echo "Cada vez que abras una terminal nueva, activa el entorno con:  source .venv/bin/activate"
