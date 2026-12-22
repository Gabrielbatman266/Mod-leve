// Atualizacao automatica: o menu baixa uma versao nova deste .so (assinada) e aqui ela e carregada no lugar desta.
// Se a versao nova fechar o jogo 3 vezes seguidas antes de completar 20 s, ela e abandonada.
#pragma once
#include <dlfcn.h>
#include <sys/stat.h>
#include <unistd.h>
#include <cstdio>
#include <cstdlib>
#include <string>

static int readInt(const std::string &p) {
    int v = 0;
    if (FILE *f = fopen(p.c_str(), "r")) { if (fscanf(f, "%d", &v) != 1) v = 0; fclose(f); }
    return v;
}
static void writeInt(const std::string &p, int v) {
    std::string t = p + ".tmp";
    if (FILE *f = fopen(t.c_str(), "w")) { fprintf(f, "%d\n", v); fclose(f); rename(t.c_str(), p.c_str()); }
}

// true = a versao baixada assumiu; esta copia nao deve fazer mais nada
static bool loadUpdate(const std::string &dir, int mine) {
    int v = readInt(dir + "/active");
    if (v <= mine || v == readInt(dir + "/bad")) return false;
    std::string so = dir + "/libmod-" + std::to_string(v) + ".so";
    if (access(so.c_str(), R_OK)) return false;
    int tries = readInt(dir + "/tries");
    if (tries >= 3) { writeInt(dir + "/bad", v); writeInt(dir + "/tries", 0); return false; }
    writeInt(dir + "/tries", tries + 1);
    if (dlopen(so.c_str(), RTLD_NOW | RTLD_LOCAL)) return true;
    writeInt(dir + "/bad", v);
    writeInt(dir + "/tries", 0);
    return false;
}

static std::string updateDir() {
    char pkg[256] = {};
    if (FILE *f = fopen("/proc/self/cmdline", "r")) { size_t n = fread(pkg, 1, sizeof pkg - 1, f); pkg[n] = 0; fclose(f); }
    std::string p = pkg;                           // a linha termina no primeiro \0
    p = p.substr(0, p.find(':'));
    return "/data/user/" + std::to_string(getuid() / 100000) + "/" + p + "/files/modleve-update";
}
