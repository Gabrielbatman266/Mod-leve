#!/usr/bin/env bash
# Compila o libmodleve.so. Precisa de: ANDROID_NDK, ANDROID_JAR e D8 (caminhos).
set -euo pipefail
cd "$(dirname "$0")"
rm -rf build && mkdir -p build/classes build/dex out
javac -nowarn --release 8 -cp "$ANDROID_JAR" -d build/classes java/com/modleve/*.java
"$D8" --release --min-api 23 --lib "$ANDROID_JAR" --output build/dex $(find build/classes -name '*.class')
# herois e mapas que vao dentro do programa: aparecem sem internet e antes de chegar na main
python3 - <<'FIM'
import pathlib, zipfile
with zipfile.ZipFile('build/packs.zip', 'w', zipfile.ZIP_DEFLATED) as z:
    for h in ('guardiao', 'engenheiro'):
        for f in sorted(pathlib.Path('packs', h).iterdir()):
            if f.suffix in ('.txt', '.png'): z.writestr(zipfile.ZipInfo(f'{h}/{f.name}'), f.read_bytes(), zipfile.ZIP_DEFLATED)
    for m in ('cerejeiras', 'oasis'):
        for f in ('mapa.txt', 'chao.png', 'coisas.png', 'capa.png'): z.writestr(zipfile.ZipInfo(f'mapa-{m}/{f}'), pathlib.Path('mapas', m, f).read_bytes(), zipfile.ZIP_DEFLATED)
FIM
CXX="$ANDROID_NDK/toolchains/llvm/prebuilt/linux-x86_64/bin/aarch64-linux-android23-clang++"
"$CXX" -std=c++17 -O2 -DMOD_VERSION="$(cat VERSION)" -Wall -Wextra -Wno-unused-parameter -fPIC -fvisibility=hidden -shared -static-libstdc++ \
  -Wl,-soname,libmodleve.so -Wl,-z,max-page-size=16384 -Wl,--no-undefined -Wl,--exclude-libs,ALL -s \
  jni/main.cpp jni/dex.S -llog -ldl -o out/libmodleve.so
ls -la out
