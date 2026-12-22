// Mod Leve - 20 Minutes Till Dawn (6.9, arm64)
// Nao altera codigo do jogo na memoria: troca o ponteiro de GameController.Update
// por um nosso (que chama o original) e usa as proprias funcoes do jogo.
#include <jni.h>
#include <dlfcn.h>
#include <pthread.h>
#include <unistd.h>
#include <android/log.h>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <mutex>
#include <string>
#include <vector>

#define LOG(...) __android_log_print(ANDROID_LOG_INFO, "ModLeve", __VA_ARGS__)

extern "C" const unsigned char menu_dex[];
extern "C" const unsigned char menu_dex_end[];

// ---------------------------------------------------------------- il2cpp API
typedef void *Obj;
typedef void *Klass;
typedef void *Field;
struct Method { void *methodPointer; void *virtualMethodPointer; void *invoker; };  // inicio de MethodInfo (metadata v31)

#define API(X) \
  X(void *, il2cpp_get_corlib, ()) \
  X(void *, il2cpp_domain_get, ()) \
  X(void *, il2cpp_thread_attach, (void *)) \
  X(void, il2cpp_thread_detach, (void *)) \
  X(void **, il2cpp_domain_get_assemblies, (void *, size_t *)) \
  X(void *, il2cpp_assembly_get_image, (void *)) \
  X(const char *, il2cpp_image_get_name, (void *)) \
  X(Klass, il2cpp_class_from_name, (void *, const char *, const char *)) \
  X(Method *, il2cpp_class_get_methods, (Klass, void **)) \
  X(const char *, il2cpp_method_get_name, (Method *)) \
  X(uint32_t, il2cpp_method_get_param_count, (Method *)) \
  X(void *, il2cpp_method_get_param, (Method *, uint32_t)) \
  X(Klass, il2cpp_class_from_type, (void *)) \
  X(const char *, il2cpp_class_get_name, (Klass)) \
  X(Field, il2cpp_class_get_field_from_name, (Klass, const char *)) \
  X(void, il2cpp_field_get_value, (Obj, Field, void *)) \
  X(void, il2cpp_field_static_get_value, (Field, void *)) \
  X(void, il2cpp_runtime_class_init, (Klass)) \
  X(void *, il2cpp_class_get_type, (Klass)) \
  X(Obj, il2cpp_type_get_object, (void *)) \
  X(Obj, il2cpp_runtime_invoke, (Method *, void *, void **, Obj *)) \
  X(void *, il2cpp_object_unbox, (Obj)) \
  X(Klass, il2cpp_object_get_class, (Obj)) \
  X(Obj, il2cpp_string_new, (const char *)) \
  X(int32_t, il2cpp_string_length, (Obj)) \
  X(uint16_t *, il2cpp_string_chars, (Obj)) \
  X(uint32_t, il2cpp_array_length, (Obj)) \
  X(uint32_t, il2cpp_array_object_header_size, ()) \
  X(uintptr_t, il2cpp_gchandle_new, (Obj, bool)) \
  X(uintptr_t, il2cpp_gchandle_new_weakref, (Obj, bool)) \
  X(Obj, il2cpp_gchandle_get_target, (uintptr_t)) \
  X(void, il2cpp_gchandle_free, (uintptr_t))
#define X(r, n, a) static r(*n) a;
API(X)
#undef X

// ---------------------------------------------------------------- classes, metodos e campos
#define CS "Assembly-CSharp.dll"
#define UC "UnityEngine.CoreModule.dll"
#define UJ "UnityEngine.AndroidJNIModule.dll"

#define CLASSES(C) \
  C(GameController, CS, "flanne.Core", "GameController") \
  C(PauseController, CS, "flanne.Core", "PauseController") \
  C(PlayerController, CS, "flanne", "PlayerController") \
  C(StatsHolder, CS, "flanne", "StatsHolder") \
  C(StatMod, CS, "flanne", "StatMod") \
  C(BoolToggle, CS, "flanne", "BoolToggle") \
  C(Health, CS, "flanne", "Health") \
  C(Gun, CS, "flanne", "Gun") \
  C(GunData, CS, "flanne", "GunData") \
  C(GunEvolution, CS, "flanne", "GunEvolution") \
  C(Ammo, CS, "flanne", "Ammo") \
  C(CharacterData, CS, "flanne", "CharacterData") \
  C(PlayerXP, CS, "flanne.Player", "PlayerXP") \
  C(PlayerPerks, CS, "flanne.PerkSystem", "PlayerPerks") \
  C(Powerup, CS, "flanne", "Powerup") \
  C(PowerupGenerator, CS, "flanne", "PowerupGenerator") \
  C(PowerupPoolProfile, CS, "flanne", "PowerupPoolProfile") \
  C(PowerupTreePoolProfile, CS, "flanne", "PowerupTreePoolProfile") \
  C(GameTimer, CS, "flanne", "GameTimer") \
  C(BaseStaticData, CS, "", "BaseStaticData") \
  C(UObject, UC, "UnityEngine", "Object") \
  C(Resources, UC, "UnityEngine", "Resources") \
  C(Time, UC, "UnityEngine", "Time") \
  C(GameObject, UC, "UnityEngine", "GameObject") \
  C(Transform, UC, "UnityEngine", "Transform") \
  C(AndroidJNI, UJ, "UnityEngine", "AndroidJNI")
