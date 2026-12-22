#!/usr/bin/env bash
# Compila, assina e prepara update/ para publicar. Uso: CHAVE=arquivo.jks SENHA=... tools/publica.sh "O que mudou"
# Antes, aumente o numero em VERSION. Depois, faca commit e push. A chave nunca vai para o repositorio.
set -euo pipefail
cd "$(dirname "$0")/.."
./build.sh
tools/lista.sh
mkdir -p update && cp out/libmodleve.so update/
printf '%s\n%s\n%s\n%s\n' "$(cat VERSION)" "$(stat -c %s update/libmodleve.so)" "$(sha256sum update/libmodleve.so | cut -d' ' -f1)" "${JOGO:-859}" > build/dados
sig=$(openssl dgst -sha256 -sign <(openssl pkcs12 -in "$CHAVE" -nocerts -nodes -passin "pass:$SENHA" 2>/dev/null) build/dados | base64 -w0)
{ cat build/dados; echo "$sig"; echo "$1"; } > update/latest.txt
