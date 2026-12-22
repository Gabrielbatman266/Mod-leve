#!/usr/bin/env bash
# Refaz packs/lista.txt (o que o jogo baixa). Rode sempre que mudar algo em packs/.
set -euo pipefail
cd "$(dirname "$0")/../packs"
while read -r id; do [ -n "$id" ] && sha256sum "$id"/*.txt "$id"/*.png | sed 's/  / /'; done < index.txt > lista.txt