#define C(v, img, ns, n) static Klass k##v;
CLASSES(C)
#undef C

// F(classe, metodo, n. de parametros, tipo do 1o parametro ou "")
#define METHODS(F) \
  F(GameController, Update, 0, "") \
  F(PlayerController, ApplyPowerup, 1, "Powerup") \
  F(StatsHolder, get_Item, 1, "StatType") \
  F(StatMod, AddFlatBonus, 1, "Int32") \
  F(StatMod, AddMultiplierBonus, 1, "Single") \
  F(StatMod, Modify, 1, "Single") \
  F(BoolToggle, Flip, 0, "") \
  F(BoolToggle, UnFlip, 0, "") \
  F(Health, Heal, 1, "Int32") \
  F(Health, AutoKill, 1, "Boolean") \
  F(Health, get_IsPlayer, 0, "") \
  F(Health, get_HP, 0, "") \
  F(Health, get_maxHP, 0, "") \
  F(Health, set_maxHP, 1, "Int32") \
  F(Gun, get_gunData, 0, "") \
  F(Gun, LoadGun, 1, "GunData") \
  F(GunEvolution, get_nameString, 0, "") \
  F(GunEvolution, get_description, 0, "") \
  F(Ammo, Reload, 0, "") \
  F(PlayerXP, GmLvUp, 2, "Object") \
  F(PlayerXP, get_level, 0, "") \
  F(PlayerPerks, Equip, 1, "GunEvolution") \
  F(Powerup, get_nameString, 0, "") \
  F(PowerupGenerator, RemoveFromPool, 2, "Powerup") \
  F(PowerupGenerator, RemoveFromDevilPool, 1, "Powerup") \
  F(PowerupGenerator, RemoveFromCharacterPool, 1, "Powerup") \
  F(PowerupGenerator, GetTakenPowerups, 0, "") \
  F(GameTimer, FastForward, 1, "Single") \
  F(GameTimer, SetTimer, 1, "Single") \
  F(GameTimer, get_timer, 0, "") \
  F(BaseStaticData, get_nameString, 0, "") \
  F(BaseStaticData, get_description, 0, "") \
  F(UObject, get_name, 0, "") \
  F(UObject, FindObjectsOfType, 1, "Type") \
  F(Resources, FindObjectsOfTypeAll, 1, "Type") \
  F(Time, get_timeScale, 0, "") \
  F(Time, set_timeScale, 1, "Single") \
  F(GameObject, FindGameObjectWithTag, 1, "String") \
  F(GameObject, get_transform, 0, "") \
  F(Transform, set_localScale, 1, "Vector3") \
  F(AndroidJNI, GetJavaVM, 0, "")
#define F(K, M, n, t) static Method *m##K##_##M;
METHODS(F)
#undef F

#define FIELDS(D) \
  D(GameController, player) D(GameController, playerHealth) D(GameController, playerXP) \
  D(GameController, powerupGenerator) \
  D(PauseController, isPaused) \
  D(PlayerController, stats) D(PlayerController, gun) D(PlayerController, ammo) \
  D(PlayerController, loadedCharacter) D(PlayerController, playerSprite) D(PlayerController, playerPerks) \
  D(StatMod, _multiplierBonus) \
  D(Health, isInvincible) D(Ammo, infiniteAmmo) D(PlayerXP, xpMultiplier) \
  D(CharacterData, startHP) D(GunData, gunEvolutions) \
  D(Powerup, isRepeatable) \
  D(PowerupGenerator, powerupTreePoolProfile) D(PowerupGenerator, profile) \
  D(PowerupGenerator, devilDealProfile) D(PowerupGenerator, characterPool) \
  D(PowerupPoolProfile, powerupPool) D(PowerupTreePoolProfile, powerupPoolProfile) \
  D(GameTimer, SharedInstance)
#define D(K, M) static Field f##K##_##M;
FIELDS(D)
#undef D

static std::string gMissing;   // o que nao foi encontrado (aparece no menu)

