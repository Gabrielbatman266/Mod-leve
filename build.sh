#!/usr/bin/env bash
# Compila o libmodleve.so. Precisa de: ANDROID_NDK, ANDROID_JAR e D8 (caminhos).
set -euo pipefail
cd "$(dirname "$0")"
rm -rf build && mkdir -p build/classes build/dex out
javac -nowarn --release 8 -cp "$ANDROID_JAR" -d build/classes java/com/modleve/*.java
"$D8" --release --min-api 23 --lib "$ANDROID_JAR" --output build/dex $(find build/classes -name '*.class')
CXX="$ANDROID_NDK/toolchains/llvm/prebuilt/linux-x86_64/bin/aarch64-linux-android23-clang++"
"$CXX" -std=c++17 -O2 -DMOD_VERSION="$(cat VERSION)" -Wall -Wextra -Wno-unused-parameter -fPIC -fvisibility=hidden -shared -static-libstdc++ \
  -Wl,-soname,libmodleve.so -Wl,-z,max-page-size=16384 -Wl,--no-undefined -Wl,--exclude-libs,ALL -s \
  jni/main.cpp jni/dex.S -llog -ldl -o out/libmodleve.so
ls -la out