static Method *findMethod(Klass k, const char *name, uint32_t argc, const char *p0) {
    void *it = nullptr;
    while (Method *m = il2cpp_class_get_methods(k, &it)) {
        if (strcmp(il2cpp_method_get_name(m), name) || il2cpp_method_get_param_count(m) != argc) continue;
        if (argc && *p0 && strcmp(il2cpp_class_get_name(il2cpp_class_from_type(il2cpp_method_get_param(m, 0))), p0)) continue;
        return m;
    }
    return nullptr;
}

static void *image(const char *name) {
    size_t n = 0;
    void **a = il2cpp_domain_get_assemblies(il2cpp_domain_get(), &n);
    for (size_t i = 0; i < n; i++) {
        void *img = il2cpp_assembly_get_image(a[i]);
        if (img && !strcmp(il2cpp_image_get_name(img), name)) return img;
    }
    return nullptr;
}

static void resolveAll() {
    auto miss = [](const std::string &s) { LOG("nao encontrado: %s", s.c_str()); gMissing += s + " "; };
#define C(v, img, ns, n) if (void *i = image(img)) k##v = il2cpp_class_from_name(i, ns, n); if (!k##v) miss(n);
    CLASSES(C)
#undef C
#define F(K, M, n, t) if (k##K) m##K##_##M = findMethod(k##K, #M, n, t); if (!m##K##_##M) miss(#K "." #M);
    METHODS(F)
#undef F
#define D(K, M) if (k##K) f##K##_##M = il2cpp_class_get_field_from_name(k##K, #M); if (!f##K##_##M) miss(#K "." #M);
    FIELDS(D)
#undef D
}

// ---------------------------------------------------------------- chamadas seguras
static Obj call(Method *m, Obj self, void **args = nullptr) {
    if (!m) return nullptr;
    Obj ex = nullptr;
    Obj r = il2cpp_runtime_invoke(m, self, args, &ex);
    if (ex) { LOG("excecao em %s", il2cpp_method_get_name(m)); return nullptr; }
    return r;
}
template <class T> static T callV(Method *m, Obj self, T def, void **args = nullptr) {
    Obj r = call(m, self, args);
    return r ? *(T *)il2cpp_object_unbox(r) : def;
}
static void callF(Method *m, Obj self, float v) { void *a[] = {&v}; call(m, self, a); }
static void callI(Method *m, Obj self, int32_t v) { void *a[] = {&v}; call(m, self, a); }
static void callO(Method *m, Obj self, Obj v) { void *a[] = {v}; call(m, self, a); }
template <class T> static T get(Obj o, Field f) {
    T v{};
    if (o && f) il2cpp_field_get_value(o, f, &v);
    return v;
}
template <class T> static T getStatic(Klass k, Field f) {
    T v{};
    if (k && f) { il2cpp_runtime_class_init(k); il2cpp_field_static_get_value(f, &v); }
    return v;
}
static std::u16string str(Obj s) {
    if (!s) return u"";
    return std::u16string((const char16_t *)il2cpp_string_chars(s), il2cpp_string_length(s));
}
static std::vector<Obj> arr(Obj a, int limit = -1) {
    std::vector<Obj> v;
    if (!a) return v;
    uint32_t n = il2cpp_array_length(a);
    if (limit >= 0 && (uint32_t)limit < n) n = limit;
    Obj *d = (Obj *)((char *)a + il2cpp_array_object_header_size());
    for (uint32_t i = 0; i < n; i++) if (d[i]) v.push_back(d[i]);
    return v;
}
static std::vector<Obj> list(Obj l) {   // List<T> de objetos
    if (!l) return {};
    Klass k = il2cpp_object_get_class(l);
    Field fi = il2cpp_class_get_field_from_name(k, "_items"), fs = il2cpp_class_get_field_from_name(k, "_size");
    if (!fi || !fs) return {};
    return arr(get<Obj>(l, fi), get<int32_t>(l, fs));
}
static bool has(const std::vector<Obj> &v, Obj o) { for (Obj x : v) if (x == o) return true; return false; }
static Obj typeOf(Klass k) { return k ? il2cpp_type_get_object(il2cpp_class_get_type(k)) : nullptr; }

// ---------------------------------------------------------------- estado vindo do menu
enum { STATS = 23, V_XP = 23, V_SPEED = 24, V_COUNT = 25 };       // 0..22 = StatType do jogo
enum { T_GOD, T_AMMO, T_ONEHIT, T_FREEZE, T_COUNT };
enum { A_HEAL = 1, A_KILL, A_LEVEL, A_FORWARD, A_POWERUP, A_ALL, A_GUN, A_EVO };
enum { CAT_TREE, CAT_HERO, CAT_DEVIL, CAT_OTHER };
enum { S_FIRE = 0, S_AMMO = 2, S_DAMAGE = 3, S_PROJ = 6, S_BOUNCE = 13, S_PIERCE = 14, S_MAXHP = 15, S_SIZE = 16, S_PICKUP = 17, S_VISION = 18 };

static std::atomic<float> gVal[V_COUNT];
static std::atomic<bool> gTog[T_COUNT];
struct Action { int id, arg; };
static std::mutex gMx;
static std::vector<Action> gQueue;
static std::u16string gList[3], gStatus;
static std::atomic<int> gVersion{0};
static std::atomic<int64_t> gBeat{0};

static bool isFlat(int s) { return s == S_AMMO || s == S_PROJ || s == S_BOUNCE || s == S_PIERCE || s == S_MAXHP; }
static int64_t nowMs() { timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1000LL + t.tv_nsec / 1000000; }

// ---------------------------------------------------------------- estado da partida (so na thread do jogo)
struct Entry { uintptr_t h; int cat; bool repeat; int count; std::u16string name, desc; };
static uintptr_t gRun = 0;                 // referencia fraca ao StatsHolder da partida atual
static float gMul[STATS + 1];              // quanto NOS somamos em cada estatistica (+1 = XP)
static int gFlat[STATS];
static bool gGodOn, gAmmoOn, gFreezeOn;
static float gFrozenAt, gSpeedSet = 1;
static std::vector<Entry> gPow, gGuns, gEvos;
static Obj gEvoGun;
static int gLevelUps, gLevelWait, gFrame;
static std::vector<int> gApply;

static void freeList(std::vector<Entry> &v) { for (auto &e : v) il2cpp_gchandle_free(e.h); v.clear(); }

static std::u16string clean(std::u16string s) {
    for (auto &c : s) if (c == u'\t' || c == u'\n' || c == u'\r') c = u' ';
    return s;
}
static std::u16string num(long v) { std::string s = std::to_string(v); return std::u16string(s.begin(), s.end()); }

static void publish(int which, const std::vector<Entry> &v) {
    std::u16string s;
    for (size_t i = 0; i < v.size(); i++)
        s += num(i) + u"\t" + num(v[i].cat) + u"\t" + num(v[i].count) + u"\t" + num(v[i].repeat) + u"\t" + v[i].name + u"\t" + v[i].desc + u"\n";
    { std::lock_guard<std::mutex> l(gMx); gList[which] = s; }
    gVersion++;
}

// a descricao e virtual: procura a versao da classe concreta do upgrade
static std::u16string powerupDesc(Obj p) {
    for (Klass k = il2cpp_object_get_class(p); k;) {
        if (Method *m = findMethod(k, "get_description", 0, "")) return str(call(m, p));
        if (k == kPowerup) break;
        k = kPowerup;
    }
    return u"";
}

static void buildPowerups(Obj gen) {
    freeList(gPow);
    auto pool = [](Obj prof) { return list(get<Obj>(prof, fPowerupPoolProfile_powerupPool)); };
    auto tree = pool(get<Obj>(gen, fPowerupGenerator_profile));
    for (Obj o : pool(get<Obj>(get<Obj>(gen, fPowerupGenerator_powerupTreePoolProfile), fPowerupTreePoolProfile_powerupPoolProfile)))
        if (!has(tree, o)) tree.push_back(o);
    auto hero = list(get<Obj>(gen, fPowerupGenerator_characterPool));
    auto devil = pool(get<Obj>(gen, fPowerupGenerator_devilDealProfile));
    auto taken = list(call(mPowerupGenerator_GetTakenPowerups, gen));
    auto add = [&](const std::vector<Obj> &v, int cat) {
        for (Obj p : v) {
            Entry e;
            e.name = clean(str(call(mPowerup_get_nameString, p)));
            if (e.name.empty()) {
                if (cat == CAT_OTHER) continue;
                e.name = clean(str(call(mUObject_get_name, p)));
            }
            e.desc = clean(powerupDesc(p));
            e.cat = cat;
            e.repeat = get<uint8_t>(p, fPowerup_isRepeatable);
            e.count = has(taken, p);
            e.h = il2cpp_gchandle_new(p, false);
            gPow.push_back(e);
        }
    };
    add(tree, CAT_TREE); add(hero, CAT_HERO); add(devil, CAT_DEVIL);
    std::vector<Obj> rest;
    void *a[] = {typeOf(kPowerup)};
    for (Obj p : arr(call(mResources_FindObjectsOfTypeAll, nullptr, a)))
        if (!has(tree, p) && !has(hero, p) && !has(devil, p)) rest.push_back(p);
    add(rest, CAT_OTHER);
    publish(0, gPow);
}

static void buildGuns() {
    freeList(gGuns);
    void *a[] = {typeOf(kGunData)};
    for (Obj g : arr(call(mResources_FindObjectsOfTypeAll, nullptr, a))) {
        Entry e{};
        e.name = clean(str(call(mBaseStaticData_get_nameString, g)));
        if (e.name.empty()) continue;
        e.desc = clean(str(call(mBaseStaticData_get_description, g)));
        e.repeat = true;
        e.h = il2cpp_gchandle_new(g, false);
        gGuns.push_back(e);
    }
    publish(1, gGuns);
}

static void buildEvos(Obj gunData) {
    freeList(gEvos);
    for (Obj v : list(get<Obj>(gunData, fGunData_gunEvolutions))) {
        Entry e{};
        e.name = clean(str(call(mGunEvolution_get_nameString, v)));
        e.desc = clean(str(call(mGunEvolution_get_description, v)));
        e.h = il2cpp_gchandle_new(v, false);
        gEvos.push_back(e);
    }
    publish(2, gEvos);
}

// Soma apenas a diferenca necessaria para que (1+bonus) fique multiplicado por "want",
// mesmo que o jogador pegue outros upgrades depois.
static bool tuneMul(Obj mod, float want, float &ours) {
    if (!mod) return false;
    float cur = get<float>(mod, fStatMod__multiplierBonus);
    float d = want == 1 ? 0 : (1 + cur - ours) * (want - 1);
    if (fabsf(d - ours) <= 0.0005f * (1 + fabsf(d))) return false;
    callF(mStatMod_AddMultiplierBonus, mod, d - ours);
    ours = d;
    return true;
}
static float modify(Obj mod, float base) { void *a[] = {&base}; return callV<float>(mStatMod_Modify, mod, base, a); }

static void scaleObj(Obj go, float s) {
    if (!go) return;
    float v[3] = {s, s, s};
    void *a[] = {v};
    call(mTransform_set_localScale, call(mGameObject_get_transform, go), a);
}

static void setToggle(Obj toggle, bool want, bool &on) {
    if (!toggle || want == on) return;
    call(want ? mBoolToggle_Flip : mBoolToggle_UnFlip, toggle);
    on = want;
}

static void applyPowerup(Obj player, Obj gen, int i) {
    if (i < 0 || i >= (int)gPow.size()) return;
    Entry &e = gPow[i];
    Obj p = il2cpp_gchandle_get_target(e.h);
    if (!p) return;
    callO(mPlayerController_ApplyPowerup, player, p);
    if (e.cat == CAT_DEVIL) callO(mPowerupGenerator_RemoveFromDevilPool, gen, p);
    else if (e.cat == CAT_HERO) callO(mPowerupGenerator_RemoveFromCharacterPool, gen, p);
    else if (!e.repeat) { uint8_t rec = 1; void *a[] = {p, &rec}; call(mPowerupGenerator_RemoveFromPool, gen, a); }
    e.count++;
}

static void tick(Obj gc) {
    Obj player = get<Obj>(gc, fGameController_player);
    Obj stats = get<Obj>(player, fPlayerController_stats);
    Obj gen = get<Obj>(gc, fGameController_powerupGenerator);
    Obj health = get<Obj>(gc, fGameController_playerHealth);
    Obj xp = get<Obj>(gc, fGameController_playerXP);
    Obj gun = get<Obj>(player, fPlayerController_gun);
    Obj ammo = get<Obj>(player, fPlayerController_ammo);
    Obj hero = get<Obj>(player, fPlayerController_loadedCharacter);
    Obj gunData = gun ? call(mGun_get_gunData, gun) : nullptr;
    if (!stats || !gen || !health || !xp || !hero || !gunData) return;   // partida ainda carregando

    if (!gRun || il2cpp_gchandle_get_target(gRun) != stats) {             // partida nova
        if (gRun) il2cpp_gchandle_free(gRun);
        gRun = il2cpp_gchandle_new_weakref(stats, false);
        memset(gMul, 0, sizeof gMul); memset(gFlat, 0, sizeof gFlat);
        gGodOn = gAmmoOn = gFreezeOn = false;
        gLevelUps = gLevelWait = gFrame = 0; gEvoGun = nullptr;
        gApply.clear();
        std::lock_guard<std::mutex> l(gMx);
        gQueue.clear();
    }
    gFrame++;
    if (gFrame == 30) { buildPowerups(gen); buildGuns(); }                // espera os pools ficarem prontos
    if (gFrame > 30 && gunData != gEvoGun) { gEvoGun = gunData; buildEvos(gunData); }

    // estatisticas
    for (int s = 0; s < STATS; s++) {
        float want = gVal[s];
        if (s == S_DAMAGE && gTog[T_ONEHIT]) want = 5000;
        if (want == (isFlat(s) ? 0 : 1) && gMul[s] == 0 && gFlat[s] == 0) continue;
        Obj mod; { int32_t i = s; void *a[] = {&i}; mod = call(mStatsHolder_get_Item, stats, a); }
        if (!mod) continue;
        bool changed;
        if (isFlat(s)) {
            int d = (int)want - gFlat[s];
            if ((changed = d != 0)) { callI(mStatMod_AddFlatBonus, mod, d); gFlat[s] += d; }
        } else changed = tuneMul(mod, want, gMul[s]);
        if (!changed) continue;
        // estas quatro o jogo so aplica na hora em que o upgrade e pego
        if (s == S_MAXHP) callI(mHealth_set_maxHP, health, (int)fmaxf(1, floorf(modify(mod, get<int32_t>(hero, fCharacterData_startHP)))));
        if (s == S_PICKUP || s == S_VISION)
            scaleObj(call(mGameObject_FindGameObjectWithTag, nullptr, (void *[]){il2cpp_string_new(s == S_PICKUP ? "Pickupper" : "PlayerVision")}), modify(mod, 1));
        if (s == S_SIZE) {
            Obj spr = get<Obj>(player, fPlayerController_playerSprite);
            static Method *tr = nullptr;
            if (spr && !tr) if (void *im = image(UC)) if (Klass c = il2cpp_class_from_name(im, "UnityEngine", "Component")) tr = findMethod(c, "get_transform", 0, "");
            float m = modify(mod, 1), v[3] = {m, m, m};
            void *a[] = {v};
            if (Obj t = spr ? call(tr, spr) : nullptr) call(mTransform_set_localScale, t, a);
        }
    }
    tuneMul(get<Obj>(xp, fPlayerXP_xpMultiplier), gVal[V_XP], gMul[STATS]);
    setToggle(get<Obj>(health, fHealth_isInvincible), gTog[T_GOD], gGodOn);
    setToggle(get<Obj>(ammo, fAmmo_infiniteAmmo), gTog[T_AMMO], gAmmoOn);

    // relogio e velocidade (o jogo usa timeScale 0 quando pausa: ai nao mexemos)
    Obj timer = getStatic<Obj>(kGameTimer, fGameTimer_SharedInstance);
    float now = timer ? callV<float>(mGameTimer_get_timer, timer, 0) : 0;
    if (gTog[T_FREEZE] && timer) {
        if (!gFreezeOn) gFrozenAt = now;
        else callF(mGameTimer_SetTimer, timer, gFrozenAt);
    }
    gFreezeOn = gTog[T_FREEZE];
    float scale = callV<float>(mTime_get_timeScale, nullptr, 1), speed = gVal[V_SPEED];
    if (scale != speed && (scale == 1 || scale == gSpeedSet)) { callF(mTime_set_timeScale, nullptr, speed); gSpeedSet = speed; }
    bool paused = scale == 0 || getStatic<uint8_t>(kPauseController, fPauseController_isPaused);

    // pedidos do menu
    std::vector<Action> q;
    { std::lock_guard<std::mutex> l(gMx); q.swap(gQueue); }
    bool listChanged = false;
    for (Action &c : q) switch (c.id) {
        case A_HEAL: callI(mHealth_Heal, health, callV<int32_t>(mHealth_get_maxHP, health, 1)); break;
        case A_KILL: {
            void *a[] = {typeOf(kHealth)};
            for (Obj h : arr(call(mUObject_FindObjectsOfType, nullptr, a)))
                if (h != health && !callV<uint8_t>(mHealth_get_IsPlayer, h, 1)) { uint8_t n = 1; void *b[] = {&n}; call(mHealth_AutoKill, h, b); }
            break;
        }
        case A_LEVEL: gLevelUps += c.arg; break;
        case A_FORWARD:
            if (timer) { callF(mGameTimer_FastForward, timer, c.arg); gFrozenAt += c.arg; }
            break;
        case A_POWERUP: gApply.push_back(c.arg); break;
        case A_ALL:
            for (size_t i = 0; i < gPow.size(); i++) if (gPow[i].cat == c.arg && !gPow[i].count) gApply.push_back(i);
            break;
        case A_GUN:
            if (c.arg >= 0 && c.arg < (int)gGuns.size()) if (Obj g = il2cpp_gchandle_get_target(gGuns[c.arg].h)) {
                callO(mGun_LoadGun, gun, g);
                call(mAmmo_Reload, ammo);
            }
            break;
        case A_EVO:
            if (c.arg >= 0 && c.arg < (int)gEvos.size()) if (Obj v = il2cpp_gchandle_get_target(gEvos[c.arg].h)) {
                callO(mPlayerPerks_Equip, get<Obj>(player, fPlayerController_playerPerks), v);
                gEvos[c.arg].count++;
                publish(2, gEvos);
            }
            break;
    }
    // um upgrade por frame, para nao engasgar celular fraco
    if (!gApply.empty()) {
        int i = gApply.front();
        gApply.erase(gApply.begin());
        applyPowerup(player, gen, i);
        listChanged = gApply.empty() || gApply.size() % 10 == 0;
    }
    if (listChanged) publish(0, gPow);
    // cada nivel abre a tela de escolha do jogo; o proximo so vem depois que ela fecha
    if (paused) gLevelWait = 45;
    else if (gLevelWait > 0) gLevelWait--;
    else if (gLevelUps > 0) { gLevelUps--; gLevelWait = 45; void *a[] = {nullptr, nullptr}; call(mPlayerXP_GmLvUp, xp, a); }

    if (gFrame % 15 == 0) {
        std::u16string s = num(callV<int32_t>(mPlayerXP_get_level, xp, 0)) + u"\t" + num(callV<int32_t>(mHealth_get_HP, health, 0)) + u"\t" +
            num(callV<int32_t>(mHealth_get_maxHP, health, 0)) + u"\t" + num((long)now) + u"\t" + clean(str(call(mBaseStaticData_get_nameString, gunData)));
        std::lock_guard<std::mutex> l(gMx);
        gStatus = s;
    }
    gBeat = nowMs();
}

typedef void (*UpdateFn)(Obj, Method *);
static UpdateFn gOrigUpdate;
static void hookUpdate(Obj self, Method *m) {
    gOrigUpdate(self, m);
    tick(self);
}

// ---------------------------------------------------------------- ponte com o menu (Java)
static jstring toJ(JNIEnv *e, const std::u16string &s) { return e->NewString((const jchar *)s.data(), (jsize)s.size()); }
static void nSet(JNIEnv *, jclass, jint id, jfloat v) { if (id >= 0 && id < V_COUNT && std::isfinite(v)) gVal[id] = v; }
static void nToggle(JNIEnv *, jclass, jint id, jboolean on) { if (id >= 0 && id < T_COUNT) gTog[id] = on; }
static void nAct(JNIEnv *, jclass, jint id, jint arg) { std::lock_guard<std::mutex> l(gMx); if (gQueue.size() < 200) gQueue.push_back({id, arg}); }
static jint nVersion(JNIEnv *, jclass) { return gVersion; }
static jstring nList(JNIEnv *e, jclass, jint w) { std::lock_guard<std::mutex> l(gMx); return toJ(e, w >= 0 && w < 3 ? gList[w] : u""); }
static jstring nStatus(JNIEnv *e, jclass) {   // vazio = fora de partida
    if (nowMs() - gBeat > 1500) return e->NewStringUTF("");
    std::lock_guard<std::mutex> l(gMx);
    return toJ(e, gStatus);
}
static jstring nMissing(JNIEnv *e, jclass) { return e->NewStringUTF(gMissing.c_str()); }

static bool bad(JNIEnv *e, const char *where) {
    if (!e->ExceptionCheck()) return false;
    LOG("erro java em %s", where);
    e->ExceptionDescribe(); e->ExceptionClear();
    return true;
}

static bool startMenu(JNIEnv *e) {
    jclass at = e->FindClass("android/app/ActivityThread");
    if (bad(e, "ActivityThread")) return false;
    jmethodID cur = e->GetStaticMethodID(at, "currentApplication", "()Landroid/app/Application;");
    if (bad(e, "currentApplication")) return false;
    jobject app = e->CallStaticObjectMethod(at, cur);
    if (bad(e, "app") || !app) return false;
    jclass ctx = e->FindClass("android/content/Context"), cl = e->FindClass("java/lang/ClassLoader");
    jobject loader = e->CallObjectMethod(app, e->GetMethodID(ctx, "getClassLoader", "()Ljava/lang/ClassLoader;"));
    jmethodID load = e->GetMethodID(cl, "loadClass", "(Ljava/lang/String;)Ljava/lang/Class;");
    jclass up = (jclass)e->CallObjectMethod(loader, load, e->NewStringUTF("com.unity3d.player.UnityPlayer"));
    if (bad(e, "UnityPlayer")) return false;
    jfieldID fa = e->GetStaticFieldID(up, "currentActivity", "Landroid/app/Activity;");
    if (bad(e, "currentActivity")) return false;
    jobject act = e->GetStaticObjectField(up, fa);
    if (!act) return false;

    jsize n = (jsize)(menu_dex_end - menu_dex);
    jobject dl;
    jclass vm = e->FindClass("dalvik/system/InMemoryDexClassLoader");   // Android 8+
    if (!e->ExceptionCheck()) {
        jobject buf = e->NewDirectByteBuffer((void *)menu_dex, n);
        dl = e->NewObject(vm, e->GetMethodID(vm, "<init>", "(Ljava/nio/ByteBuffer;Ljava/lang/ClassLoader;)V"), buf, loader);
    } else {                                                            // Android 6 e 7
        e->ExceptionClear();
        jobject dir = e->CallObjectMethod(app, e->GetMethodID(ctx, "getCodeCacheDir", "()Ljava/io/File;"));
        jclass file = e->FindClass("java/io/File");
        jstring js = (jstring)e->CallObjectMethod(dir, e->GetMethodID(file, "getAbsolutePath", "()Ljava/lang/String;"));
        const char *c = e->GetStringUTFChars(js, nullptr);
        std::string path = std::string(c) + "/modleve.dex";
        e->ReleaseStringUTFChars(js, c);
        FILE *f = fopen(path.c_str(), "wb");
        if (!f) return false;
        fwrite(menu_dex, 1, n, f); fclose(f);
        jclass dc = e->FindClass("dalvik/system/DexClassLoader");
        dl = e->NewObject(dc, e->GetMethodID(dc, "<init>", "(Ljava/lang/String;Ljava/lang/String;Ljava/lang/String;Ljava/lang/ClassLoader;)V"),
                          e->NewStringUTF(path.c_str()), js, nullptr, loader);
    }
    if (bad(e, "dex") || !dl) return false;
    jclass menu = (jclass)e->CallObjectMethod(dl, load, e->NewStringUTF("com.modleve.Menu"));
    if (bad(e, "Menu")) return false;
    static const JNINativeMethod nm[] = {
        {"set", "(IF)V", (void *)nSet}, {"toggle", "(IZ)V", (void *)nToggle}, {"act", "(II)V", (void *)nAct},
        {"version", "()I", (void *)nVersion}, {"list", "(I)Ljava/lang/String;", (void *)nList},
        {"status", "()Ljava/lang/String;", (void *)nStatus}, {"missing", "()Ljava/lang/String;", (void *)nMissing}};
    e->RegisterNatives(menu, nm, sizeof nm / sizeof *nm);
    if (bad(e, "RegisterNatives")) return false;
    e->NewGlobalRef(menu);
    e->CallStaticVoidMethod(menu, e->GetStaticMethodID(menu, "start", "(Landroid/app/Activity;)V"), act);
    return !bad(e, "start");
}

static void *worker(void *) {
    void *h = nullptr;
    while (!(h = dlopen("libil2cpp.so", RTLD_NOW | RTLD_NOLOAD))) usleep(200000);
    bool ok = true;
#define X(r, n, a) if (!(*(void **)&n = dlsym(h, #n))) { LOG("sem %s", #n); ok = false; }
    API(X)
#undef X
    if (!ok) return nullptr;
    while (!il2cpp_get_corlib()) usleep(200000);   // so existe depois do il2cpp_init
    sleep(4);                                      // deixa o jogo terminar de iniciar

    void *t = il2cpp_thread_attach(il2cpp_domain_get());
    resolveAll();
    JavaVM *vm = (JavaVM *)callV<void *>(mAndroidJNI_GetJavaVM, nullptr, nullptr);
    if (mGameController_Update) {
        gOrigUpdate = (UpdateFn)mGameController_Update->methodPointer;
        __atomic_store_n(&mGameController_Update->methodPointer, (void *)hookUpdate, __ATOMIC_RELEASE);
    }
    il2cpp_thread_detach(t);
    LOG("pronto; faltando: [%s]", gMissing.c_str());
    if (!vm) { LOG("sem JavaVM"); return nullptr; }

    JNIEnv *e = nullptr;
    if (vm->AttachCurrentThread(&e, nullptr) != JNI_OK) return nullptr;
    for (int i = 0; i < 60; i++) {
        e->PushLocalFrame(64);
        bool done = startMenu(e);
        e->PopLocalFrame(nullptr);
        if (done) break;
        sleep(1);
    }
    vm->DetachCurrentThread();
    return nullptr;
}

__attribute__((constructor)) static void init() {
    for (int i = 0; i < V_COUNT; i++) gVal[i] = i < STATS && isFlat(i) ? 0 : 1;
    pthread_t t;
    if (!pthread_create(&t, nullptr, worker, nullptr)) pthread_detach(t);
}
