// Mod Leve - 20 Minutes Till Dawn (6.9, arm64)
// Nao altera codigo do jogo na memoria: troca o ponteiro de GameController.Update
// por um nosso (que chama o original) e usa as proprias funcoes do jogo.
#include <sys/stat.h>
#include <sys/uio.h>
#include <jni.h>
#include <dlfcn.h>
#include <pthread.h>
#include <unistd.h>
#include <android/log.h>
#include <algorithm>
#include <atomic>
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <map>
#include <mutex>
#include <set>
#include <string>
#include <vector>

#include "loader.h"
#ifndef MOD_VERSION
#define MOD_VERSION 1
#endif
#define LOG(...) __android_log_print(ANDROID_LOG_INFO, "ModLeve", __VA_ARGS__)

extern "C" const unsigned char menu_dex[];
extern "C" const unsigned char menu_dex_end[];
extern "C" const unsigned char packs_zip[], packs_zip_end[];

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
  X(void, il2cpp_field_set_value, (Obj, Field, void *)) \
  X(Obj, il2cpp_object_new, (Klass)) \
  X(Obj, il2cpp_array_new, (Klass, uintptr_t)) \
  X(void, il2cpp_field_static_get_value, (Field, void *)) \
  X(void, il2cpp_field_static_set_value, (Field, void *)) \
  X(void, il2cpp_runtime_class_init, (Klass)) \
  X(void *, il2cpp_class_get_type, (Klass)) \
  X(Obj, il2cpp_type_get_object, (void *)) \
  X(Obj, il2cpp_runtime_invoke, (Method *, void *, void **, Obj *)) \
  X(void *, il2cpp_object_unbox, (Obj)) \
  X(Klass, il2cpp_object_get_class, (Obj)) \
  X(Obj, il2cpp_string_new, (const char *)) \
  X(Obj, il2cpp_string_new_utf16, (const uint16_t *, int32_t)) \
  X(Klass, il2cpp_class_get_parent, (Klass)) \
  X(Klass, il2cpp_class_get_element_class, (Klass)) \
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
static Field (*il2cpp_class_get_fields)(Klass, void **);       // opcionais: sem elas, os campos sao procurados pelo nome
static void *(*il2cpp_field_get_type)(Field);
static int (*il2cpp_field_get_flags)(Field);

// ---------------------------------------------------------------- classes, metodos e campos
#define CS "Assembly-CSharp.dll"
#define UC "UnityEngine.CoreModule.dll"
#define UA "UnityEngine.AnimationModule.dll"
#define UI "UnityEngine.ImageConversionModule.dll"
#define UG "UnityEngine.UI.dll"
#define UJ "UnityEngine.AndroidJNIModule.dll"
#define UP "UnityEngine.Physics2DModule.dll"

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
  C(Component, UC, "UnityEngine", "Component") \
  C(Behaviour, UC, "UnityEngine", "Behaviour") \
  C(SpriteRenderer, UC, "UnityEngine", "SpriteRenderer") \
  C(TrailRenderer, UC, "UnityEngine", "TrailRenderer") \
  C(Renderer, UC, "UnityEngine", "Renderer") \
  C(Animator, UA, "UnityEngine", "Animator") \
  C(Shooter, CS, "flanne", "Shooter") \
  C(PointAtMouse, CS, "flanne", "PointAtMouse") \
  C(StateMachine, CS, "", "StateMachine") \
  C(TitleScreenController, CS, "flanne.TitleScreen", "TitleScreenController") \
  C(Projectile, CS, "flanne", "Projectile") \
  C(Physics2D, UP, "UnityEngine", "Physics2D") \
  C(TagLayerUtil, CS, "", "TagLayerUtil") \
  C(ProjectileFactory, CS, "flanne", "ProjectileFactory") \
  C(ProjectileRecipe, CS, "flanne", "ProjectileRecipe") \
  C(MoveComponent2D, CS, "flanne", "MoveComponent2D") \
  C(LocalizationSystem, CS, "flanne", "LocalizationSystem") \
  C(ShopColors, CS, "flanne", "ShopColors") \
  C(SpriteFX, CS, "flanne", "SpriteFX") \
  C(ProjectileOnShoot, CS, "flanne.PowerupSystem", "ProjectileOnShoot") \
  C(SpawnSummonOnReload, CS, "flanne", "SpawnSummonOnReload") \
  C(SummonOnEnemyDeath, CS, "flanne.PowerupSystem", "SummonOnEnemyDeath") \
  C(SpawnSummonPassive, CS, "flanne", "SpawnSummonPassive") \
  C(SkillPassive, CS, "flanne.CharacterPassives", "SkillPassive") \
  C(ShadowClonePassive, CS, "flanne.CharacterPassives", "ShadowClonePassive") \
  C(ShootingSummon, CS, "flanne", "ShootingSummon") \
  C(SpriteTrail, CS, "", "SpriteTrail") \
  C(SpriteTrailObject, CS, "", "SpriteTrailObject") \
  C(TimeToLive, CS, "flanne", "TimeToLive") \
  C(CharacterEntry, CS, "flanne.UI", "CharacterEntry") \
  C(GunEntry, CS, "flanne.UI", "GunEntry") \
  C(Loadout, CS, "flanne", "Loadout") \
  C(CharacterDescription, CS, "flanne.UI", "CharacterDescription") \
  C(Toggle, UG, "UnityEngine.UI", "Toggle") \
  C(Image, UG, "UnityEngine.UI", "Image") \
  C(SaveSystem, CS, "flanne", "SaveSystem") \
  C(Texture, UC, "UnityEngine", "Texture") \
  C(Texture2D, UC, "UnityEngine", "Texture2D") \
  C(Sprite, UC, "UnityEngine", "Sprite") \
  C(ImageConversion, UI, "UnityEngine", "ImageConversion") \
  C(ObjectPooler, CS, "flanne", "ObjectPooler") \
  C(AndroidJNI, UJ, "UnityEngine", "AndroidJNI")
#define C(v, img, ns, n) static Klass k##v;
CLASSES(C)
#undef C

// F(classe, metodo, n. de parametros, tipos dos primeiros parametros ou "")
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
  F(UObject, Instantiate, 1, "Object") \
  F(UObject, Instantiate, 3, "Object,Transform") \
  F(GameObject, SetActive, 1, "Boolean") \
  F(GameObject, GetComponentsInChildren, 2, "Type") \
  F(Transform, get_root, 0, "") \
  F(Transform, SetParent, 2, "Transform") \
  F(Transform, set_localPosition, 1, "Vector3") \
  F(Component, get_gameObject, 0, "") \
  F(Component, get_transform, 0, "") \
  F(Behaviour, set_enabled, 1, "Boolean") \
  F(SpriteRenderer, set_color, 1, "Color") \
  F(Renderer, set_enabled, 1, "Boolean") \
  F(Renderer, set_sortingOrder, 1, "Int32") \
  F(GameObject, set_layer, 1, "Int32") \
  F(Animator, set_runtimeAnimatorController, 1, "RuntimeAnimatorController") \
  F(SpriteRenderer, set_sprite, 1, "Sprite") \
  F(StateMachine, LateUpdate, 0, "") \
  F(Gun, get_gunObj, 0, "") \
  F(Gun, get_shotCooldown, 0, "") \
  F(Gun, get_numOfProjectiles, 0, "") \
  F(SpriteRenderer, get_sprite, 0, "") \
  F(TrailRenderer, set_startColor, 1, "Color") \
  F(TrailRenderer, set_endColor, 1, "Color") \
  F(UObject, DontDestroyOnLoad, 1, "Object") \
  F(UObject, DestroyImmediate, 1, "Object") \
  F(Gun, GetProjectileRecipe, 0, "") \
  F(Ammo, GainAmmo, 1, "Int32") \
  F(Ammo, get_amount, 0, "") \
  F(Projectile, set_vector, 1, "Vector2") \
  F(Projectile, OnTrigger, 2, "GameObject,Health") \
  F(Physics2D, OverlapCircleAll, 3, "Vector2,Single,Int32") \
  F(Projectile, set_size, 1, "Single") \
  F(Projectile, set_angle, 1, "Single") \
  F(ProjectileFactory, SpawnProjectile, 5, "ProjectileRecipe,Vector2,Vector3,Single,Boolean") \
  F(ObjectPooler, Release, 1, "Transform") \
  F(ObjectPooler, GetNearEnmey, 1, "Transform") \
  F(GameObject, get_activeSelf, 0, "") \
  F(GameObject, get_activeInHierarchy, 0, "") \
  F(Toggle, set_isOn, 1, "Boolean") \
  F(Image, set_preserveAspect, 1, "Boolean") \
  F(UObject, set_name, 1, "String") \
  F(Transform, get_position, 0, "") \
  F(Transform, set_position, 1, "Vector3") \
  F(Transform, get_rotation, 0, "") \
  F(Transform, set_rotation, 1, "Quaternion") \
  F(Transform, get_parent, 0, "") \
  F(Transform, SetSiblingIndex, 1, "Int32") \
  F(Toggle, get_isOn, 0, "") \
  F(Image, set_sprite, 1, "Sprite") \
  F(SaveSystem, get_data, 0, "") \
  F(SaveSystem, IsUnlock, 1, "Int32") \
  F(SaveSystem, UnclockItem, 2, "Int32,Boolean") \
  F(SaveSystem, GetRuneLv, 1, "Int32") \
  F(SaveSystem, SetRuneLv, 3, "Int32,Int32,Boolean") \
  F(SaveSystem, Save, 1, "Boolean") \
  F(UObject, set_hideFlags, 1, "HideFlags") \
  F(Texture, set_filterMode, 1, "FilterMode") \
  F(Sprite, Create, 4, "Texture2D,Rect,Vector2,Single") \
  F(ImageConversion, LoadImage, 3, "Texture2D,Byte[],Boolean") \
  F(ObjectPooler, AddObject, 5, "String,GameObject") \
  F(AndroidJNI, GetJavaVM, 0, "")
#define F(K, M, n, t) static Method *m##K##_##M##n;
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
  D(GameTimer, SharedInstance) D(ObjectPooler, SharedInstance) D(TitleScreenController, characterSelectMenu) D(TitleScreenController, gunSelectMenu) D(Loadout, GunSelection) \
  D(CharacterDescription, nameTMP) D(CharacterDescription, descriptionTMP) \
  D(PlayerController, playerAnimator) D(PlayerController, moveVec) D(GunEvolution, gunData) D(Gun, _shotTimer) \
  D(CharacterData, portrait) D(BaseStaticData, nameStringID) D(BaseStaticData, descriptionStringID) \
  D(TagLayerUtil, bulletAtkMask) D(Projectile, radiu) D(Projectile, move) D(Projectile, hitCollider) D(Projectile, isSecondary) D(Projectile, piercing) \
  D(ProjectileFactory, SharedInstance) D(ProjectileRecipe, objectPoolTag) D(ProjectileRecipe, size) D(ProjectileRecipe, projectileSpeed) D(ProjectileRecipe, bounce) D(ProjectileRecipe, piercing) \
  D(SpriteFX, sprites) D(SpriteFX, secPerFrame) D(SpriteFX, loop) D(ProjectileOnShoot, projectilePrefab) D(SpawnSummonOnReload, summonPrefab) D(SummonOnEnemyDeath, summonPrefab) D(SpawnSummonPassive, summonPrefab) \
  D(SkillPassive, SkillSpt) D(ShadowClonePassive, shadowClone) D(ShootingSummon, projectilePrefab) \
  D(SpriteTrail, mTrailObject) D(SpriteTrailObject, mStartColor) D(SpriteTrailObject, mEndColor) \
  D(MoveComponent2D, _vector) D(MoveComponent2D, rotateTowardsMove) D(MoveComponent2D, drag) D(TimeToLive, lifetime) \
  D(GunEvolution, icon) D(GunEvolution, nameStrID) D(GunEvolution, desStrID) D(GunEvolution, statChanges) D(GunEvolution, effects) D(CharacterData, animController) D(CharacterData, passivePrefab) D(CharacterData, exclusivePowerups) D(Powerup, icon) \
  D(GunData, model) D(GunData, gunshotSFX) D(GunData, damage) D(GunData, shotCooldown) D(GunData, maxAmmo) \
  D(GunData, reloadDuration) D(GunData, numOfProjectiles) D(GunData, spread) D(GunData, knockback) \
  D(GunData, projectileSpeed) D(GunData, bounce) D(GunData, piercing) D(GunData, bullet) D(GunData, isSummonGun)
#define D(K, M) static Field f##K##_##M;
FIELDS(D)
#undef D

static std::string gMissing;   // o que nao foi encontrado (aparece no menu)

static Method *findMethod(Klass k, const char *name, uint32_t argc, const char *p0) {
    void *it = nullptr;
    while (Method *m = il2cpp_class_get_methods(k, &it)) {
        if (strcmp(il2cpp_method_get_name(m), name) || il2cpp_method_get_param_count(m) != argc) continue;
        bool same = true;
        const char *q = p0;
        for (uint32_t i = 0; i < argc && *q && same; i++) {        // compara a lista "Tipo1,Tipo2"
            const char *t = il2cpp_class_get_name(il2cpp_class_from_type(il2cpp_method_get_param(m, i)));
            size_t n = strcspn(q, ",");
            same = strlen(t) == n && !strncmp(t, q, n);
            q += n + (q[n] == ',');
        }
        if (same) return m;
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
#define F(K, M, n, t) if (k##K) m##K##_##M##n = findMethod(k##K, #M, n, t); if (!m##K##_##M##n) miss(#K "." #M);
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
template <class T> static void put(Obj o, Field f, T v) { if (o && f) il2cpp_field_set_value(o, f, &v); }
static void putRef(Obj o, Field f, Obj v) { if (o && f) il2cpp_field_set_value(o, f, v); }   // referencia: vai direto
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
enum { T_GOD, T_AMMO, T_ONEHIT, T_FREEZE, T_MARK, T_COUNT };
enum { A_HEAL = 1, A_KILL, A_LEVEL, A_FORWARD, A_POWERUP, A_ALL, A_GUN, A_FUSION, A_FUSE, A_PACK, A_MAP };
enum { CAT_TREE, CAT_HERO, CAT_DEVIL, CAT_OTHER };
enum { S_FIRE = 0, S_AMMO = 2, S_DAMAGE = 3, S_SUMDMG = 4, S_SUMRATE = 5, S_PROJ = 6, S_BOUNCE = 13, S_PIERCE = 14, S_MAXHP = 15, S_SIZE = 16, S_PICKUP = 17, S_VISION = 18 };

static std::atomic<float> gVal[V_COUNT];
static std::atomic<bool> gTog[T_COUNT];
struct Action { int id, arg; };
static std::mutex gMx;
static std::vector<Action> gQueue;
static std::u16string gList[8], gStatus;    // 6 = mapas, 7 = aviso na tela
static std::string gHeroCfg;               // "aparencia|cor|arma|poder,poder"
static std::atomic<bool> gHeroDirty{false};
static std::atomic<int> gVersion{0};
static std::atomic<int64_t> gBeat{0};

static bool isFlat(int s) { return s == S_AMMO || s == S_PROJ || s == S_BOUNCE || s == S_PIERCE || s == S_MAXHP; }
static int64_t nowMs() { timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1000LL + t.tv_nsec / 1000000; }

// ---------------------------------------------------------------- estado da partida (so na thread do jogo)
struct Entry { uintptr_t h; int cat; bool repeat; int count; std::u16string name, desc; std::string key; uintptr_t evo; };
static uintptr_t gRun = 0;                 // referencia fraca ao StatsHolder da partida atual
static float gMul[STATS + 1];              // quanto NOS somamos em cada estatistica (+1 = XP)
static int gFlat[STATS];
static bool gGodOn, gAmmoOn, gFreezeOn;
static float gFrozenAt, gSpeedSet = 1;
static std::vector<Entry> gPow, gGuns, gHeroes;
static int gLevelUps, gLevelWait, gFrame;
static std::vector<int> gApply;

static void freeList(std::vector<Entry> &v) { for (auto &e : v) { if (e.h) il2cpp_gchandle_free(e.h); if (e.evo) il2cpp_gchandle_free(e.evo); } v.clear(); }

static std::u16string clean(std::u16string s) {
    for (auto &c : s) if (c == u'\t' || c == u'\n' || c == u'\r') c = u' ';
    return s;
}
static std::u16string wide(const std::string &s) { return std::u16string(s.begin(), s.end()); }   // so ASCII
static std::u16string num(long v) { return wide(std::to_string(v)); }
static std::string asset(Obj o) {
    std::string r;
    for (char16_t c : str(call(mUObject_get_name0, o))) r += c < 128 && c > 31 && c != '|' && c != ',' ? (char)c : '_';
    return r;
}
static bool isClone(const std::string &n) { return n.find("(Clone)") != std::string::npos; }
static std::vector<Obj> allOf(Klass k) {   // tudo desse tipo que o jogo carregou, menos copias feitas na partida
    void *a[] = {typeOf(k)};
    std::vector<Obj> r;
    for (Obj o : arr(call(mResources_FindObjectsOfTypeAll1, nullptr, a))) if (!isClone(asset(o))) r.push_back(o);
    return r;
}

static void publish(int which, const std::vector<Entry> &v) {
    std::u16string s;
    for (size_t i = 0; i < v.size(); i++)
        s += num(i) + u"\t" + num(v[i].cat) + u"\t" + num(v[i].count) + u"\t" + num(v[i].repeat) + u"\t" + v[i].name + u"\t" + v[i].desc + u"\t" + wide(v[i].key) + u"\n";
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

static void buildPowerups(Obj gen, const std::vector<Obj> &extra) {   // extra: exclusivos dos poderes ligados
    std::map<Obj, int> old;
    if (gFrame > 60) for (auto &e : gPow) if (e.count) old[il2cpp_gchandle_get_target(e.h)] = e.count;
    freeList(gPow);
    std::set<std::u16string> seen;
    auto pool = [](Obj prof) { return list(get<Obj>(prof, fPowerupPoolProfile_powerupPool)); };
    auto tree = pool(get<Obj>(gen, fPowerupGenerator_profile));
    for (Obj o : pool(get<Obj>(get<Obj>(gen, fPowerupGenerator_powerupTreePoolProfile), fPowerupTreePoolProfile_powerupPoolProfile)))
        if (!has(tree, o)) tree.push_back(o);
    auto hero = list(get<Obj>(gen, fPowerupGenerator_characterPool));
    for (Obj o : extra) if (!has(hero, o) && !has(tree, o)) hero.push_back(o);
    auto devil = pool(get<Obj>(gen, fPowerupGenerator_devilDealProfile));
    auto taken = list(call(mPowerupGenerator_GetTakenPowerups0, gen));
    auto add = [&](const std::vector<Obj> &v, int cat) {
        for (Obj p : v) {
            Entry e{};
            e.name = clean(str(call(mPowerup_get_nameString0, p)));
            if (e.name.empty()) {
                if (cat == CAT_OTHER) continue;
                e.name = clean(str(call(mUObject_get_name0, p)));
            }
            e.desc = clean(powerupDesc(p));
            if (!seen.insert(e.name + u"\t" + e.desc).second) continue;   // texto identico: repetido
            e.cat = cat;
            e.repeat = get<uint8_t>(p, fPowerup_isRepeatable);
            e.count = old.count(p) ? old[p] : has(taken, p);
            e.h = il2cpp_gchandle_new(p, false);
            gPow.push_back(e);
        }
    };
    add(tree, CAT_TREE); add(hero, CAT_HERO); add(devil, CAT_DEVIL);
    std::vector<Obj> rest;
    for (Obj p : allOf(kPowerup))
        if (!has(tree, p) && !has(hero, p) && !has(devil, p)) rest.push_back(p);
    add(rest, CAT_OTHER);
    publish(0, gPow);
}

// ---------------------------------------------------------------- armas
enum { GUN_BASE, GUN_EVO, GUN_SECRET };
static std::string gGunKey;                        // arma escolhida pelo menu ("" = a do jogo)
static std::set<std::string> gEquipped;            // evolucoes cujos efeitos ja foram ligados nesta partida

static Entry *gunByKey(const std::string &k) { for (auto &e : gGuns) if (e.key == k) return &e; return nullptr; }

static void buildGuns() {
    freeList(gGuns);
    // o jogo nao da nome proprio as armas evoluidas (todas viram "Revolver"): o nome vem da evolucao
    std::map<Obj, Obj> evo;
    for (Obj v : allOf(kGunEvolution)) if (Obj g = get<Obj>(v, fGunEvolution_gunData)) evo.emplace(g, v);
    auto guns = allOf(kGunData);
    auto base = [&](Obj g) {                       // arma de onde a evolucao vem
        for (Obj b : guns) if (!evo.count(b))
            for (Obj v : list(get<Obj>(b, fGunData_gunEvolutions))) if (get<Obj>(v, fGunEvolution_gunData) == g) return clean(str(call(mBaseStaticData_get_nameString0, b)));
        return std::u16string();
    };
    for (Obj g : guns) {
        Entry e{};
        e.key = asset(g);
        if (gunByKey(e.key)) continue;
        auto it = evo.find(g);
        if (it != evo.end()) {
            e.cat = GUN_EVO;
            e.name = clean(str(call(mGunEvolution_get_nameString0, it->second)));
            e.desc = clean(str(call(mGunEvolution_get_description0, it->second)));
            std::u16string b = base(g);
            if (!b.empty()) e.desc = b + u": " + e.desc;
            e.evo = il2cpp_gchandle_new(it->second, false);
        } else if (e.key.rfind("ComingSoon", 0) == 0) {
            e.cat = GUN_SECRET;
            e.name = u"Besta Proibida";
            e.desc = u"Arma escondida nos arquivos do jogo: 99 flechas por tiro, 99 de dano.";
        } else {
            e.name = clean(str(call(mBaseStaticData_get_nameString0, g)));
            e.desc = clean(str(call(mBaseStaticData_get_description0, g)));
        }
        if (e.name.empty()) e.name = wide(e.key);
        e.repeat = true;
        e.h = il2cpp_gchandle_new(g, false);
        gGuns.push_back(e);
    }
    publish(1, gGuns);
}

// Fusoes prontas. a e b sao os modelos que aparecem na mao; as balas se alternam a cada tiro.
struct Fusion {
    const char16_t *name, *desc;
    const char *a, *b, *bullets;                   // bullets: nomes separados por virgula
    float cd; int ammo; float reload; int shots; float spread, power; int bounce, pierce;
};
static const Fusion kFusions[] = {
    {u"Trovão Meteórico", u"Alterna meteoros em chamas e flechas que chamam raios.", "ThunderCallerGun", "MeteorGun", "MeteorGun,ThunderCallerGun", .3f, 16, 1.3f, 1, 12, 1.3f, 0, 1},
    {u"Espingarda do Dragão", u"Duas espingardas que cospem chumbo e bolas de fogo.", "DualWieldGun", "MeteorGun", "DualWieldGun,MeteorGun", .3f, 10, 1.2f, 4, 50, 1.1f, 0, 1},
    {u"Vendaval de Lâminas", u"Espada do vento e facas cortantes que atravessam tudo.", "SwordOfWindGun", "WindKnifeGun", "SwordOfWindGun,WindKnifeGun", .22f, 18, 1, 3, 40, 1, 0, 4},
    {u"Nevasca", u"Granizo e virotes de vento em rajadas muito rápidas.", "HailShotGun", "FlashMagGun", "HailShotGun,WindBoltGun", .16f, 40, 1.5f, 1, 14, 1, 1, 1},
    {u"Morcegos do Inferno", u"Morcegos em chamas que perseguem inimigos, com balas explosivas.", "HellfireGun", "FireyPayloadGun", "HellfireGun,FireyPayloadGun,VampiricGun", .25f, 24, 1.4f, 2, 60, 1, 1, 0},
    {u"Arco do Apocalipse", u"Flechas-bomba, napalm e granadas de fragmentação.", "BombArrowGun", "NapalmGun", "BombArrowGun,NapalmGun,ClusterBombGun", .4f, 12, 1.6f, 1, 10, 1, 0, 0},
    {u"Besta Quântica", u"Virotes que reaparecem do outro lado da tela e balas que ricocheteiam.", "TrickshotGun", "QuantumBoltGun", "QuantumBoltGun,TrickshotGun", .22f, 14, 1, 1, 8, 1.4f, 5, 2},
    {u"Ceifadora Sombria", u"Espada da morte seguida de morcegos das sombras.", "SwordOfDeathGun", "ShadowBatGun", "SwordOfDeathGun,ShadowBatGun", .24f, 16, 1, 2, 35, 1.2f, 0, 3},
    {u"Metralhadora de Espadas", u"Uma chuva de lâminas de luz.", "SwordOfLightGun", "FlashMagGun", "SwordOfLightGun", .1f, 50, 1.8f, 1, 18, 1, 0, 2},
    {u"Jardim Encantado", u"Esporos e flechas mágicas que voltam para você.", "ArrowCallerGun", "JetStreamGun", "JetStreamGun,ArrowCallerGun", .18f, 24, 1, 2, 20, 1.1f, 0, 2},
    {u"Canhão de Raios", u"Tiros de canhão e flechas de raio que atravessam e ricocheteiam.", "ThunderCallerGun", "ChargeCannonData", "ChargeCannonData,ThunderCallerGun", .2f, 20, 1.2f, 1, 6, 1.5f, 3, 4},
    {u"Caos Total", u"Sorteio sem fim: meteoro, raio, bomba, morcego, virote quântico e espada.", "ThunderCallerGun", "ClusterBombGun", "MeteorGun,ThunderCallerGun,ClusterBombGun,HellfireGun,QuantumBoltGun,SwordData", .2f, 40, 1.5f, 2, 25, 1.3f, 1, 2},
};
static const int FUSIONS = sizeof kFusions / sizeof *kFusions;

struct Bullet { uintptr_t go, sfx; float dmg, speed, kb; int bounce, pierce; };
struct Fused { uintptr_t data; std::u16string name; std::vector<Bullet> bullets; };
static std::map<std::string, Fused> gFused;        // fusoes ja montadas nesta partida
static size_t gBulletAt;
static float gLastTimer;
static bool gShotSoon;                             // o proximo tiro pode sair ja no quadro seguinte
static uintptr_t gHolder;                          // objeto desligado que guarda os modelos fundidos

static std::vector<std::string> split(const std::string &s, char c) {
    std::vector<std::string> r;
    for (size_t i = 0; i <= s.size();) { size_t j = s.find(c, i); if (j == std::string::npos) j = s.size(); r.push_back(s.substr(i, j - i)); i = j + 1; }
    return r;
}
static void setActive(Obj go, bool on) { uint8_t v = on; void *a[] = {&v}; if (go) call(mGameObject_SetActive1, go, a); }
static Obj cloneUnder(Obj go, Obj parent) { uint8_t w = 0; void *a[] = {go, parent, &w}; return call(mUObject_Instantiate3, nullptr, a); }
static std::vector<Obj> parts(Obj go, Klass k) { uint8_t inactive = 1; void *a[] = {typeOf(k), &inactive}; return arr(call(mGameObject_GetComponentsInChildren2, go, a)); }

static Obj holder() {
    Obj h = gHolder ? il2cpp_gchandle_get_target(gHolder) : nullptr;
    if (h) return h;
    static Method *ctor = findMethod(kGameObject, ".ctor", 1, "String");
    if (!ctor) return nullptr;
    h = il2cpp_object_new(kGameObject);
    callO(ctor, h, il2cpp_string_new("ModLeve"));
    setActive(h, false);
    gHolder = il2cpp_gchandle_new(h, false);
    return h;
}

// Junta os dois modelos num so. Fica dentro do objeto desligado, entao nada roda ate o jogo criar a arma.
static Obj fuseModels(Obj ga, Obj gb) {
    Obj h = holder();
    if (!h) return nullptr;
    Obj a = cloneUnder(get<Obj>(ga, fGunData_model), call(mGameObject_get_transform0, h));
    if (!a) return nullptr;
    Obj b = cloneUnder(get<Obj>(gb, fGunData_model), call(mGameObject_get_transform0, a));
    if (!b) return a;
    // quem mira e o modelo de fora; o de dentro so acompanha
    for (Obj c : parts(b, kPointAtMouse)) { uint8_t off = 0; void *v[] = {&off}; call(mBehaviour_set_enabled1, c, v); }
    float pos[3] = {-.04f, .13f, 0};
    void *v[] = {pos};
    call(mTransform_set_localPosition1, call(mGameObject_get_transform0, b), v);
    // tiros que carregam ou saem em sequencia (besta, canhao, facas) nao combinam com o tiro normal: sobra o normal
    auto sb = parts(b, kShooter), all = parts(a, kShooter);
    auto plain = [](Obj s) { return il2cpp_object_get_class(s) == kShooter; };
    bool anyPlain = false;
    for (Obj s : all) anyPlain |= plain(s);
    for (Obj s : all) if (anyPlain ? !plain(s) : has(sb, s)) setActive(call(mComponent_get_gameObject0, s), false);
    return a;
}

// ---------------------------------------------------------------- pacotes (herois e armas baixados do GitHub)
struct Upgrade { std::u16string name, desc; std::string field; float val; int count; };
typedef std::map<std::string, float> Mec;
struct Evolution { std::u16string name, desc; std::string ops; std::pair<int, int> icon; };
struct Skill { std::u16string name, desc; std::string ops; };       // carta propria do heroi; icone: icones.png, na mesma ordem
typedef std::vector<std::pair<int, int>> Frames;
struct Draw {                                      // como um tipo de golpe aparece na tela
    Frames f, ghost, end;                          // desenho, fantasmas que ficam para tras, efeito ao terminar
    int ms = 60, from = 0;                         // from: quadro em que o ciclo recomeca (-1 = toca uma vez)
    int ghostMs = 60, every = 0, endMs = 45;
    bool turn = false;                             // o giro ja vem desenhado nos quadros
};
struct Hab { Frames f; int ms = 80; uint32_t from = 0, to = 0; };   // visual proprio de uma habilidade (hab.png) ou as cores do rastro
struct Pack {
    std::map<int, Draw> draw;
    std::map<std::string, Hab> hab;
    int type = 0;                                  // 0 = bala comum; senao COMBO, SEAL, BOOMERANG, SOULS, GARDEN, TURRET
    Mec mec;
    std::vector<Evolution> evos;
    std::vector<Skill> skills;
    bool noFire = false;                           // tira o fogo do poder emprestado
    std::string id, dir;
    std::u16string name, credit, gun, gunDesc;
    std::string powers, base, bullets;
    int fw = 16, fh = 16;
    float ppu = 20, gunPpu = 20;
    std::vector<std::pair<int, int>> idle, walk, shoot, idle2, walk2, shoot2;       // os "2" valem durante a transformacao
    Fusion d{};
    std::vector<Upgrade> ups;
    std::u16string text;
    int life = 0, fxw = 32, fxh = 32;
    float fxPpu = 32;
    uint64_t stamp = 0;                            // muda quando algum arquivo do pacote muda
    std::vector<std::pair<int, int>> fx[6];        // bala, disparo, aura, rastro, icones, impacto
    Frames aura2, garden, gauge[6];                // transformado: aura, desenho que cobre a tela; gauge: carga de 0 a 5
    int gw = 0, gh = 0, gardenMs = 100;
    float gPpu = 16;
    std::map<int, uintptr_t> fxFrames;
    struct Sheet { bool loaded; uintptr_t tex; int w, h; } sheet[7] = {};         // visual: 0 = normal, 1 a 3 = evolucoes, 4 = habilidades, 5 = jardim, 6 = icones das cartas
    std::map<int, uintptr_t> frames;               // visual * 65536 + quadro -> Sprite
    bool drawn[4] = {};                            // folhas do heroi ja recortadas
    int godW = 0, godH = 0;                        // evoluido, o corpo vem de hero-0.png a hero-2.png, com quadros deste tamanho
    float godPpu = 32;
    uintptr_t gunSprite[4] = {};
};
static std::vector<Pack> gPacks, gPacksNew;        // gPacksNew: lido pelo menu, protegido por gMx
static std::atomic<bool> gPacksReady{false};
static int64_t gShotAt;
static std::string gLook;                          // aparencia atual: heroi do jogo ou "@pacote"

static std::u16string utf8(const std::string &s) {
    std::u16string r;
    for (size_t i = 0; i < s.size();) {
        unsigned char c = s[i++];
        int n = c < 0x80 ? 0 : c < 0xE0 ? 1 : c < 0xF0 ? 2 : 3;
        uint32_t u = n == 0 ? c : c & (0x3F >> n);
        while (n-- > 0 && i < s.size()) u = u << 6 | (s[i++] & 0x3F);
        if (u < 0x10000) r += (char16_t)u;
        else { u -= 0x10000; r += (char16_t)(0xD800 + (u >> 10)); r += (char16_t)(0xDC00 + (u & 0x3FF)); }
    }
    return r;
}
static std::string readFile(const std::string &p, size_t max) {
    std::string r;
    if (FILE *f = fopen(p.c_str(), "rb")) {
        char b[4096];
        for (size_t n; r.size() <= max && (n = fread(b, 1, sizeof b, f)) > 0;) r.append(b, n);
        fclose(f);
    }
    return r.size() > max ? "" : r;
}
static float clampf(float v, float a, float b) { return std::isfinite(v) ? fminf(b, fmaxf(a, v)) : a; }

static bool parsePack(const std::string &dir, const std::string &id, Pack &p) {
    p.id = id; p.dir = dir + "/" + id;
    std::string t = readFile(p.dir + "/pack.txt", 16384);
    p.d = {nullptr, nullptr, nullptr, nullptr, nullptr, .3f, 10, 1, 1, 10, 1, 0, 0};
    auto frames = [](const std::string &v) {
        std::vector<std::pair<int, int>> r;
        for (auto &q : split(v, ',')) { int x, y; if (sscanf(q.c_str(), "%d:%d", &x, &y) == 2 && x >= 0 && y >= 0 && x < 256 && y < 256 && r.size() < 32) r.push_back({x, y}); }
        return r;
    };
    for (auto l : split(t, '\n')) {
        for (char &c : l) if (c == '\t' || c == '\r') c = ' ';
        size_t e = l.find('=');
        if (l.empty() || l[0] == '#' || e == std::string::npos) continue;
        std::string k = l.substr(0, e), v = l.substr(e + 1);
        while (!v.empty() && v.back() == ' ') v.pop_back();
        float n = strtof(v.c_str(), nullptr);
        if (k == "nome" || (k.rfind("nome_v", 0) == 0 && atoi(k.c_str() + 6) <= MOD_VERSION)) p.name = utf8(v);
        else if (k == "credito") p.credit = utf8(v);
        else if (k == "quadro") { if (sscanf(v.c_str(), "%d,%d", &p.fw, &p.fh) != 2) return false; }
        else if (k == "ppu") p.ppu = clampf(n, 4, 400);
        else if (k == "parado") p.idle = frames(v);
        else if (k == "andar") p.walk = frames(v);
        else if (k == "atirar") p.shoot = frames(v);
        else if (k == "parado2") p.idle2 = frames(v);
        else if (k == "andar2") p.walk2 = frames(v);
        else if (k == "atirar2") p.shoot2 = frames(v);
        else if (k == "fx_aura2") p.aura2 = frames(v);
        else if (k == "deus") {                    // largura,altura;ppu
            float ppu;
            if (sscanf(v.c_str(), "%d,%d;%f", &p.godW, &p.godH, &ppu) != 3 || p.godW < 1 || p.godH < 1 || p.godW > 512 || p.godH > 512) { p.godW = p.godH = 0; continue; }
            p.godPpu = clampf(ppu, 4, 400);
        }
        else if (k == "medidor") { int row; if (sscanf(v.c_str(), "%d", &row) == 1 && row >= 0 && row < 60) for (int i = 0; i < 6; i++) p.gauge[i] = {{i, row}}; }
        else if (k == "jardim") {                                          // largura,altura;ppu;colunas,quadros;ms
            int cols, cnt; float ppu;
            if (sscanf(v.c_str(), "%d,%d;%f;%d,%d;%d", &p.gw, &p.gh, &ppu, &cols, &cnt, &p.gardenMs) != 6 || p.gw < 1 || p.gh < 1 || cols < 1 || cols > 8 || cnt < 1 || cnt > 32) continue;
            p.gPpu = clampf(ppu, 4, 400); p.gardenMs = std::max(30, std::min(p.gardenMs, 2000)); p.garden.clear();
            for (int i = 0; i < cnt; i++) p.garden.push_back({i % cols, i / cols});
        }
        else if (k == "texto") p.text = utf8(v);
        else if (k == "vida") p.life = (int)clampf(n, 1, 50);
        else if (k == "fx_quadro") { if (sscanf(v.c_str(), "%d,%d", &p.fxw, &p.fxh) != 2) return false; }
        else if (k == "fx_ppu") p.fxPpu = clampf(n, 4, 400);
        else if (k == "fx_bala") p.fx[0] = frames(v);
        else if (k == "fx_tiro") p.fx[1] = frames(v);
        else if (k == "fx_aura") p.fx[2] = frames(v);
        else if (k == "fx_rastro") p.fx[3] = frames(v);
        else if (k == "fx_impacto") p.fx[5] = frames(v);
        else if (k == "desenho" || k == "fantasma" || k == "fim") {        // tipo;linha,quadros;ms;extra
            int kind, row, cnt, ms, x = 0;
            if (sscanf(v.c_str(), "%d;%d,%d;%d;%d", &kind, &row, &cnt, &ms, &x) < 4 || kind < 0 || kind > 19 || row < 0 || row > 60 || cnt < 1 || cnt > 32) continue;
            Frames fs;
            for (int i = 0; i < cnt; i++) fs.push_back({i % 8, row + i / 8});     // passou de 8: continua na linha de baixo
            Draw &dr = p.draw[kind];
            ms = std::max(10, std::min(ms, 2000));
            if (k == "desenho") { dr.f = fs; dr.ms = ms; dr.from = std::max(-1, std::min(x, cnt - 1)); }
            else if (k == "fantasma") { dr.ghost = fs; dr.ghostMs = ms; dr.every = std::max(20, x); }
            else { dr.end = fs; dr.endMs = ms; }
        }
        else if (k == "giro") { for (auto &q : split(v, ',')) p.draw[atoi(q.c_str())].turn = true; }
        else if (k == "hab") {                                              // nome;linha,quadros;ms   ou   nome;RRGGBBAA;RRGGBBAA
            auto u = split(v, ';');
            if (u.size() != 3 || u[0].empty()) continue;
            Hab h;
            int row, cnt;
            if (sscanf(u[1].c_str(), "%d,%d", &row, &cnt) == 2 && row >= 0 && row < 20 && cnt > 0 && cnt <= 8) {
                for (int i = 0; i < cnt; i++) h.f.push_back({i, row});
                h.ms = std::max(10, std::min(atoi(u[2].c_str()), 2000));
            } else { h.from = strtoul(u[1].c_str(), nullptr, 16); h.to = strtoul(u[2].c_str(), nullptr, 16); }
            p.hab[u[0]] = h;
        }
        else if (k == "fx_icone") p.fx[4] = frames(v);
        else if (k == "tipo") p.type = v == "combo" ? 1 : v == "selo" ? 2 : v == "bumerangue" ? 3 : v == "almas" ? 4 : v == "florada" ? 5 : v == "torreta" ? 6 : 0;
        else if (k == "mec") {
            for (auto &q : split(v, ',')) if (size_t i = q.find('='); i != std::string::npos && i > 0) p.mec[q.substr(0, i)] = clampf(strtof(q.c_str() + i + 1, nullptr), -100000, 100000);
        } else if (k == "melhoria" && p.ups.size() < 12) {
            auto u = split(v, ';');
            if (u.size() == 3) p.ups.push_back({utf8(u[0]), utf8(u[1]), u[2], 0, 0});
        } else if (k == "evolucao" && p.evos.size() < 3) {
            auto u = split(v, ';');
            auto ic = u.size() == 4 ? frames(u[3]) : p.idle;
            if (u.size() == 4 && !ic.empty()) p.evos.push_back({utf8(u[0]), utf8(u[1]), u[2], ic[0]});
        } else if (k == "habilidade" && p.skills.size() < 12) {             // nome;texto;contas
            auto u = split(v, ';');
            if (u.size() == 3) p.skills.push_back({utf8(u[0]), utf8(u[1]), u[2]});
        } else if (k == "sem_fogo") p.noFire = n > 0;
        else if (k == "poderes") p.powers = v;
        else if (k == "arma") p.gun = utf8(v);
        else if (k == "arma_texto") p.gunDesc = utf8(v);
        else if (k == "arma_base") p.base = v;
        else if (k == "arma_ppu") p.gunPpu = clampf(n, 4, 400);
        else if (k == "balas") p.bullets = v;
        else if (k == "intervalo") p.d.cd = clampf(n, .05f, 3);
        else if (k == "pente") p.d.ammo = (int)clampf(n, 1, 200);
        else if (k == "recarga") p.d.reload = clampf(n, .1f, 10);
        else if (k == "tiros") p.d.shots = (int)clampf(n, 1, 12);
        else if (k == "abertura") p.d.spread = clampf(n, 0, 360);
        else if (k == "dano") p.d.power = clampf(n, .1f, 20);
        else if (k == "ricochete") p.d.bounce = (int)clampf(n, 0, 20);
        else if (k == "perfurar") p.d.pierce = (int)clampf(n, 0, 99);
    }
    if (p.walk.empty()) p.walk = p.idle;
    if (p.walk2.empty()) p.walk2 = p.idle2;
    if (p.shoot2.empty()) p.shoot2 = p.idle2;
    if (p.shoot.empty()) p.shoot = p.idle;
    return !p.name.empty() && !p.idle.empty() && p.fw > 0 && p.fh > 0 && p.fw <= 512 && p.fh <= 512 && p.fxw > 0 && p.fxh > 0;
}

static void publishPacks(const std::vector<Pack> &v) {   // lista 4: armas novas e seus upgrades; id = pacote*100 + 1.. melhoria, 50.. evolucao
    std::u16string s;
    for (size_t i = 0; i < v.size(); i++) {
        if (v[i].gun.empty()) continue;
        s += num(i * 100) + u"\t0\t0\t1\t" + v[i].gun + u"\t" + v[i].gunDesc + u"\t" + wide("#" + v[i].id) + u"\n";
        for (size_t j = 0; j < v[i].ups.size(); j++)
            s += num(i * 100 + j + 1) + u"\t1\t" + num(v[i].ups[j].count) + u"\t1\t" + v[i].ups[j].name + u"\t" + v[i].ups[j].desc + u"\t" + wide("#" + v[i].id) + u"\n";
        for (size_t j = 0; j < v[i].evos.size(); j++)
            s += num(i * 100 + 50 + j) + u"\t2\t0\t1\t" + v[i].evos[j].name + u"\t" + v[i].evos[j].desc + u"\t" + wide("#" + v[i].id + "!" + std::to_string(j)) + u"\n";
    }
    { std::lock_guard<std::mutex> l(gMx); gList[4] = s; }
    gVersion++;
}

static void loadPacks(const std::string &dir) {          // chamado pelo menu
    std::vector<Pack> v;
    for (auto id : split(readFile(dir + "/index.txt", 8192), '\n')) {
        while (!id.empty() && (id.back() == '\r' || id.back() == ' ')) id.pop_back();
        bool ok = !id.empty() && id.size() <= 40;
        for (char c : id) ok &= (c >= 'a' && c <= 'z') || (c >= '0' && c <= '9') || c == '-';
        Pack p;
        if (ok && v.size() < 50 && parsePack(dir, id, p)) {
            struct stat st;
            for (const char *f : {"pack.txt", "hero.png", "hero-0.png", "hero-1.png", "hero-2.png", "portrait.png", "gun.png", "gun-0.png", "gun-1.png", "gun-2.png", "hab.png", "jardim.png", "icones.png"})
                if (!stat((dir + "/" + id + "/" + f).c_str(), &st)) p.stamp = p.stamp * 1000003 + (uint64_t)st.st_mtim.tv_sec * 1000 + st.st_mtim.tv_nsec / 1000000 + st.st_size;
            v.push_back(p);
        }
    }
    std::u16string s;                                    // lista 5: herois novos (descricao = nome da arma)
    for (size_t i = 0; i < v.size(); i++)
        s += num(i) + u"\t0\t0\t0\t" + v[i].name + u"\t" + v[i].gun + u"\t@" + wide(v[i].id + ":" + v[i].powers) + u"\n";
    publishPacks(v);
    { std::lock_guard<std::mutex> l(gMx); gList[5] = s; gPacksNew = v; }
    gPacksReady = true;
    gHeroDirty = true;
}

static std::string packIdOf(const std::string &key);
static Pack *packById(const std::string &id) { for (auto &p : gPacks) if (p.id == id) return &p; return nullptr; }

static Obj loadTexture(const std::string &path, int &w, int &h) {
    std::string b = readFile(path, 1 << 20);
    if (b.size() < 33 || memcmp(b.data(), "\x89PNG\r\n\x1a\n", 8)) return nullptr;
    auto be = [&](int o) { return (int)((uint32_t)(uint8_t)b[o] << 24 | (uint8_t)b[o + 1] << 16 | (uint8_t)b[o + 2] << 8 | (uint8_t)b[o + 3]); };
    w = be(16); h = be(20);
    if (w <= 0 || h <= 0 || w > 2048 || h > 2048) return nullptr;
    static Method *ctor = findMethod(kTexture2D, ".ctor", 2, "Int32,Int32");
    static Klass byteK = il2cpp_class_from_name(il2cpp_get_corlib(), "System", "Byte");
    if (!ctor || !byteK) return nullptr;
    Obj t = il2cpp_object_new(kTexture2D);
    int32_t two = 2;
    void *ca[] = {&two, &two};
    call(ctor, t, ca);
    Obj data = il2cpp_array_new(byteK, b.size());
    memcpy((char *)data + il2cpp_array_object_header_size(), b.data(), b.size());
    uint8_t no = 0;
    void *la[] = {t, data, &no};
    if (!callV<uint8_t>(mImageConversion_LoadImage3, nullptr, 0, la)) return nullptr;
    callI(mTexture_set_filterMode1, t, 0);               // pixel art nitida
    callI(mUObject_set_hideFlags1, t, 61);               // nao some na troca de fase
    return t;
}
static Obj makeSprite(Obj tex, float x, float y, float w, float h, float ppu, float px = .5f) {
    float r[4] = {x, y, w, h}, piv[2] = {px, .5f};
    void *a[] = {tex, r, piv, &ppu};
    Obj s = call(mSprite_Create4, nullptr, a);
    if (s) callI(mUObject_set_hideFlags1, s, 61);
    return s;
}
static Obj frameOf(Pack &p, std::pair<int, int> f, int skin = 0) {      // skin: 0 = normal, 1 a 3 = forma da evolucao
    if (skin < 0 || skin > 3 || !p.godW) skin = 0;
    if (!p.drawn[skin]) {                                // primeira vez: recorta tudo de uma vez
        p.drawn[skin] = true;
        int w = 0, h = 0, fw = skin ? p.godW : p.fw, fh = skin ? p.godH : p.fh;
        Obj t = loadTexture(p.dir + (skin ? "/hero-" + std::to_string(skin - 1) + ".png" : "/hero.png"), w, h);
        if (t) il2cpp_gchandle_new(t, false);
        for (auto *l : {&p.idle, &p.walk, &p.shoot, &p.idle2, &p.walk2, &p.shoot2}) for (auto &q : *l) {
            uintptr_t &slot = p.frames[skin * 65536 + q.second * 256 + q.first];
            if (slot || !t || (q.first + 1) * fw > w || (q.second + 1) * fh > h) continue;
            if (Obj s = makeSprite(t, q.first * fw, h - (q.second + 1) * fh, fw, fh, skin ? p.godPpu : p.ppu)) slot = il2cpp_gchandle_new(s, false);
        }
    }
    auto it = p.frames.find(skin * 65536 + f.second * 256 + f.first);
    if (it != p.frames.end() && it->second) return il2cpp_gchandle_get_target(it->second);
    return skin ? frameOf(p, f) : nullptr;               // sem a folha da evolucao, fica o corpo normal
}

static int skinOf(const Pack &p);
static void enable(Obj behaviour, bool on) { uint8_t v = on; void *a[] = {&v}; if (behaviour) call(mBehaviour_set_enabled1, behaviour, a); }

// florada: os acertos enchem uma flor no chao; cheia, o heroi se transforma e o jardim cobre a tela
static struct { float charge = 0, left = 0, tick = 0, rain = 0, fade = 0; bool on = false; std::string id; } gFlora;       // id: pacote da arma

// na forma de deus o corpo fica na frente dos efeitos e do jardim (8); fora dela, volta para a ordem do jogo
static void liftHero(Obj spr, bool up) {
    static Method *getOrder = findMethod(kRenderer, "get_sortingOrder", 0, "");     // opcional: sem ele, a ordem nao muda
    static uintptr_t lifted = 0;
    static int base = 0;
    if (!getOrder || !spr) return;
    if (lifted && il2cpp_gchandle_get_target(lifted) != spr) { il2cpp_gchandle_free(lifted); lifted = 0; }       // outra partida
    if (up == (lifted != 0)) return;
    if (up) { base = callV<int32_t>(getOrder, spr, 0); lifted = il2cpp_gchandle_new_weakref(spr, false); }
    else { il2cpp_gchandle_free(lifted); lifted = 0; }
    callI(mRenderer_set_sortingOrder1, spr, up ? 8 : base);
}

// anima o heroi do pacote no lugar da animacao do jogo
static void animatePack(Obj player, Obj health) {
    Pack *god = gLook.empty() || gLook[0] != '@' ? nullptr : packById(gLook.substr(1));
    liftHero(get<Obj>(player, fPlayerController_playerSprite), god && god->godW && skinOf(*god) > 0);
    if (gLook.empty() || gLook[0] != '@') return;
    Pack *p = packById(gLook.substr(1));
    Obj an = get<Obj>(player, fPlayerController_playerAnimator), spr = get<Obj>(player, fPlayerController_playerSprite);
    if (!p || !an || !spr) return;
    if (callV<int32_t>(mHealth_get_HP0, health, 1) <= 0) { enable(an, true); return; }   // a morte usa a animacao do jogo
    struct V3 { float x, y, z; } m = get<V3>(player, fPlayerController_moveVec);
    int64_t t = nowMs();
    bool two = gFlora.on && gFlora.id == p->id && !p->idle2.empty(), run = fabsf(m.x) + fabsf(m.y) > .01f, fire = t - gShotAt < 180;
    auto &l = run ? (two ? p->walk2 : p->walk) : fire ? (two ? p->shoot2 : p->shoot) : two ? p->idle2 : p->idle;      // correndo, as pernas nao param para atirar
    Obj f = frameOf(*p, l[(t / 120) % l.size()], skinOf(*p));
    if (!f) return;                                      // imagem com problema: fica a aparencia normal
    enable(an, false);
    callO(mSpriteRenderer_set_sprite1, spr, f);
}

// troca o desenho da arma no modelo copiado
static Obj gunLook(Pack &p, int skin) {            // desenho da arma; cada evolucao tem o seu
    if (skin < 0 || skin > 3) skin = 0;
    uintptr_t &g = p.gunSprite[skin];
    if (!g) {
        int w = 0, h = 0;
        std::string file = skin ? "/gun-" + std::to_string(skin - 1) + ".png" : "/gun.png";
        if (Obj t = loadTexture(p.dir + file, w, h)) if (Obj s = makeSprite(t, 0, 0, w, h, p.gunPpu)) g = il2cpp_gchandle_new(s, false);
        if (!g && skin) return gunLook(p, 0);
    }
    return g ? il2cpp_gchandle_get_target(g) : nullptr;
}
static void dressGun(Pack &p, Obj model, int skin) {
    Obj s = gunLook(p, skin);
    if (!s) return;
    for (Obj an : parts(model, kAnimator)) {
        enable(an, false);
        auto r = parts(call(mComponent_get_gameObject0, an), kSpriteRenderer);
        if (r.empty()) continue;
        callO(mSpriteRenderer_set_sprite1, r[0], s);
        if (p.godW && skin > 0) callI(mRenderer_set_sortingOrder1, r[0], 9);       // na mao do deus, que fica na ordem 8
    }
}

// ---------------------------------------------------------------- efeitos dos pacotes
enum { FX_BULLET, FX_SHOT, FX_AURA, FX_TRAIL, FX_ICON, FX_HIT };
struct Live { uintptr_t go, tr, sr; Pack *p; const Frames *f; int64_t start; int ms, shown, skin; bool loop, busy; int tag; };   // tag dos que repetem: 0 = aura, 1 = jardim, 2 = medidor
static std::vector<Live> gLive;                    // objetos de efeito, reaproveitados
static uintptr_t gFxMold;                          // clarao de tiro do jogo, limpo, usado como molde
static int64_t gTrailAt;
static bool gShotNow;

static const int ICON = 48;                         // lado de cada icone em icones.png
static Obj fxFrame(Pack &p, std::pair<int, int> f, int skin = 0) {
    if (skin < 0 || skin > 6) skin = 0;
    uintptr_t &slot = p.fxFrames[skin * 65536 + f.second * 256 + f.first];
    if (slot) return il2cpp_gchandle_get_target(slot);
    auto &t = p.sheet[skin];
    if (!t.loaded) {
        t.loaded = true;
        if (Obj x = loadTexture(p.dir + (skin == 6 ? "/icones.png" : skin == 5 ? "/jardim.png" : skin == 4 ? "/hab.png" : skin ? "/fx-" + std::to_string(skin - 1) + ".png" : "/fx.png"), t.w, t.h)) t.tex = il2cpp_gchandle_new(x, false);
    }
    int fw = skin == 6 ? ICON : skin == 5 ? p.gw : p.fxw, fh = skin == 6 ? ICON : skin == 5 ? p.gh : p.fxh;
    if (!t.tex || (f.first + 1) * fw > t.w || (f.second + 1) * fh > t.h) return skin && skin < 4 ? fxFrame(p, f, 0) : nullptr;
    Obj s = makeSprite(il2cpp_gchandle_get_target(t.tex), f.first * fw, t.h - (f.second + 1) * fh, fw, fh, skin == 6 ? ICON / 3.f : skin == 5 ? p.gPpu : p.fxPpu);
    if (s) slot = il2cpp_gchandle_new(s, false);
    return s;
}
static std::string packIdOf(const std::string &key);
static int evoOf(const std::string &key);
static int skinOf(const Pack &p) { return packIdOf(gGunKey) == p.id ? evoOf(gGunKey) + 1 : 0; }      // visual da arma que esta na mao

// copia a bala do jogo (mantem dano, colisao e fogo/vento) com outro desenho
static void scaleTo(Obj tr, float k) { float v[3] = {k, k, 1}; void *a[] = {v}; call(mTransform_set_localScale1, tr, a); }
static Obj dressBullet(Pack &p, Obj go, size_t i) {
    if (p.fx[FX_BULLET].empty()) return go;
    Obj s = fxFrame(p, p.fx[FX_BULLET][i % p.fx[FX_BULLET].size()]), h = holder();
    if (!s || !h) return go;
    Obj c = cloneUnder(go, call(mGameObject_get_transform0, h));
    if (!c) return go;
    callO(mUObject_set_name1, c, il2cpp_string_new(("ModLeve-" + p.id + "-" + std::to_string(i)).c_str()));   // nome proprio na lista de balas
    for (Klass k : {kShopColors, kSpriteFX, kAnimator}) if (k) for (Obj x : parts(c, k)) enable(x, false);
    if (p.type) for (Obj x : parts(c, kMoveComponent2D)) { put<uint8_t>(x, fMoveComponent2D_rotateTowardsMove, 0); put<float>(x, fMoveComponent2D_drag, 0); }
    if (p.type) for (Obj x : parts(c, kTimeToLive)) put<float>(x, fTimeToLive_lifetime, 40);          // quem encerra a bala somos nos
    auto r = parts(c, kSpriteRenderer);
    float white[4] = {1, 1, 1, 1};
    void *w[] = {white};
    if (r.empty()) return c;
    callO(mSpriteRenderer_set_sprite1, r[0], s);
    call(mSpriteRenderer_set_color1, r[0], w);
    callI(mRenderer_set_sortingOrder1, r[0], 3);
    // no jogo o desenho da bala fica num filho com escala 0.1 (era um circulo de 200 px): sem isto sai 10 vezes menor
    scaleTo(call(mComponent_get_transform0, r[0]), 1);
    uint8_t off = 0;
    void *no[] = {&off};
    for (Obj x : parts(c, kTrailRenderer)) call(mRenderer_set_enabled1, x, no);                      // risco bege do revolver
    return c;
}

static void makeMold(Obj model) {                  // o clarao ja vem na camada certa de desenho
    if (gFxMold && il2cpp_gchandle_get_target(gFxMold)) return;
    for (Obj r : parts(model, kSpriteRenderer)) {
        Obj go = call(mComponent_get_gameObject0, r);
        if (asset(go).find("MuzzleFlash") == std::string::npos) continue;
        Obj c = cloneUnder(go, call(mGameObject_get_transform0, holder()));
        if (!c) return;
        for (Klass k : {kTimeToLive, kShopColors, kSpriteFX, kAnimator}) if (k) for (Obj x : parts(c, k)) enable(x, false);
        auto all = parts(c, kSpriteRenderer);
        for (size_t i = 1; i < all.size(); i++) setActive(call(mComponent_get_gameObject0, all[i]), false);      // reveladores de neblina: piscavam a tela
        callI(mGameObject_set_layer1, c, 9);                                                                    // mesma camada das balas: aparece na neblina
        gFxMold = il2cpp_gchandle_new(c, false);
        return;
    }
}

struct V3 { float x, y, z; };
struct V4 { float x, y, z, w; };
static void place(Obj tr, V3 p, V4 q) { void *a[] = {&p}, *b[] = {&q}; call(mTransform_set_position1, tr, a); call(mTransform_set_rotation1, tr, b); }

static Live *play(Pack &p, const Frames &f, V3 pos, V4 rot, int ms, bool loop, float size = 1, int order = 2, int skin = -1, int tag = 0) {
    Obj mold = gFxMold ? il2cpp_gchandle_get_target(gFxMold) : nullptr;
    if (f.empty() || !mold) return nullptr;
    Live *l = nullptr;
    for (auto &x : gLive) if (!x.busy) { l = &x; break; }
    if (!l) {
        if (gLive.size() >= 72) return nullptr;
        void *a[] = {mold};
        Obj go = call(mUObject_Instantiate1, nullptr, a);
        if (!go) return nullptr;
        auto r = parts(go, kSpriteRenderer);
        if (r.empty()) return nullptr;
        gLive.push_back({il2cpp_gchandle_new(go, false), il2cpp_gchandle_new(call(mGameObject_get_transform0, go), false), il2cpp_gchandle_new(r[0], false), nullptr, nullptr, 0, 0, 0, 0, false, false, 0});
        l = &gLive.back();
    }
    if (skin < 0) skin = skinOf(p);
    Obj s = fxFrame(p, f[0], skin), tr = il2cpp_gchandle_get_target(l->tr), sr = il2cpp_gchandle_get_target(l->sr);
    if (!s) return nullptr;
    l->p = &p; l->f = &f; l->start = nowMs(); l->ms = ms; l->shown = 0; l->skin = skin; l->loop = loop; l->busy = true; l->tag = tag;
    callO(mSpriteRenderer_set_sprite1, sr, s);
    callI(mRenderer_set_sortingOrder1, sr, order);
    scaleTo(tr, size);
    place(tr, pos, rot);
    setActive(il2cpp_gchandle_get_target(l->go), true);
    return l;
}
static V4 spin(float a) { return {0, 0, sinf(a / 2), cosf(a / 2)}; }
static void drop(Live &l) {                        // o jardim muda a transparencia: devolve a cor antes de outro efeito usar o objeto
    V4 w{1, 1, 1, 1};
    void *c[] = {&w};
    if (l.tag == 1) call(mSpriteRenderer_set_color1, il2cpp_gchandle_get_target(l.sr), c);
    l.busy = false;
    setActive(il2cpp_gchandle_get_target(l.go), false);
}
static void stopFx() { for (auto &l : gLive) if (l.busy) drop(l); }

static void runDash(Obj player, Pack &p, V3 at);
static void runGarden(Pack &p, V3 at) {            // jardim por cima de tudo e a flor que mostra a carga
    static int64_t last = 0;
    int64_t n = nowMs();
    float dt = clampf((n - last) / 1000.f, 0, .05f);
    last = n;
    gFlora.fade = clampf(gFlora.fade + (gFlora.on ? dt / .45f : -dt / .5f), 0, 1);
    const Frames *want = gFlora.on ? nullptr : &p.gauge[std::max(0, std::min(5, (int)(gFlora.charge * 5.001f)))];
    bool garden = false, gauge = false;
    for (auto &l : gLive) if (l.busy && l.loop && l.tag) {
        if (l.tag == 1 ? gFlora.fade <= 0 : l.f != want) { drop(l); continue; }
        (l.tag == 1 ? garden : gauge) = true;
        Obj tr = il2cpp_gchandle_get_target(l.tr);
        place(tr, at, spin(0));
        if (l.tag == 2) continue;
        float t = 1 - gFlora.fade;
        scaleTo(tr, gFlora.on ? .15f + .85f * (1 - t * t * t) : 1);        // abre a partir do heroi; some por igual
        V4 c{1, 1, 1, gFlora.on ? fminf(1, gFlora.fade * 2) : gFlora.fade};
        void *a[] = {&c};
        call(mSpriteRenderer_set_color1, il2cpp_gchandle_get_target(l.sr), a);
    }
    if (!garden && gFlora.on) play(p, p.garden, at, spin(0), p.gardenMs, true, .15f, 1, 5, 1);
    if (!gauge && want) play(p, *want, at, spin(0), 200, true, 1, 0, -1, 2);
}
static void runFx(Obj player, Obj gun, Obj health, bool paused) {
    static std::string last;
    Pack *hero = !gLook.empty() && gLook[0] == '@' ? packById(gLook.substr(1)) : nullptr;
    Pack *weapon = !gGunKey.empty() && gGunKey[0] == '#' ? packById(packIdOf(gGunKey)) : nullptr;
    static bool ascend = false;
    if (last != gLook + gGunKey) {                 // evoluiu ou trocou: a aura muda junto
        stopFx(); last = gLook + gGunKey;
        ascend = hero && hero->godW && skinOf(*hero) > 0;
    }
    if ((!hero && !weapon) || !gFxMold) { gShotNow = false; return; }
    if (paused) return;
    if (callV<int32_t>(mHealth_get_HP0, health, 1) <= 0) { stopFx(); return; }
    V4 up{0, 0, 0, 1};
    V3 at = callV<V3>(mTransform_get_position0, call(mComponent_get_transform0, player), V3{});
    if (gShotNow && weapon) if (Obj go = call(mGun_get_gunObj0, gun)) {
        Obj t = call(mGameObject_get_transform0, go);
        V4 q = callV<V4>(mTransform_get_rotation0, t, up);
        V3 p = callV<V3>(mTransform_get_position0, t, at);
        p.x += (1 - 2 * (q.y * q.y + q.z * q.z)) * .75f;                 // um pouco a frente, na direcao da mira
        p.y += 2 * (q.x * q.y + q.w * q.z) * .75f;
        play(*weapon, weapon->fx[FX_SHOT], p, q, 40, false);
    }
    gShotNow = false;
    if (hero) {
        int64_t n = nowMs();
        V3 m = get<V3>(player, fPlayerController_moveVec);
        if (n - gTrailAt > 170 && fabsf(m.x) + fabsf(m.y) > .01f) { gTrailAt = n; play(*hero, hero->fx[FX_TRAIL], at, up, 70, false, 1, 0); }
        bool aura = false;
        const Frames *mine = gFlora.on && gFlora.id == hero->id && !hero->aura2.empty() ? &hero->aura2 : &hero->fx[FX_AURA];
        for (auto &l : gLive) if (l.busy && l.loop && !l.tag) { if (l.f != mine) { drop(l); continue; } aura = true; place(il2cpp_gchandle_get_target(l.tr), at, up); }
        runDash(player, *hero, at);
        if (ascend) {                              // vira deus: a explosao da transformacao esconde a troca do corpo
            ascend = false;
            if (!hero->draw[7].f.empty()) play(*hero, hero->draw[7].f, at, up, hero->draw[7].ms, false, 3, 10);
        }
        if (!aura) play(*hero, *mine, at, up, 120, true, 1, 0);
    }
    if (weapon && gFlora.id == weapon->id) runGarden(*weapon, at);
    for (auto &l : gLive) if (l.busy) {
        size_t k = (nowMs() - l.start) / l.ms;
        if (!l.loop && k >= l.f->size()) { drop(l); continue; }
        k %= l.f->size();
        if ((int)k == l.shown) continue;
        l.shown = k;
        if (Obj s = fxFrame(*l.p, (*l.f)[k], l.skin)) callO(mSpriteRenderer_set_sprite1, il2cpp_gchandle_get_target(l.sr), s);
    }
}

static void loadBullet(Obj data, const Bullet &b) {
    putRef(data, fGunData_bullet, il2cpp_gchandle_get_target(b.go));
    if (b.sfx) putRef(data, fGunData_gunshotSFX, il2cpp_gchandle_get_target(b.sfx));
    put<float>(data, fGunData_damage, b.dmg);
    put<float>(data, fGunData_projectileSpeed, b.speed);
    put<float>(data, fGunData_knockback, b.kb);
    put<int32_t>(data, fGunData_bounce, b.bounce);
    put<int32_t>(data, fGunData_piercing, b.pierce);
}

static std::string gunKey(Obj data) {
    for (auto &f : gFused) if (il2cpp_gchandle_get_target(f.second.data) == data) return f.first;
    for (auto &e : gGuns) if (il2cpp_gchandle_get_target(e.h) == data) return e.key;
    return "";
}

// ---------------------------------------------------------------- armas com funcionamento proprio
// O tiro do jogo sai normalmente (municao, som e upgrades continuam valendo) e aqui a gente assume a direcao dele.
enum { COMBO = 1, SEAL, BOOMERANG, SOULS, GARDEN, TURRET };
enum { WILD = 20 };                                // bala solta por upgrade do jogo (ao recarregar, no ultimo tiro, para tras...)
struct Shot {
    uintptr_t proj, go, tr;
    int kind, step;                                // kind = desenho (quadro de fx_bala); step = fase do movimento
    float age, next, ang, size, reach, sweep;      // reach: raio do dano; sweep: tempo ate varrer a area de novo
    V3 pos, dir, see;                              // see: posicao suavizada do desenho
    uintptr_t glow;                                // contorno dos mortos-vivos
    uintptr_t sr, art;                             // desenho e o transform dele
    float ghost, kick, late;                       // kick: pulo ao atirar; late: segundos sem perseguir depois de bater
    int shown, left, pose;                         // pose: animacao atual dos invocados
    float clock; bool flip;
    int body;                                      // monstro do jogo que voltou a vida: 1 + indice em gRaised; 0 = desenho do pacote
    bool extra;                                    // nao foi um tiro da arma: nao devolve municao
    uintptr_t of;                                  // feixe: a torreta que o segura (o "go" dela)
    float boost;                                   // torreta: segundos de turbo que o aviao de papel deu
};
static std::vector<Shot> gShots;
static float gAimX = 1, gAimY = 0;
static V3 gLast;                                   // onde a adaga parou
static int gOwed = 0;                              // acertos finais ainda nao contados
static float gCorpses = 0;                         // acertos acumulados do necromante
static int gLastAmmo = -1, gRefund = 0;         // gRefund: municao ja devolvida neste pente
static float gExtra = 1;                           // corrige o dano dos golpes extras para a base da arma

static struct { float size = 1, speed = 1, rate = 1; int shots = 1, pierce = 0, bounce = 0; } gSt;      // upgrades do jogo, ja somados
static float easeOut(float t) { t = 1 - clampf(t, 0, 1); return 1 - t * t * t; }
static float pop(float t) { t = clampf(t, 0, 1) - 1; return 1 + 2.4f * t * t * t + 1.4f * t * t; }                 // cresce, passa um pouco e assenta
static float M(const Mec &m, const char *k) { auto i = m.find(k); return i == m.end() ? 0 : i->second; }

// "dano*1.3,petalas+2,ondas=1"
static void applyOps(Mec &m, const std::string &ops) {
    for (auto &o : split(ops, ',')) {
        size_t i = o.find_first_of("*+-=");
        if (i == std::string::npos || i == 0) continue;
        float v = strtof(o.c_str() + i + 1, nullptr);
        if (!std::isfinite(v)) continue;
        float &x = m[o.substr(0, i)];
        x = o[i] == '*' ? x * v : o[i] == '+' ? x + v : o[i] == '-' ? x - v : v;
        x = clampf(x, -100000, 100000);
    }
}
static int evoOf(const std::string &key) { size_t i = key.find('!'); return i == std::string::npos ? -1 : atoi(key.c_str() + i + 1); }
static std::string packIdOf(const std::string &key) { return key.empty() || key[0] != '#' ? "" : key.substr(1, key.find('!') == std::string::npos ? key.npos : key.find('!') - 1); }

static std::map<std::string, std::set<int>> gTaken; // cartas do heroi ja pegas nesta partida
static Mec mecOf(const Pack &p, int evo) {
    Mec m = p.mec;
    for (auto &u : p.ups) for (int i = 0; i < u.count; i++) applyOps(m, u.field);
    if (auto t = gTaken.find(p.id); t != gTaken.end()) for (int i : t->second) if (i < (int)p.skills.size()) applyOps(m, p.skills[i].ops);
    if (evo >= 0 && evo < (int)p.evos.size()) applyOps(m, p.evos[evo].ops);
    return m;
}

// escreve os numeros atuais na ficha da arma
static void writeMec(Pack &p, const std::string &key, Fused &f) {
    Obj data = il2cpp_gchandle_get_target(f.data);
    if (!data || !p.type) return;
    Mec m = mecOf(p, evoOf(key));
    put<float>(data, fGunData_shotCooldown, clampf(M(m, "intervalo") * (gFlora.on && gFlora.id == p.id ? .7f : 1), .04f, 5));       // transformado, atira mais rapido
    put<int32_t>(data, fGunData_maxAmmo, (int)clampf(M(m, "pente"), 1, 400));
    put<float>(data, fGunData_reloadDuration, clampf(M(m, "recarga"), .1f, 10));
    put<int32_t>(data, fGunData_numOfProjectiles, (int)clampf(M(m, "tiros"), 1, 20));
    put<float>(data, fGunData_spread, clampf(M(m, "abertura"), 0, 360));
    for (size_t i = 0; i < f.bullets.size(); i++) {
        Bullet &b = f.bullets[i];
        b.dmg = clampf(M(m, "dano"), .1f, 100000) * (p.type == COMBO && i == 2 ? fmaxf(1, M(m, "golpe3")) : 1);
        b.speed = clampf(M(m, "velocidade"), 1, 60);
        b.kb = clampf(M(m, "empurrao"), 0, 50);
        b.pierce = (int)clampf(M(m, "perfurar"), 0, 999);
        b.bounce = 0;
    }
    loadBullet(data, f.bullets[gBulletAt % f.bullets.size()]);
}

static std::string bulletTag(const Pack &p, int kind) { return "ModLeve-" + p.id + "-" + std::to_string(kind); }
static V3 posOf(Obj tr) { return callV<V3>(mTransform_get_position0, tr, V3{}); }
static void vel(Obj proj, float x, float y) { float v[2] = {x, y}; void *a[] = {v}; call(mProjectile_set_vector1, proj, a); }
static void sizeOf(Shot &s, Obj proj, float size, float radius) {   // radius: alcance do dano em unidades do jogo
    s.size = size;
    s.reach = radius;
    callF(mProjectile_set_size1, proj, size);
    put<float>(proj, fProjectile_radiu, radius / fmaxf(.1f, size));
}

static Shot *track(Obj proj, int kind, bool extra) {
    Obj go = proj ? call(mComponent_get_gameObject0, proj) : nullptr;
    if (!go || gShots.size() >= 160) return nullptr;
    Shot s{};
    s.proj = il2cpp_gchandle_new(proj, false);
    s.go = il2cpp_gchandle_new(go, false);
    Obj t = call(mGameObject_get_transform0, go);
    s.tr = il2cpp_gchandle_new(t, false);
    s.kind = kind; s.extra = extra; s.pos = s.see = posOf(t); s.pos.z = 0; s.shown = -1;
    auto r = parts(go, kSpriteRenderer);
    if (!r.empty()) { s.sr = il2cpp_gchandle_new(r[0], false); s.art = il2cpp_gchandle_new(call(mComponent_get_transform0, r[0]), false); }
    struct { float x, y; } v = get<decltype(v)>(get<Obj>(proj, fProjectile_move), fMoveComponent2D__vector);
    float l = sqrtf(v.x * v.x + v.y * v.y);
    s.dir = l > .01f ? V3{v.x / l, v.y / l, 0} : V3{gAimX, gAimY, 0};
    s.ang = atan2f(s.dir.y, s.dir.x);
    gShots.push_back(s);
    return &gShots.back();
}
static void forget(Shot &s) { il2cpp_gchandle_free(s.proj); il2cpp_gchandle_free(s.go); il2cpp_gchandle_free(s.tr); if (s.glow) il2cpp_gchandle_free(s.glow); if (s.sr) { il2cpp_gchandle_free(s.sr); il2cpp_gchandle_free(s.art); } s.proj = 0; }
static void release(Shot &s) {
    Obj t = il2cpp_gchandle_get_target(s.tr), pool = getStatic<Obj>(kObjectPooler, fObjectPooler_SharedInstance);
    if (t && pool) callO(mObjectPooler_Release1, pool, t);
    forget(s);
}

static Shot *spawn(const Pack &p, Obj gun, int kind, V3 at, float ang, float dmg, float size, float radius) {
    if (gShots.size() >= 110) return nullptr;      // sobra vaga para os tiros da propria arma (e poupa o celular)
    Obj fac = getStatic<Obj>(kProjectileFactory, fProjectileFactory_SharedInstance), rec = call(mGun_GetProjectileRecipe0, gun);
    if (!fac || !rec) return nullptr;
    putRef(rec, fProjectileRecipe_objectPoolTag, il2cpp_string_new(bulletTag(p, kind).c_str()));
    float dir[2] = {cosf(ang), sinf(ang)};
    uint8_t sec = 1;
    dmg *= gExtra;
    void *a[] = {rec, dir, &at, &dmg, &sec};
    Shot *s = track(call(mProjectileFactory_SpawnProjectile5, fac, a), kind, true);
    if (!s) return nullptr;
    s->dir = {dir[0], dir[1], 0}; s->ang = ang;
    sizeOf(*s, il2cpp_gchandle_get_target(s->proj), size, radius * (kind ? gSt.size : 1));       // o machado gemeo ja vem com o tamanho certo
    return s;
}

// poe o desenho na tela: quadro da animacao, posicao suave (a fisica anda a 50 por segundo), angulo e tamanho
static void show(Pack &p, Shot &s, int look, V3 at, float ang, float size, float dt, float clock = -1) {
    auto it = p.draw.find(look);
    Obj sr = s.sr ? il2cpp_gchandle_get_target(s.sr) : nullptr, art = s.art ? il2cpp_gchandle_get_target(s.art) : nullptr;
    if (it == p.draw.end() || !sr || !art || it->second.f.empty()) return;
    Draw &d = it->second;
    if (d.turn) { ang = 0; s.flip = cosf(s.ang) < 0; }        // para a esquerda, gira ao contrario
    int n = d.f.size(), k = (int)((clock < 0 ? s.age : clock) * 1000 / d.ms);
    if (k >= n) k = d.from < 0 ? n - 1 : d.from + (k - d.from) % (n - d.from);
    int id = look * 100 + k;
    if (id != s.shown) if (Obj f = fxFrame(p, d.f[k], skinOf(p))) { s.shown = id; callO(mSpriteRenderer_set_sprite1, sr, f); }
    float z = size / fmaxf(.05f, s.size), v3[3] = {s.flip ? -z : z, z, 1};
    void *za[] = {v3};
    call(mTransform_set_localScale1, art, za);
    place(art, at, spin(ang));
    if (!d.ghost.empty() && (s.ghost += dt) * 1000 >= d.every) { s.ghost = 0; play(p, d.ghost, at, spin(ang), d.ghostMs, false, size, 1); }
}

// ---------------- mortos-vivos: o desenho e do proprio inimigo do jogo, com outra cor e contorno aceso
struct Raised { std::string name; std::vector<uintptr_t> f; };
static std::vector<Raised> gRaised;
static uintptr_t gGlowMold;                        // SpriteRenderer de cor chapada (o do rastro do dash): vira o contorno
static int raiseBody(Obj enemy) {
    Obj sp = nullptr;
    for (Obj x : parts(call(mComponent_get_gameObject0, enemy), kSpriteRenderer)) { Obj q = call(mSpriteRenderer_get_sprite0, x); if (q && asset(q) != "T_Circle") { sp = q; break; } }
    if (!sp) return 0;
    std::string n = asset(sp), base = n;
    size_t u = n.find_last_of('_');
    if (u != std::string::npos && u + 1 < n.size() && n.find_first_not_of("0123456789", u + 1) == std::string::npos) base = n.substr(0, u + 1);
    for (size_t i = 0; i < gRaised.size(); i++) if (gRaised[i].name == base) return i + 1;
    if (gRaised.size() >= 40) return 0;
    std::map<int, Obj> frames;                     // quadros irmaos: "Nome_0", "Nome_1"...
    if (base != n) for (Obj q : allOf(kSprite)) {
        std::string m = asset(q);
        if (m.size() > base.size() && m.size() < base.size() + 3 && !m.compare(0, base.size(), base) && m.find_first_not_of("0123456789", base.size()) == std::string::npos) frames[atoi(m.c_str() + base.size())] = q;
    }
    if (frames.empty()) frames[0] = sp;
    Raised b{base, {}};
    for (auto &q : frames) if (b.f.size() < 12) b.f.push_back(il2cpp_gchandle_new(q.second, false));
    gRaised.push_back(b);
    return gRaised.size();
}
static Obj glowMold() {
    if (gGlowMold && il2cpp_gchandle_get_target(gGlowMold)) return il2cpp_gchandle_get_target(gGlowMold);
    for (Obj c : allOf(kCharacterData)) if (asset(c) == "Hina") for (Obj t : parts(get<Obj>(c, fCharacterData_passivePrefab), kSpriteTrail)) if (Obj o = get<Obj>(t, fSpriteTrail_mTrailObject)) gGlowMold = il2cpp_gchandle_new(o, false);
    return gGlowMold ? il2cpp_gchandle_get_target(gGlowMold) : nullptr;
}
static Obj glowOf(Obj art) {                       // contorno guardado como filho do desenho
    for (Obj x : parts(call(mComponent_get_gameObject0, art), kSpriteRenderer)) { Obj g = call(mComponent_get_gameObject0, x); if (asset(g).find("ModLeveBrilho") != std::string::npos) return x; }
    Obj mold = glowMold(), go = mold ? cloneUnder(mold, art) : nullptr;
    if (!go) return nullptr;
    callO(mUObject_set_name1, go, il2cpp_string_new("ModLeveBrilho"));
    callI(mGameObject_set_layer1, go, 9);           // mesma camada das balas: aparece na neblina
    for (Obj x : parts(go, kSpriteTrailObject)) enable(x, false);
    auto r = parts(go, kSpriteRenderer);
    return r.empty() ? nullptr : r[0];
}
static void showBody(Pack &p, Shot &s, V3 at, float size, float walk) {
    Obj sr = s.sr ? il2cpp_gchandle_get_target(s.sr) : nullptr, art = s.art ? il2cpp_gchandle_get_target(s.art) : nullptr;
    if (!sr || !art || s.body > (int)gRaised.size()) return;
    Raised &b = gRaised[s.body - 1];
    Obj f = il2cpp_gchandle_get_target(b.f[(size_t)(s.age * 7) % b.f.size()]);
    if (!f) return;
    float z = size / fmaxf(.05f, s.size), sx = 1, sy = 1, tilt = 0;
    if (s.pose == 5) { float t = easeOut(s.clock / .56f); sy = .12f + .88f * pop(s.clock / .56f); sx = 1.35f - .35f * t; at.y -= .4f * (1 - t); }        // sai do chao
    else if (s.pose == 6) { float t = sinf(clampf(s.clock / .4f, 0, 1) * (float)M_PI); sx = 1 + .25f * t; sy = 1 - .12f * t; at.x += (s.flip ? -.42f : .42f) * t; tilt = (s.flip ? .3f : -.3f) * t; }      // bote
    else if (walk > .1f) { float t = sinf(s.age * 11); sy = 1 + .07f * t; sx = 1 - .05f * t; at.y += .05f * fabsf(t); }
    static const V4 body[4] = {{.72f, 1, .42f, 1}, {1, .86f, .45f, 1}, {.5f, .95f, 1, 1}, {1, .5f, .62f, 1}}, edge[4] = {{.62f, .95f, .2f, .9f}, {1, .8f, .25f, .9f}, {.4f, .94f, .88f, .9f}, {.95f, .3f, .45f, .9f}};
    int k = skinOf(p) & 3;
    if (s.shown != -7) {                           // primeira vez: cor e contorno
        s.shown = -7;
        void *c[] = {(void *)&body[k]};
        call(mSpriteRenderer_set_color1, sr, c);
    }
    callO(mSpriteRenderer_set_sprite1, sr, f);
    float v3[3] = {(s.flip ? -z : z) * sx, z * sy, 1};
    void *za[] = {v3};
    call(mTransform_set_localScale1, art, za);
    place(art, at, spin(tilt));
    if (Obj g = s.glow ? il2cpp_gchandle_get_target(s.glow) : nullptr) {
        callO(mSpriteRenderer_set_sprite1, g, f);
        Obj t = call(mComponent_get_transform0, g);
        V4 e = edge[k];
        e.w = .65f + .25f * sinf(s.age * 5);
        void *c[] = {&e};
        call(mSpriteRenderer_set_color1, g, c);
        scaleTo(t, 1.15f);
        place(t, at, spin(tilt));
    }
}
static bool nearest(Obj tr, V3 &out, Obj *who = nullptr) {
    Obj pool = getStatic<Obj>(kObjectPooler, fObjectPooler_SharedInstance);
    void *a[] = {tr};
    Obj t = pool ? call(mObjectPooler_GetNearEnmey1, pool, a) : nullptr;
    if (!t) return false;
    Obj go = call(mComponent_get_gameObject0, t);
    if (!go || !callV<uint8_t>(mGameObject_get_activeSelf0, go, 0)) return false;
    out = posOf(t);
    if (who) *who = t;
    return true;
}
static void steer(Shot &s, Obj proj, V3 at, V3 to, float speed, float turn, float dt) {
    float want = atan2f(to.y - at.y, to.x - at.x), d = remainderf(want - s.ang, 2 * (float)M_PI);
    s.ang += clampf(d, -turn * dt, turn * dt);
    vel(proj, cosf(s.ang) * speed, sinf(s.ang) * speed);
}
static void turnTo(Obj proj, float ang) { callF(mProjectile_set_angle1, proj, ang * 57.29578f); }
// leva ate um ponto pela velocidade, para o dano do jogo varrer o caminho
static void goTo(Obj proj, V3 at, V3 to, float dt, float max) {
    float k = 1 / fmaxf(.02f, dt * 1.6f), x = (to.x - at.x) * k, y = (to.y - at.y) * k, l = sqrtf(x * x + y * y);
    if (l > max) { x *= max / l; y *= max / l; }
    vel(proj, x, y);
}
// golpes extras: quantos inimigos ainda podem atravessar, contando os upgrades de perfurar e ricochetear
static void extra(Shot &s, Obj proj, int base) { s.left = base + gSt.pierce + gSt.bounce; put<int32_t>(proj, fProjectile_piercing, s.left); }
static bool hitting(Shot &s, Obj proj, float dt) {          // depois de bater, segue reto um instante e so entao procura outro alvo
    int left = get<int32_t>(proj, fProjectile_piercing);
    if (left < s.left) { s.left = left; s.late = .22f; }
    return (s.late -= dt) <= 0;
}
static void hitAgain(Obj proj) {                   // libera os inimigos ja atingidos para um novo corte
    Obj set = get<Obj>(proj, fProjectile_hitCollider);
    if (!set) return;
    static Klass k = nullptr;
    static Method *clear = nullptr;
    if (k != il2cpp_object_get_class(set)) { k = il2cpp_object_get_class(set); clear = findMethod(k, "Clear", 0, ""); }
    call(clear, set);
}

// A bala comum so enxerga um inimigo por vez; os golpes grandes acertam todos na area (mesma receita do MultiProjectile do jogo).
static int hitArea(Pack &p, Obj proj, Obj go, V3 at, float radius) {
    Obj set = get<Obj>(proj, fProjectile_hitCollider);
    if (!set) return 0;
    static Klass k = nullptr;
    static Method *has = nullptr, *add = nullptr;
    if (k != il2cpp_object_get_class(set)) {
        k = il2cpp_object_get_class(set);
        has = findMethod(k, "Contains", 1, ""); add = findMethod(k, "Add", 1, "");
    }
    if (!has || !add) return 0;
    float c[2] = {at.x, at.y};
    int32_t mask = getStatic<int32_t>(kTagLayerUtil, fTagLayerUtil_bulletAtkMask);
    void *a[] = {c, &radius, &mask};
    int sparks = 0;
    for (Obj col : arr(call(mPhysics2D_OverlapCircleAll3, nullptr, a))) {
        void *q[] = {col};
        Obj known = call(has, set, q);
        if (!known || *(uint8_t *)il2cpp_object_unbox(known)) continue;
        call(add, set, q);
        Obj target = call(mComponent_get_gameObject0, col);
        auto hp = target ? parts(target, kHealth) : std::vector<Obj>{};
        if (hp.empty()) continue;
        void *h[] = {target, hp[0]};
        V3 e = posOf(call(mComponent_get_transform0, col));
        if (sparks++ < 3) play(p, p.fx[FX_HIT], e, spin((float)(rand() % 628) / 100), 38, false);
        call(mProjectile_OnTrigger2, proj, h);
        if (!callV<uint8_t>(mGameObject_get_activeSelf0, go, 0)) return sparks;          // acabou a perfuracao
    }
    return sparks;
}

// ---------------- florada: inimigos sao arrastados mexendo na posicao deles; quem tem muita vida resiste
struct Foe { uintptr_t tr; float res; V3 at; };
static std::vector<Foe> gFoes;                     // quem esta perto do heroi; refeito algumas vezes por segundo
struct Hook { uintptr_t tr; float res, left, ang; };
static std::vector<Hook> gHooks;                   // presos no chicote
static void freeFoes() { for (auto &f : gFoes) il2cpp_gchandle_free(f.tr); gFoes.clear(); }
static void endFlora() {
    freeFoes();
    for (auto &h : gHooks) il2cpp_gchandle_free(h.tr);
    gHooks.clear();
    bool was = gFlora.on;
    gFlora.on = false; gFlora.charge = gFlora.left = 0;
    if (Pack *p = was ? packById(gFlora.id) : nullptr) for (auto &f : gFused) if (packIdOf(f.first) == p->id) writeMec(*p, f.first, f.second);
    if (was) stopFx();                             // o runFx pode nao passar mais pelo jardim
    gFlora.fade = 0; gFlora.id.clear();
}
static Obj alive(uintptr_t h) {                    // o jogo guarda e reaproveita os inimigos mortos
    Obj t = il2cpp_gchandle_get_target(h), go = t ? call(mComponent_get_gameObject0, t) : nullptr;
    return go && callV<uint8_t>(mGameObject_get_activeSelf0, go, 0) ? t : nullptr;
}
static void findFoes(V3 me, float radius) {
    freeFoes();
    float c[2] = {me.x, me.y};
    int32_t mask = getStatic<int32_t>(kTagLayerUtil, fTagLayerUtil_bulletAtkMask);
    void *a[] = {c, &radius, &mask};
    std::set<Obj> seen;
    for (Obj col : arr(call(mPhysics2D_OverlapCircleAll3, nullptr, a))) {
        if (gFoes.size() >= 70) break;
        auto hp = parts(call(mComponent_get_gameObject0, col), kHealth);
        if (hp.empty() || callV<uint8_t>(mHealth_get_IsPlayer0, hp[0], 1)) continue;
        Obj tr = call(mComponent_get_transform0, col);
        if (!tr || !seen.insert(tr).second) continue;
        float max = callV<int32_t>(mHealth_get_maxHP0, hp[0], 1);
        gFoes.push_back({il2cpp_gchandle_new_weakref(tr, false), max > 3000 ? .08f : clampf(sqrtf(150 / fmaxf(1, max)), .3f, 1), posOf(tr)});
    }
}
static void shove(Obj tr, V3 at, float dx, float dy, float max) {       // anda no maximo max neste quadro
    float l = sqrtf(dx * dx + dy * dy);
    if (l < 1e-4f || !std::isfinite(l)) return;
    float k = fminf(1, max / l);
    at.x += dx * k; at.y += dy * k;
    void *a[] = {&at};
    call(mTransform_set_position1, tr, a);
}
static void runFlora(Pack &p, Obj gun, Mec &m, V3 me, float dt) {
    if (gFlora.id != p.id) { endFlora(); gFlora.id = p.id; }
    static float scan = 0;
    bool busy = gFlora.on || gFlora.charge >= 1 || !gHooks.empty();
    for (auto &s : gShots) busy |= s.kind == 2 || s.kind == 3;
    if ((scan -= dt) <= 0) { scan = .16f; if (busy) findFoes(me, 9); else if (!gFoes.empty()) freeFoes(); }
    // amarelo: cada flor de polen junta quem estiver em volta. Jardim: o vento carrega todos em roda, sem encostar no heroi
    float ray = clampf(M(m, "raio"), .5f, 6) * gSt.size, force = clampf(M(m, "forca"), 0, 20);
    for (auto &f : gFoes) {
        Obj tr = alive(f.tr);
        if (!tr) continue;
        f.at = posOf(tr);
        float x = 0, y = 0;
        for (auto &s : gShots) if (s.kind == 2 && s.step == 1) {
            float dx = s.see.x - f.at.x, dy = s.see.y - f.at.y, l = sqrtf(dx * dx + dy * dy);
            if (l > .2f && l < ray) { float v = force * (1.25f - .75f * l / ray); x += dx / l * v; y += dy / l * v; }
        }
        if (gFlora.on) {
            float dx = f.at.x - me.x, dy = f.at.y - me.y, l = fmaxf(.05f, sqrtf(dx * dx + dy * dy)), in = l > 2.6f ? -1.3f : l < 2.1f ? 3 : 0;
            x += (dx * in - dy * 2.2f) / l; y += (dy * in + dx * 2.2f) / l;
        }
        shove(tr, f.at, x * f.res * dt, y * f.res * dt, .35f);
    }
    // rosa: quem o chicote pegou vem ate a frente do heroi
    for (auto &h : gHooks) {
        h.left -= dt;
        if (Obj tr = h.left > 0 ? alive(h.tr) : nullptr) { V3 e = posOf(tr); shove(tr, e, me.x + cosf(h.ang) * 1.5f - e.x, me.y + sinf(h.ang) * 1.5f - e.y, 13 * h.res * dt); }
        else { il2cpp_gchandle_free(h.tr); h.tr = 0; }
    }
    gHooks.erase(std::remove_if(gHooks.begin(), gHooks.end(), [](const Hook &h) { return !h.tr; }), gHooks.end());

    auto whirl = [&](int k, float life) {          // redemoinhos que rondam o heroi
        for (int i = 0; i < k; i++) if (Shot *s = spawn(p, gun, 6, me, 0, .45f, 1, .01f)) { s->next = life; s->step = 1; s->dir.z = i * 2 * (float)M_PI / k; }
    };
    auto change = [&](bool on) {
        gFlora.on = on;
        for (auto &f : gFused) if (packIdOf(f.first) == p.id) writeMec(p, f.first, f.second);
        play(p, p.draw[7].f, me, spin(0), p.draw[7].ms, false, 2.6f, 3);
    };
    if (!gFlora.on) {
        if (gFlora.charge < 1 || gFoes.empty()) return;          // cheia, espera aparecer alguem
        gFlora.charge = 1; gFlora.left = clampf(M(m, "duracao"), 1, 40); gFlora.tick = .7f; gFlora.rain = 0;
        change(true);
        spawn(p, gun, 5, me, 0, 1.5f, 1, 3.6f);
        whirl(std::min(6, 2 + (int)M(m, "redemoinhos")), gFlora.left);
        return;
    }
    gFlora.left -= dt;
    if ((gFlora.rain -= dt) <= 0) {                // petalas grandes, perto da camera
        gFlora.rain = .11f;
        play(p, p.draw[8].f, {me.x + (rand() % 2000) / 100.f - 10, me.y + (rand() % 800) / 100.f - 3, 0}, spin((rand() % 100) / 100.f - .5f), p.draw[8].ms, false, .8f + (rand() % 100) / 90.f, 4);
    }
    if ((gFlora.tick -= dt) <= 0 && !gFoes.empty()) {       // flores desabrocham em cima dos inimigos
        gFlora.tick = .42f;
        for (int i = 0, k = std::min((int)gFoes.size(), std::max(1, std::min(10, (int)M(m, "flores")))); i < k; i++) {
            size_t j = i + rand() % (gFoes.size() - i);
            std::swap(gFoes[i], gFoes[j]);
            if (alive(gFoes[i].tr)) spawn(p, gun, 5, {gFoes[i].at.x, gFoes[i].at.y, 0}, 0, .8f, 1, .85f);
        }
    }
    if (gFlora.left <= 0) {                        // fim: o jardim inteiro se solta de uma vez
        gFlora.charge = 0;
        change(false);
        spawn(p, gun, 5, me, 0, 2.2f, 1, 5);
    }
}

// ---------------- torretas: a planta cai no chao e vira uma maquina que luta sozinha
enum { T_CAPSULE = 0, T_TOWER = 5, T_NEEDLE, T_BOMB, T_BLAST, T_BEAM, T_ARC };     // 1 a 4 = rebites da propria arma
static int gNextTower = 0;                         // 0 = agulheira, 1 = morteiro, 2 = farol
static float gArcTick = 0;
static float gSumDmg = 1, gSumRate = 1;            // upgrades de invocacao do jogo: valem para as torretas e para os mortos do necromante
static const float TURBO = 1.6f;                   // quanto a torreta acelera com o aviao
static V3 towerHead(const Shot &t) { return {t.see.x, t.see.y + (t.step == 2 ? .67f : .18f), 0}; }
static void setOrder(Shot *s, int order) { if (Obj sr = s && s->sr ? il2cpp_gchandle_get_target(s->sr) : nullptr) callI(mRenderer_set_sortingOrder1, sr, order); }
static void buildTower(Pack &p, Obj gun, const Mec &m, V3 me, V3 at) {
    int cap = std::max(1, std::min(12, (int)(M(m, "torretas") + .01f) + gSt.shots - 1)), have = 0;
    float ang = atan2f(at.y - me.y, at.x - me.x), rad = fmaxf(1.2f, hypotf(at.x - me.x, at.y - me.y));
    bool fly = M(m, "orbita") > 0;
    for (int k = 0; k < 8 && !fly; k++) {          // nao nasce em cima de outra: procura um lugar vago em volta
        bool free = true;
        for (auto &x : gShots) free &= !x.proj || x.kind != T_TOWER || hypotf(x.see.x - at.x, x.see.y - at.y) > 1.15f;
        if (free) break;
        float a = ang + (k / 2 + 1) * (k % 2 ? -.75f : .75f);
        at = {me.x + cosf(a) * rad, me.y + sinf(a) * rad, 0};
    }
    Shot *old = nullptr, *far = nullptr;
    auto away = [&](const Shot &x) { return hypotf(x.see.x - me.x, x.see.y - me.y); };
    for (auto &x : gShots) if (x.proj && x.kind == T_TOWER && x.age < 900) { have++; if (!old || x.age > old->age) old = &x; if (!far || away(x) > away(*far)) far = &x; }
    if (have >= cap && far && away(*far) > 4.5f) far->age = 1000;      // cheio: a que ficou para tras da lugar a nova
    else if (have >= cap && old) {                 // todas por perto: a planta conserta a mais antiga
        old->age = fminf(old->age, .6f);
        play(p, p.fx[FX_HIT], towerHead(*old), spin(0), 60, false, 1.4f, 4);
        return;
    }
    Shot *t = spawn(p, gun, T_TOWER, at, 0, 1, 1, .01f);
    if (!t) return;
    int n[3] = {};                                 // levanta o tipo que esta faltando; empatou, segue a fila
    for (auto &x : gShots) if (x.proj && x.kind == T_TOWER && x.age < 900 && &x != t) n[x.step % 3]++;
    int type = gNextTower++ % 3;
    for (int k = 1, first = type; k < 3; k++) if (n[(first + k) % 3] < n[type]) type = (first + k) % 3;
    t->step = type; t->next = .1f; t->dir = {ang, 0, 0}; t->flip = t->step != 2 && cosf(ang) < 0;
    t->pos = {atan2f(at.y - me.y, at.x - me.x), hypotf(at.x - me.x, at.y - me.y), 0};       // no voo: angulo e distancia ate o heroi
    setOrder(t, 2);
}
static void runArcs(Pack &p, Obj gun, const Mec &m, V3 me, float dt) {     // cerca eletrica: heroi -> torretas -> heroi
    if (M(m, "raios") <= 0 || (gArcTick -= dt) > 0) return;
    gArcTick = clampf(.55f / (gSt.rate * gSumRate), .2f, 2);
    std::vector<V3> pts{me};
    for (auto &s : gShots) if (s.proj && s.kind == T_TOWER && s.age > .6f && s.age < 900 && hypotf(s.see.x - me.x, s.see.y - me.y) < 9) pts.push_back(towerHead(s));
    size_t n = pts.size();
    if (n < 2) return;
    for (size_t i = 0; i < (n == 2 ? 1 : n); i++) {
        V3 a = pts[i], b = pts[(i + 1) % n];
        float l = hypotf(b.x - a.x, b.y - a.y);
        if (l < .4f) continue;
        Shot *s = spawn(p, gun, T_ARC, {(a.x + b.x) / 2, (a.y + b.y) / 2, 0}, atan2f(b.y - a.y, b.x - a.x), .7f * gSumDmg, 1, .01f);
        if (s) { s->next = l; setOrder(s, 4); }
    }
}

// O poder emprestado da Scarlett e um aviao de papel que o proprio jogo lanca. Por onde ele passa, as torretas ganham turbo e conserto;
// no caminho ele solta duas bombas de luz.
struct Plane { uintptr_t go, tr; bool on; float age; int bombs; V3 last; };
static std::vector<Plane> gPlanes;                 // o jogo reaproveita os mesmos objetos: cada um so e procurado uma vez
static void endPlanes() { for (auto &a : gPlanes) { il2cpp_gchandle_free(a.go); il2cpp_gchandle_free(a.tr); } gPlanes.clear(); }
static void findPlanes(const Pack &p) {
    std::string name = "ModLeve-" + p.id + "-" + split(p.powers, ',')[0];
    void *a[] = {typeOf(kSpriteFX)};
    for (Obj fx : arr(call(mUObject_FindObjectsOfType1, nullptr, a))) {
        Obj tr = call(mComponent_get_transform0, fx);
        for (int up = 0; tr && up < 3; up++, tr = call(mTransform_get_parent0, tr)) {       // a animacao pode estar em um filho
            Obj go = call(mComponent_get_gameObject0, tr);
            if (!go || asset(go).compare(0, name.size(), name)) continue;
            bool known = false;
            for (auto &x : gPlanes) known |= il2cpp_gchandle_get_target(x.go) == go;
            if (!known && gPlanes.size() < 24) gPlanes.push_back({il2cpp_gchandle_new(go, false), il2cpp_gchandle_new(tr, false), false, 0, 0, {}});
            break;
        }
    }
}
static void runPlanes(Pack &p, Obj gun, const Mec &m, float dt) {
    static float scan = 0;
    if ((scan -= dt) <= 0) { scan = .25f; findPlanes(p); }
    for (auto &a : gPlanes) {
        Obj go = il2cpp_gchandle_get_target(a.go), tr = il2cpp_gchandle_get_target(a.tr);
        if (!go || !tr || !callV<uint8_t>(mGameObject_get_activeInHierarchy0, go, 0)) { a.on = false; continue; }
        V3 at = posOf(tr);
        if (!a.on || hypotf(at.x - a.last.x, at.y - a.last.y) > 3) { a.on = true; a.age = 0; a.bombs = 0; a.last = at; }       // decolou agora
        a.age += dt;
        float dx = at.x - a.last.x, dy = at.y - a.last.y, l2 = dx * dx + dy * dy;
        for (auto &t : gShots) if (t.proj && t.kind == T_TOWER && t.age > .6f && t.age < 900) {
            float k = l2 > 1e-6f ? clampf(((t.see.x - a.last.x) * dx + (t.see.y - a.last.y) * dy) / l2, 0, 1) : 0;
            if (hypotf(a.last.x + dx * k - t.see.x, a.last.y + dy * k - t.see.y) > 1.7f) continue;
            if (t.boost < 3.5f) play(p, p.fx[FX_HIT], towerHead(t), spin(0), 45, false, 1.3f, 4);
            t.boost = 4 + clampf(M(m, "aviao_turbo"), 0, 20);
            t.age = .61f;                          // conserta: o tempo de vida recomeca
        }
        a.last = at;
        if (a.bombs < std::min(8, 2 + (int)M(m, "aviao_bombas")) && a.age > .16f * (a.bombs + 1)) {
            a.bombs++;
            spawn(p, gun, T_BLAST, {at.x, at.y, 0}, 0, .9f * gSumDmg, 1, clampf(M(m, "raio"), .3f, 6) * .8f);
        }
    }
}

static void endShots() { for (auto &s : gShots) if (s.proj) release(s); gShots.clear(); }

static float modify(Obj mod, float base) { void *a[] = {&base}; return callV<float>(mStatMod_Modify1, mod, base, a); }
static float summonStat(int s) {                   // multiplicador atual de uma estatistica da partida
    Obj stats = gRun ? il2cpp_gchandle_get_target(gRun) : nullptr;
    void *a[] = {&s};
    Obj mod = stats ? call(mStatsHolder_get_Item1, stats, a) : nullptr;
    return mod ? clampf(modify(mod, 1), .2f, 50) : 1;
}

static void runMec(Obj player, Obj gun, Obj ammo, Obj gunData, bool paused) {
    static int64_t last = 0;
    int64_t n = nowMs();
    float dt = clampf((n - last) / 1000.f, .001f, .05f) * clampf(gSpeedSet, .1f, 5);
    last = n;
    Pack *p = packById(packIdOf(gGunKey));
    if (!p || !p->type || gunKey(gunData) != gGunKey) { if (!gShots.empty()) endShots(); if (!gFlora.id.empty()) endFlora(); gLastAmmo = -1; return; }
    if (paused) return;
    if (p->type != GARDEN && !gFlora.id.empty()) endFlora();
    Mec m = mecOf(*p, evoOf(gGunKey));
    V3 me = posOf(call(mComponent_get_transform0, player));
    if (gShotNow || gFrame % 10 == 0) if (Obj rec = call(mGun_GetProjectileRecipe0, gun)) if (auto f = gFused.find(gGunKey); f != gFused.end() && !f->second.bullets.empty()) {
        const Bullet &b = f->second.bullets[gBulletAt % f->second.bullets.size()];
        gSt.size = clampf(get<float>(rec, fProjectileRecipe_size), .4f, 3);
        gSt.speed = clampf(get<float>(rec, fProjectileRecipe_projectileSpeed) / fmaxf(.1f, b.speed), .4f, 3);
        gSt.pierce = std::max(0, std::min(20, get<int32_t>(rec, fProjectileRecipe_piercing) - b.pierce));
        gSt.bounce = std::max(0, std::min(20, get<int32_t>(rec, fProjectileRecipe_bounce) - b.bounce));
        gSt.rate = clampf(M(m, "intervalo") / fmaxf(.02f, callV<float>(mGun_get_shotCooldown0, gun, M(m, "intervalo"))), .4f, 5);
        gSt.shots = std::max(1, std::min(20, callV<int32_t>(mGun_get_numOfProjectiles0, gun, 1)));
        gSumDmg = summonStat(S_SUMDMG); gSumRate = summonStat(S_SUMRATE);
    }
    if (auto f = gFused.find(gGunKey); f != gFused.end() && !f->second.bullets.empty())
        gExtra = clampf(M(m, "dano"), .1f, 100000) / fmaxf(.1f, f->second.bullets[gBulletAt % f->second.bullets.size()].dmg);
    float size = clampf(M(m, "tamanho") * gSt.size, .3f, 6), speed = clampf(M(m, "velocidade") * gSt.speed, 1, 60);

    // Adota as balas da arma que acabaram de nascer. Procurar na cena inteira e caro: fora da hora do tiro, so 1 a cada 4 quadros.
    // Logo antes de um tiro procura sempre, para uma bala solta mais antiga nao ser confundida com as do tiro.
    static int idle = 0;
    if (gShotNow || gShotSoon || ++idle >= 4) {
        idle = 0;
        std::set<Obj> known;
        for (auto &s : gShots) known.insert(il2cpp_gchandle_get_target(s.proj));
        void *a[] = {typeOf(kProjectile)};
        std::string prefix = "ModLeve-" + p->id + "-";
        std::vector<std::pair<Obj, int>> fresh, loose;
        for (Obj o : arr(call(mUObject_FindObjectsOfType1, nullptr, a))) {
            if (known.count(o)) continue;
            std::string name = asset(o);
            if (name.compare(0, prefix.size(), prefix)) continue;
            if (p->type == TURRET && !isdigit((unsigned char)name.c_str()[prefix.size()])) continue;       // o aviao nao e tiro da arma
            (gShotNow && !get<uint8_t>(o, fProjectile_isSecondary) ? fresh : loose).push_back({o, atoi(name.c_str() + prefix.size())});
        }
        if ((int)fresh.size() > gSt.shots) {       // no mesmo quadro saiu tiro e bala de upgrade: os da arma sao os mais perto da mira
            Obj go = call(mGun_get_gunObj0, gun);
            V4 q = go ? callV<V4>(mTransform_get_rotation0, call(mGameObject_get_transform0, go), V4{0, 0, 0, 1}) : V4{0, 0, 0, 1};
            float mx = 1 - 2 * (q.y * q.y + q.z * q.z), my = 2 * (q.x * q.y + q.w * q.z);
            auto off = [&](Obj o) { struct { float x, y; } v = get<decltype(v)>(get<Obj>(o, fProjectile_move), fMoveComponent2D__vector); return -(v.x * mx + v.y * my) / fmaxf(.01f, sqrtf(v.x * v.x + v.y * v.y)); };
            std::stable_sort(fresh.begin(), fresh.end(), [&](auto &x, auto &y) { return off(x.first) < off(y.first); });
            loose.insert(loose.end(), fresh.begin() + gSt.shots, fresh.end());
            fresh.resize(gSt.shots);
        }
        for (auto &f : loose) if (Shot *s = track(f.first, WILD, true)) { sizeOf(*s, f.first, gSt.size, .28f * gSt.size); extra(*s, f.first, 0); }
        float ax = 0, ay = 0;
        size_t had = gShots.size();
        for (auto &f : fresh) { Shot *s = track(f.first, f.second, false); if (!s) break; ax += s->dir.x; ay += s->dir.y; }
        if (fabsf(ax) + fabsf(ay) > .2f) { float l = sqrtf(ax * ax + ay * ay); gAimX = ax / l; gAimY = ay / l; }
        float aim = atan2f(gAimY, gAimX);
        int n = gShots.size() - had;
        for (int q = 0; q < n && gShotNow; q++) {
            Shot &s = gShots[had + q];
            Obj o = il2cpp_gchandle_get_target(s.proj);
            float mid = q - (n - 1) / 2.f;
            if (p->type == COMBO) {
                if (M(m, "ondas") > 0 && s.kind < 2) s.kind += 10;                  // evolucao: corte vira onda
                bool wave = s.kind >= 2;
                s.ang = wave ? aim + mid * fminf(.5f, 2.6f / n) : aim + q * 2 * (float)M_PI / n;       // mais balas: cortes cobrem os lados e as costas
                sizeOf(s, o, size, wave ? .75f * size : .55f * size);
                int kind = s.kind;
                float ang = s.ang;
                V3 at = s.pos;                                                      // spawn pode mover o vetor: daqui em diante so copias
                int petals = (int)(M(m, "petala_golpe") + (kind == 2 ? M(m, "petalas") + gSt.bounce : 0));
                for (int i = 0; i < std::min(petals, 16); i++) spawn(*p, gun, 3, at, ang + (i - (petals - 1) / 2.f) * .45f, .35f, .8f, .22f);
            } else if (p->type == SOULS) {
                s.ang = aim + mid * fminf(.3f, 2.4f / n);
                if (M(m, "foice") > 0) { s.kind = 3; s.dir.z = s.ang + (q % 2 ? (float)M_PI : 0); sizeOf(s, o, size, .8f * size); }
                else { sizeOf(s, o, size, .3f * size); extra(s, o, (int)M(m, "atravessa")); }
            } else if (p->type == GARDEN) {
                int kind = s.kind;
                float ang = s.ang = aim + mid * fminf(.5f, 2.6f / n);
                V3 at = s.pos;                                                      // spawn pode mover o vetor: daqui em diante so copias
                sizeOf(s, o, size, kind < 2 ? .75f * size : .1f);
                if (kind < 2) {
                    int petals = std::min(16, (int)(M(m, "petalas") * (kind ? 1 : .5f)) + gSt.bounce + (gFlora.on ? 3 : 0));
                    for (int i = 0; i < petals; i++) spawn(*p, gun, 4, at, ang + (i - (petals - 1) / 2.f) * .4f, .3f, .8f, .24f);
                } else if (kind == 2) {
                    V3 e;
                    Obj tr = il2cpp_gchandle_get_target(s.tr);
                    float far = nearest(tr, e) ? clampf(sqrtf((e.x - at.x) * (e.x - at.x) + (e.y - at.y) * (e.y - at.y)), 1.8f, 4.2f) : 3;
                    s.dir.z = far;
                    for (int i = 0, k = std::min(4, (int)M(m, "polens")); i < k; i++) if (Shot *x = spawn(*p, gun, 2, at, ang + (i % 2 ? -.75f : .75f) * (1 + i / 2), 1, size, .1f)) x->dir.z = far;
                } else {
                    int k = std::min(7, (int)M(m, "chicotes"));
                    for (int i = 1; i <= k; i++) spawn(*p, gun, 3, at, ang + i * 2 * (float)M_PI / (k + 1), 1, size, .1f);
                }
            } else if (p->type == TURRET) {
                s.ang = aim + mid * fminf(.5f, 2.6f / n);
                if (s.kind == T_CAPSULE) sizeOf(s, o, 1, .01f);
                else { sizeOf(s, o, size, .3f * size); extra(s, o, (int)M(m, "atravessa")); }
            } else if (p->type == SEAL) {
                s.ang = aim + mid * fminf(.55f, 3.6f / n);                          // abre em leque para os selos nao cairem uns sobre os outros
                sizeOf(s, o, size, .5f * size);
                s.dir.z = s.ang;
            } else {
                s.ang = aim + mid * fminf(.38f, 2.8f / n);
                sizeOf(s, o, size, .5f * size);
                s.dir.z = 0;
                float ang = s.ang; V3 at = s.pos;
                if (M(m, "espelho") > 0) spawn(*p, gun, 0, at, ang + (float)M_PI, fminf(1, M(m, "espelho")), size, .5f * size);
            }
        }
    }
    int now = callV<int32_t>(mAmmo_get_amount0, ammo, 0);
    if (p->type == COMBO && gLastAmmo > 0 && now == 0)
        for (int i = 0, k = std::min(36, (int)M(m, "iaido")); i < k; i++) spawn(*p, gun, 2, me, i * 2 * (float)M_PI / k, .7f, size, .6f * size);
    if (now > gLastAmmo + 1 || (gLastAmmo <= 0 && now > 0)) gRefund = 0;          // recarregou
    gLastAmmo = now;

    if (p->type == GARDEN) runFlora(*p, gun, m, me, dt);
    if (p->type == TURRET) { runArcs(*p, gun, m, me, dt); runPlanes(*p, gun, m, dt); }
    int towers = 0, slot = 0;
    if (p->type == TURRET) for (auto &s : gShots) towers += s.kind == T_TOWER;
    static float turn = 0;                         // giro comum: os selos ficam espalhados por igual
    turn = remainderf(turn + dt * 2.2f, 2 * (float)M_PI);
    static float heldAt = 0;
    heldAt = remainderf(heldAt + dt * 8, 2 * (float)M_PI);
    int seals = 0, orbit = 0, held = 0, holding = 0;
    if (p->type == BOOMERANG) for (auto &s : gShots) holding += s.kind == 0 && s.step == 2;
    if (p->type == SEAL) for (auto &s : gShots) seals += s.kind == 0;
    static float crowd = 1;                        // muitos selos juntos: desenha menores para nao tapar o jogo
    crowd += (clampf(sqrtf(5.f / fmaxf(1, seals)), .5f, 1) - crowd) * fminf(1, dt * 4);
    size_t count = gShots.size();                  // os que nascerem agora comecam a andar no proximo quadro
    for (size_t i = 0; i < count; i++) {
        Shot s = gShots[i];                        // copia: spawn() pode realocar a lista
        Obj proj = il2cpp_gchandle_get_target(s.proj), go = il2cpp_gchandle_get_target(s.go), tr = il2cpp_gchandle_get_target(s.tr);
        if (!proj || !go || !callV<uint8_t>(mGameObject_get_activeSelf0, go, 0)) {       // o jogo ja recolheu: bateu ou saiu da tela
            if (fabsf(s.see.x - me.x) < 11 && fabsf(s.see.y - me.y) < 6) { play(*p, p->fx[FX_HIT], s.see, spin(s.ang), 38, false); if (p->type == SOULS && s.kind == 0) gLast = s.see, gOwed++; }
            forget(s); gShots[i] = s; continue;
        }
        s.age += dt;
        V3 at = posOf(tr);
        bool done = false, pinned = false, fixed = false;         // pinned: o desenho fica preso no heroi; fixed: fica em "at"
        int look = s.kind;
        float face = s.ang, zoom = 1;
        if (s.kind == WILD) {                      // voa reto para onde o upgrade mandou, com cara de bala e nao do golpe principal
            hitting(s, proj, dt);
            vel(proj, cosf(s.ang) * 13 * gSt.speed, sinf(s.ang) * 13 * gSt.speed);
            turnTo(proj, s.ang);
            look = p->type == COMBO ? 2 : p->type == SOULS ? 0 : p->type == GARDEN ? 4 : p->type == TURRET ? 0 : 1;
            bool mini = p->type == BOOMERANG && p->draw.count(4) && !p->draw[4].f.empty();       // machadinho girando
            if (mini) look = 4;
            zoom = gSt.size * (.4f + .6f * pop(s.age / .1f)) * (p->type == COMBO ? .42f : p->type == BOOMERANG && !mini ? 1.25f : 1);
            done = s.age > .95f;
        } else if (p->type == SOULS) {
            float force = clampf(M(m, "forca"), .05f, 20);
            auto reap = [&](int hits, V3 e) {      // acertos soltam almas e enchem a conta para levantar mais um
                for (int h = 0; h < hits; h++) {
                    int souls = (int)(M(m, "almas") + (rand() % 1000) / 1000.f);
                    for (int j = 0; j < std::min(4, souls); j++) spawn(*p, gun, 1, e, s.ang + 2.2f + (rand() % 180) / 100.f, .5f, .8f, .24f);
                    if (++gCorpses < M(m, "corpos")) continue;
                    gCorpses = 0;
                    int cap = M(m, "mutante") > 0 ? 1 + (gSt.shots - 1) / 2 : std::min(14, (int)M(m, "exercito") + (gSt.shots - 1) * 2), have = 0;
                    Shot *old = nullptr;
                    for (auto &x : gShots) if (x.proj && x.kind == 2) { have++; if (!old || x.age > old->age) old = &x; }
                    if (have < cap) { if (Shot *x = spawn(*p, gun, 2, {e.x, e.y, 0}, 0, force * gSumDmg, 1, .01f)) {
                        x->pose = 5; x->next = .3f; x->dir.z = 1; x->step = 0;
                        V3 w; Obj who = nullptr, sr = x->sr ? il2cpp_gchandle_get_target(x->sr) : nullptr, art = x->art ? il2cpp_gchandle_get_target(x->art) : nullptr;
                        int look = (int)M(m, "monstros");       // 1 = volta o proprio inimigo; 0 = desenho do pacote
                        if (look && nearest(tr, w, &who) && who) x->body = raiseBody(who);
                        if (sr && art) {
                            Obj g = glowOf(art);
                            if (g) { uint8_t on = x->body > 0; void *q[] = {&on}; call(mRenderer_set_enabled1, g, q); callI(mRenderer_set_sortingOrder1, g, 2); x->glow = il2cpp_gchandle_new(g, false); }
                            V4 w1{1, 1, 1, 1};
                            void *c[] = {&w1};
                            call(mSpriteRenderer_set_color1, sr, c);
                        }
                    } }
                    else if (old) { old->dir.z = fminf(M(m, "mutante") > 0 ? 1.6f : 1.15f, old->dir.z + (M(m, "mutante") > 0 ? .1f : .03f)); if (&*old != &gShots[i]) old->age = fminf(old->age, .6f); }   // cheio: alimenta o mais antigo
                }
            };
            if (s.kind == 0) {                     // adaga espectral
                int was = s.left;
                hitting(s, proj, dt);
                if (gOwed) { reap(gOwed, gLast); gOwed = 0; }
                if (s.left < was) reap(was - s.left, at);
                float far = clampf(M(m, "alcance"), 1, 12) / speed;
                vel(proj, cosf(s.ang) * speed * (1.25f - .6f * s.age / far), sinf(s.ang) * speed * (1.25f - .6f * s.age / far));
                turnTo(proj, s.ang);
                zoom = size * (.5f + .5f * pop(s.age / .12f));
                done = s.age > far;
            } else if (s.kind == 1) {              // alma: sobe, faz a curva e persegue
                if (!s.step) { s.step = 1; extra(s, proj, 0); }
                V3 e;
                if (hitting(s, proj, dt) && nearest(tr, e)) steer(s, proj, at, e, (5 + 6 * easeOut(s.age / .5f)) * gSt.speed, s.age < .22f ? 1.5f : 10, dt); else vel(proj, cosf(s.ang) * 6, sinf(s.ang) * 6);
                turnTo(proj, s.ang);
                zoom = gSt.size * (.3f + .7f * pop(s.age / .2f));
                done = s.age > 2.6f;
            } else if (s.kind == 3) {              // foice: abre em espiral em volta do heroi
                float t = s.age / 1.05f, rad = clampf(M(m, "alcance"), 1, 12) * .62f * easeOut(t * 1.4f) + .35f;
                s.dir.z += dt * (9 - 3 * t);
                goTo(proj, at, {me.x + cosf(s.dir.z) * rad, me.y + sinf(s.dir.z) * rad, 0}, dt, 60);
                turnTo(proj, s.ang);
                face = s.dir.z + 1.2f + s.age * 7; zoom = size * (.4f + .6f * pop(s.age / .2f));
                done = t >= 1;
                if ((s.sweep -= dt) <= 0 || done) { s.sweep = .05f; if (int h = hitArea(*p, proj, go, at, .75f * size)) reap(h, at); }
            } else {                               // esqueleto ou aberracao: levanta, anda ate o inimigo e bate
                bool huge = M(m, "mutante") > 0;
                float body = (huge ? 1.f : 1.f) * s.dir.z * gSt.size, life = clampf(M(m, "duracao"), 1, 60), reach = (huge ? 1.55f : .75f) * body;
                s.clock += dt;
                V3 e;
                bool any = nearest(tr, e);
                float dx = any ? e.x - at.x : me.x - at.x, dy = any ? e.y - at.y : me.y - at.y, l = sqrtf(dx * dx + dy * dy);
                float vx = 0, vy = 0;
                if (s.pose == 5) { if (s.clock > .56f) { s.pose = 2; s.clock = 0; } }
                else if (s.pose == 6) {
                    if (s.step && s.clock > .18f) {        // o golpe pega no meio da animacao
                        s.step = 0;
                        put<int32_t>(proj, fProjectile_piercing, 999);
                        hitAgain(proj);
                        hitArea(*p, proj, go, {at.x + (s.flip ? -.4f : .4f) * reach, at.y, 0}, reach);
                    }
                    if (s.clock > .4f) { s.pose = 2; s.clock = 0; }
                } else {
                    float go = clampf(M(m, "passo"), .5f, 12) * gSt.speed * (huge ? .75f : 1), stop = any ? reach * .75f : 1.3f;
                    if (l > stop) { vx = dx / l * go; vy = dy / l * go; if (fabsf(dx) > .15f) s.flip = dx < 0; }
                    for (auto &o : gShots) if (o.proj && o.kind == 2 && o.go != s.go) {      // nao andam empilhados
                        float ox = s.see.x - o.see.x, oy = s.see.y - o.see.y, d2 = ox * ox + oy * oy;
                        if (d2 < .5f && d2 > 1e-5f) { float k = 1.4f / sqrtf(d2); vx += ox * k; vy += oy * k; }
                    }
                    if ((s.next -= dt) <= 0 && any && l < reach * 1.15f) { s.pose = 6; s.clock = 0; s.step = 1; s.next = clampf(M(m, "cadencia") / (gSt.rate * gSumRate), .1f, 10); s.flip = dx < 0; }
                }
                vel(proj, vx, vy);
                look = s.pose; face = 0; zoom = body;
                done = s.age > life;
            }
        } else if (p->type == GARDEN) {
            auto gain = [&](int hits) { if (!gFlora.on) gFlora.charge = fminf(1, gFlora.charge + hits / fmaxf(5, M(m, "carga"))); };
            if (s.kind < 2) {                      // rajada do leque: abre enquanto avanca
                float life = .42f, k = 1.45f * (1 - .75f * s.age / life);
                vel(proj, cosf(s.ang) * speed * k, sinf(s.ang) * speed * k);
                turnTo(proj, s.ang);
                zoom = size * .72f * (.55f + .6f * easeOut(s.age / .3f)) * (gFlora.on ? 1.3f : 1);
                done = s.age >= life;
                if ((s.sweep -= dt) <= 0 || done) { s.sweep = .05f; gain(hitArea(*p, proj, go, {at.x + cosf(s.ang) * .35f * zoom, at.y + sinf(s.ang) * .35f * zoom, 0}, 1.1f * zoom)); }
            } else if (s.kind == 2) {              // polen: voa, para e puxa; no fim desabrocha
                float ray = clampf(M(m, "raio"), .5f, 6) * gSt.size, hold = clampf(M(m, "polen"), .3f, 10);
                if (!s.step) {
                    vel(proj, cosf(s.ang) * 12, sinf(s.ang) * 12);
                    zoom = .35f * pop(s.age / .12f);
                    if (s.age * 12 >= s.dir.z) { s.step = 1; s.clock = 0; hitAgain(proj); }
                } else {
                    vel(proj, 0, 0);
                    s.clock += dt;
                    zoom = ray / 1.45f * (.3f + .7f * pop(s.clock / .28f)) * fmaxf(.25f, fminf(1, (hold - s.clock) / .18f));      // encolhe antes de abrir
                    if (s.dir.x < 5) { s.dir.x = 9; gain(hitArea(*p, proj, go, at, ray * .55f)); }
                    if (s.clock >= hold) {
                        done = true;
                        spawn(*p, gun, 5, at, 0, 1.2f, 1, clampf(M(m, "raio"), .5f, 6) * .62f);
                        for (int j = 0, k = std::min(20, (int)M(m, "explosao") + gSt.bounce); j < k; j++) spawn(*p, gun, 4, at, j * 2 * (float)M_PI / k, .3f, .8f, .24f);
                    }
                }
                turnTo(proj, 0); face = 0;
            } else if (s.kind == 3) {              // chicote: estala, prende e traz
                float reach = clampf(M(m, "alcance"), 1, 12) * (.6f + .4f * gSt.size) * (gFlora.on ? 1.2f : 1), life = .46f;
                goTo(proj, at, me, dt, 90);
                zoom = reach / 2.9f;
                at = {me.x + cosf(s.ang) * reach * .5f, me.y + sinf(s.ang) * reach * .5f, 0}; fixed = true;
                turnTo(proj, s.ang);
                if (s.age > .09f && s.age < .3f && (s.sweep -= dt) <= 0) {
                    s.sweep = .05f;
                    for (int j = 0; j < 4 && callV<uint8_t>(mGameObject_get_activeSelf0, go, 0); j++) { float d = reach * (.2f + .24f * j); gain(hitArea(*p, proj, go, {me.x + cosf(s.ang) * d, me.y + sinf(s.ang) * d, 0}, .17f * reach)); }
                }
                if (!s.step && s.age > .15f) {
                    s.step = 1;
                    if (gFoes.empty()) findFoes(me, 9);
                    for (auto &f : gFoes) {
                        float dx = f.at.x - me.x, dy = f.at.y - me.y, u = dx * cosf(s.ang) + dy * sinf(s.ang), w = fabsf(dy * cosf(s.ang) - dx * sinf(s.ang));
                        Obj tr = u > .5f && u < reach * 1.08f && w < .2f * reach + .25f && gHooks.size() < 40 ? alive(f.tr) : nullptr;
                        if (tr) { gHooks.push_back({il2cpp_gchandle_new_weakref(tr, false), f.res, .5f, s.ang}); s.dir.z = 7; }
                    }
                    // amarelo + rosa: o cometa passa com uma galaxia aberta e as estrelas dela viram uma constelacao que floresce no chao
                    if (!s.extra) for (size_t j = 0; j < count; j++) if (gShots[j].proj && gShots[j].kind == 2 && gShots[j].step == 1 && gShots[j].dir.y < 5) {
                        gShots[j].dir.y = 9;       // uma vez por galaxia
                        V3 c = gShots[j].see;
                        spawn(*p, gun, 7, c, 0, clampf(M(m, "constelacao"), .05f, 20), 1, clampf(M(m, "raio"), .5f, 6) * 1.1f);
                    }
                }
                if (s.age >= life) { done = true; if (s.dir.z > 5) spawn(*p, gun, 5, {me.x + cosf(s.ang) * 1.5f, me.y + sinf(s.ang) * 1.5f, 0}, 0, clampf(M(m, "aperto"), .05f, 20), 1, .95f); }
            } else if (s.kind == 4) {              // petala: persegue
                if (!s.step) { s.step = 1; extra(s, proj, 0); }
                int was = s.left;
                V3 e;
                if (hitting(s, proj, dt) && nearest(tr, e)) steer(s, proj, at, e, 10 * gSt.speed, s.age < .15f ? 0 : 11, dt); else vel(proj, cosf(s.ang) * 7 * gSt.speed, sinf(s.ang) * 7 * gSt.speed);
                if (s.left < was) gain(was - s.left);
                turnTo(proj, s.ang); face = s.ang; zoom = gSt.size * pop(s.age / .16f);
                done = s.age > 2.2f;
            } else if (s.kind == 7) {              // constelacao: liga as estrelas e so entao acerta
                vel(proj, 0, 0); turnTo(proj, 0); face = 0; look = 9; zoom = s.reach / 1.4f;
                if (!s.step && s.age > .27f) { s.step = 1; put<int32_t>(proj, fProjectile_piercing, 999); gain(hitArea(*p, proj, go, at, s.reach)); }
                done = s.age > .72f;
            } else if (s.kind == 5) {              // flor que desabrocha no lugar
                vel(proj, 0, 0); turnTo(proj, 0); face = 0; zoom = s.reach / 1.4f;
                if (!s.step && s.age > .07f) { s.step = 1; put<int32_t>(proj, fProjectile_piercing, 999); gain(hitArea(*p, proj, go, at, s.reach)); }
                done = s.age > .42f;
            } else {                               // redemoinho: ronda o heroi ou caca o inimigo mais proximo
                float before = s.age - dt;
                put<int32_t>(proj, fProjectile_piercing, 999);
                V3 e;
                if (s.step) { s.dir.z += dt * 1.7f; float rad = 3.1f * easeOut(s.age / .8f); goTo(proj, at, {me.x + cosf(s.dir.z) * rad, me.y + sinf(s.dir.z) * rad * .8f, 0}, dt, 20); }
                else if (nearest(tr, e)) steer(s, proj, at, e, 3.4f * gSt.speed, 5, dt); else vel(proj, 0, 0);
                turnTo(proj, 0); face = 0; zoom = gSt.size * .85f * pop(s.age / .3f) * fmaxf(.1f, fminf(1, (s.next - s.age) / .25f));
                if ((int)(before / .4f) != (int)(s.age / .4f)) { hitAgain(proj); gain(hitArea(*p, proj, go, {at.x, at.y - .3f * zoom, 0}, 1.05f * gSt.size)); }
                done = s.age > s.next;
            }
        } else if (p->type == TURRET) {
            if (s.kind == T_CAPSULE) {             // a planta enrolada faz um arco e cai perto do heroi
                float t = clampf(s.age / .32f, 0, 1);         // o ponto de queda acompanha o heroi: correndo ou com o jogo lento, cai sempre perto
                V3 land{me.x + cosf(s.ang) * 1.4f, me.y + sinf(s.ang) * 1.4f, 0};
                at = {s.pos.x + (land.x - s.pos.x) * t, s.pos.y + (land.y - s.pos.y) * t, 0};
                goTo(proj, posOf(tr), at, dt, 30);
                done = t >= 1;
                if (done) buildTower(*p, gun, m, me, land);
                at.y += sinf(t * (float)M_PI) * .9f; fixed = true;
                turnTo(proj, 0); look = 1; face = 0; zoom = pop(s.age / .1f);
            } else if (s.kind < T_TOWER) {         // rebite de luz
                hitting(s, proj, dt);
                vel(proj, cosf(s.ang) * speed, sinf(s.ang) * speed);
                turnTo(proj, s.ang); look = 0; zoom = size * (.5f + .5f * pop(s.age / .1f));
                done = s.age > .75f;
            } else if (s.kind == T_TOWER) {
                put<int32_t>(proj, fProjectile_piercing, 999);
                if (M(m, "orbita") > 0) {          // voa em volta do heroi; quando uma entra ou sai, as outras se ajeitam
                    int idx = slot++;
                    float want = turn * .5f + idx * 2 * (float)M_PI / std::max(1, towers);
                    s.pos.x += remainderf(want - s.pos.x, 2 * (float)M_PI) * fminf(1, dt * 4);
                    s.pos.y += (2.1f + .07f * towers - s.pos.y) * fminf(1, dt * 4);
                    goTo(proj, at, {me.x + cosf(s.pos.x) * s.pos.y, me.y + sinf(s.pos.x) * s.pos.y * .85f + .12f * sinf(s.age * 3 + idx), 0}, dt, 26);
                } else vel(proj, 0, 0);
                turnTo(proj, 0); face = 0;
                float life = clampf(M(m, "duracao"), 1, 35), rate = clampf(M(m, "cadencia") / (gSt.rate * gSumRate * (s.boost > 0 ? TURBO : 1)), .08f, 10);
                if (s.boost > 0) {                 // turbo: treme e solta faiscas
                    if ((int)(s.boost / .45f) != (int)((s.boost - dt) / .45f)) play(*p, p->fx[FX_HIT], towerHead(s), spin(s.boost), 40, false, .6f, 4);
                    s.boost -= dt; zoom = 1.06f + .04f * sinf(s.boost * 25);
                }
                s.kick = fmaxf(0, s.kick - dt * (s.step == 1 ? 2.6f : 8));
                if (s.age < .6f) { look = 10 + s.step; s.clock = s.age; }
                else {
                    V3 h = towerHead(s), e;
                    look = 2 + s.step;
                    bool ready = s.step < 2 && (s.next -= dt) <= 0, any = ready && nearest(tr, e) && hypotf(e.x - h.x, e.y - h.y) < 7.5f;
                    if (ready && !any) s.next = .2f;
                    if (s.step == 0) {             // agulheira: vira para o alvo e atira
                        if (any) {
                            float a = s.dir.x = atan2f(e.y - h.y, e.x - h.x);
                            s.next = rate; s.kick = 1; s.flip = cosf(a) < 0;
                            spawn(*p, gun, T_NEEDLE, {h.x + cosf(a) * .6f, h.y + sinf(a) * .6f, 0}, a, .8f * gSumDmg, 1, .22f);
                        }
                        int dir = std::max(0, std::min(4, (int)lroundf(((float)M_PI / 2 - atan2f(sinf(s.dir.x), fabsf(cosf(s.dir.x)))) / ((float)M_PI / 4))));
                        s.clock = (dir * 3 + (s.kick > .3f ? 2 : (int)(s.age * 3) % 2) + .5f) * .1f;
                    } else if (s.step == 1) {      // morteiro: joga bombas em arco onde o inimigo esta
                        if (any) {
                            s.next = rate * 2.6f; s.kick = 1; s.flip = e.x < h.x;
                            for (int j = 0, k = std::min(6, std::max(1, (int)M(m, "bombas"))); j < k; j++) {
                                float a = (rand() % 628) / 100.f, d = j ? 1.f : 0;
                                V3 from{h.x + (s.flip ? -.2f : .2f), h.y + .4f, 0};
                                if (Shot *b = spawn(*p, gun, T_BOMB, from, 0, 1, 1, .01f)) { b->pos = from; b->dir = {e.x + cosf(a) * d, e.y + sinf(a) * d, 0}; b->next = .5f + j * .09f; setOrder(b, 4); }
                            }
                        }
                        s.clock = (s.kick > 0 ? 4 + fminf(3, (1 - s.kick) * 4) : (int)(s.age * 6) % 4 + .5f) * .1f;
                    } else {                       // farol: um feixe que varre em volta
                        if ((s.late -= dt) < 0) if (Shot *b = spawn(*p, gun, T_BEAM, h, s.dir.x, 1.2f * gSumDmg, 1, .01f)) { s.late = .3f; b->of = s.go; b->dir.z = s.dir.x; setOrder(b, 4); }
                        float a = -s.dir.x / (2 * (float)M_PI);        // s.dir.x: angulo do feixe, escrito por ele
                        s.clock = ((int)((a - floorf(a)) * 8 + .5f) % 8 + .5f) * .1f;
                    }
                }
                done = s.age > life || hypotf(at.x - me.x, at.y - me.y) > 13;
                if (done && M(m, "explode") > 0) spawn(*p, gun, T_BLAST, at, 0, 1.4f * gSumDmg, 1, clampf(M(m, "raio"), .3f, 6) * 1.3f);
            } else if (s.kind == T_NEEDLE) {
                if (!s.step) { s.step = 1; extra(s, proj, 1); }
                V3 e;
                if (hitting(s, proj, dt) && nearest(tr, e)) steer(s, proj, at, e, 15 * gSt.speed, 4, dt); else vel(proj, cosf(s.ang) * 15 * gSt.speed, sinf(s.ang) * 15 * gSt.speed);
                turnTo(proj, s.ang); face = s.ang; look = 5; zoom = gSt.size;
                done = s.age > .8f;
            } else if (s.kind == T_BOMB) {         // pos = de onde saiu, dir = onde cai, next = tempo de voo
                float t = clampf(s.age / s.next, 0, 1);
                at = {s.pos.x + (s.dir.x - s.pos.x) * t, s.pos.y + (s.dir.y - s.pos.y) * t + sinf(t * (float)M_PI) * 1.7f, 0}; fixed = true;
                goTo(proj, posOf(tr), at, dt, 60);
                turnTo(proj, 0); face = 0; look = 6; zoom = gSt.size * (1 + .35f * sinf(t * (float)M_PI));
                done = t >= 1;
                if (done) spawn(*p, gun, T_BLAST, {s.dir.x, s.dir.y, 0}, 0, 1.7f * gSumDmg, 1, clampf(M(m, "raio"), .3f, 6));
            } else if (s.kind == T_BLAST) {
                vel(proj, 0, 0); turnTo(proj, 0); face = 0; look = 8; zoom = s.reach / 1.4f;
                if (!s.step && s.age > .04f) { s.step = 1; put<int32_t>(proj, fProjectile_piercing, 999); hitArea(*p, proj, go, at, s.reach); }
                done = s.age > .38f;
            } else if (s.kind == T_BEAM) {         // preso na torreta que o acendeu; gira e acerta uma vez por volta
                Shot *t = nullptr;
                for (auto &x : gShots) if (x.proj && x.kind == T_TOWER && x.go == s.of && x.age < 900) t = &x;
                if (!t) done = true;
                else {
                    float len = clampf(M(m, "alcance"), .5f, 8) * (.6f + .4f * gSt.size), before = s.dir.z;
                    s.dir.z += clampf(M(m, "giro"), .2f, 12) * sqrtf(gSt.rate * gSumRate * (t->boost > 0 ? TURBO : 1)) * dt;
                    s.ang = remainderf(s.dir.z, 2 * (float)M_PI); t->dir.x = s.ang; t->late = .3f;
                    V3 h = towerHead(*t), c{h.x + cosf(s.ang) * len / 2, h.y + sinf(s.ang) * len / 2, 0};
                    goTo(proj, at, c, dt, 90);
                    turnTo(proj, s.ang); face = s.ang; look = 9; zoom = len / 3 * fminf(1, s.age / .15f);
                    put<int32_t>(proj, fProjectile_piercing, 999);
                    if ((int)(before / 2.1f) != (int)(s.dir.z / 2.1f)) hitAgain(proj);
                    if ((s.sweep -= dt) <= 0) { s.sweep = .05f; for (float d = .35f; d < len; d += .55f) hitArea(*p, proj, go, {h.x + cosf(s.ang) * d, h.y + sinf(s.ang) * d, 0}, .2f + .1f * d); }
                    at = c; fixed = true;
                }
            } else {                               // raio: next = comprimento
                vel(proj, 0, 0); turnTo(proj, s.ang); face = s.ang; look = 13; zoom = s.next / 3; fixed = true;
                if (!s.step) {
                    s.step = 1; put<int32_t>(proj, fProjectile_piercing, 999);
                    for (float d = -s.next / 2 + .2f; d < s.next / 2; d += .5f) hitArea(*p, proj, go, {at.x + cosf(s.ang) * d, at.y + sinf(s.ang) * d, 0}, .34f * gSt.size);
                }
                done = s.age > .28f;
            }
        } else if (p->type == COMBO) {
            if (s.kind < 2) {                      // corte: varre um arco em volta do heroi
                bool ring = M(m, "roda") > 0;
                float life = ring ? .36f : .228f, reach = clampf(M(m, "alcance"), .3f, 8) * size / 1.5f, off = ring ? 0 : reach * .55f;
                goTo(proj, at, {me.x + cosf(s.ang) * off, me.y + sinf(s.ang) * off, 0}, dt, 90);
                at = {me.x + cosf(s.ang) * off, me.y + sinf(s.ang) * off, 0};
                sizeOf(s, proj, size, ring ? reach * 1.25f : reach * .95f);
                pinned = true; zoom = reach * 1.3f / 1.41f;                         // o corte desenhado tem 1.41 de raio
                if (ring) look = 5;
                turnTo(proj, s.ang);
                done = s.age >= life;
            } else if (s.kind == 3) {              // petala: persegue
                if (!s.step) { s.step = 1; extra(s, proj, 0); }
                V3 e;
                float turn = s.age < .15f ? 0 : 11;
                if (hitting(s, proj, dt) && nearest(tr, e)) steer(s, proj, at, e, 10 * gSt.speed, turn, dt); else vel(proj, cosf(s.ang) * 7 * gSt.speed, sinf(s.ang) * 7 * gSt.speed);
                turnTo(proj, s.ang); face = 0; zoom = gSt.size * pop(s.age / .16f);
                done = s.age > 2.4f;
            } else {                               // onda: cresce enquanto avanca
                vel(proj, cosf(s.ang) * speed, sinf(s.ang) * speed);
                turnTo(proj, s.ang);
                look = 2; zoom = size / 1.5f * (.35f + 1.05f * easeOut(s.age / .38f));
                sizeOf(s, proj, size, fmaxf(.7f * size / 1.5f, zoom) * 1.3f);                                 // meia altura da onda desenhada
                done = s.age > .85f;
            }
        } else if (p->type == SEAL) {
            if (s.kind == 0) {
                float life = clampf(M(m, "duracao"), .3f, 30);
                bool ring = M(m, "orbita") > 0;
                if (ring) {                        // sai da mao em espiral e desliza ate a vaga; quando entra ou sai um, os outros se ajeitam
                    int idx = orbit++, lane = idx / 7, in = std::min(7, seals - lane * 7);
                    float want = (lane % 2 ? -turn : turn) + (idx % 7) * 2 * (float)M_PI / fmaxf(1, in), rad = (1.9f + lane * 1.15f) * (.12f + .88f * easeOut(s.age / .7f));
                    s.dir.z += 2.2f * dt * (lane % 2 ? -1 : 1);
                    s.dir.z += remainderf(want - s.dir.z, 2 * (float)M_PI) * fminf(1, dt * (s.age < .7f ? 2.5f : 4.5f));
                    goTo(proj, at, {me.x + cosf(s.dir.z) * rad, me.y + sinf(s.dir.z) * rad * .92f + .1f * sinf(s.age * 3.4f + idx), 0}, dt, 30);
                } else { float v = speed * fmaxf(0, 1 - s.age / .38f); vel(proj, cosf(s.ang) * v, sinf(s.ang) * v); }
                turnTo(proj, s.ang); face = 0; s.kick = fmaxf(0, s.kick - dt * 5); zoom = size / 1.1f * .88f * crowd * (ring ? .3f + .7f * pop(s.age / .45f) : .25f + .75f * pop(s.age / .4f)) * (1 + .2f * s.kick * s.kick);
                if (s.age > .4f && (s.next -= dt) <= 0) {
                    V3 e;
                    if (nearest(tr, e) && fabsf(e.x - at.x) + fabsf(e.y - at.y) < 11) {
                        s.next = clampf(M(m, "cadencia") / gSt.rate, .06f, 10);
                        s.kick = 1;
                        float a = atan2f(e.y - at.y, e.x - at.x);
                        int k = std::min(12, (int)M(m, "orbes"));
                        play(*p, p->fx[FX_SHOT], {at.x + cosf(a) * .35f, at.y + sinf(a) * .35f, 0}, spin(a), 34, false, .8f);
                        for (int j = 0; j < k; j++) spawn(*p, gun, 1, {at.x + cosf(a) * .35f, at.y + sinf(a) * .35f, 0}, a + (j - (k - 1) / 2.f) * .5f, 1, .75f, .25f);
                        for (int j = 0; j < std::min(6, (int)M(m, "meteoro")); j++) if (auto w = p->hab.find("mira"); w != p->hab.end()) play(*p, w->second.f, e, spin(0), w->second.ms, false, 1, 0, 4);
                        for (int j = 0; j < std::min(6, (int)M(m, "meteoro")); j++) spawn(*p, gun, 2, {e.x - 3.2f, e.y + 5.2f + j, 0}, atan2f(-5.2f - j, 3.2f), 1.6f, 1.7f, .85f);
                    } else s.next = .2f;
                }
                done = s.age > life || seals > std::min(18, std::max(1, (int)M(m, "selos")) * gSt.shots);      // +1 bala = mais selos ao mesmo tempo
                if (done) {
                    seals--;
                    for (int j = 0, k = std::min(30, (int)M(m, "explosao") + gSt.bounce); j < k; j++) spawn(*p, gun, 1, at, j * 2 * (float)M_PI / k, .8f, .75f, .25f);
                }
            } else if (s.kind == 1) {              // orbe: persegue de leve
                if (!s.step) { s.step = 1; extra(s, proj, 0); }
                V3 e;
                if (hitting(s, proj, dt) && nearest(tr, e)) steer(s, proj, at, e, 9 * gSt.speed, 6, dt); else vel(proj, cosf(s.ang) * 9 * gSt.speed, sinf(s.ang) * 9 * gSt.speed);
                turnTo(proj, s.ang); zoom = gSt.size * (.3f + .7f * pop(s.age / .16f));
                done = s.age > 2;
            } else {                               // meteoro: cai na diagonal ate o alvo
                vel(proj, cosf(s.ang) * 14, sinf(s.ang) * 14);
                turnTo(proj, s.ang); face = s.ang; zoom = gSt.size * (.35f + .65f * easeOut(s.age / .2f));
                done = s.age > .43f;
            }
        } else if (s.kind == 0) {                  // machado: vai, vira e volta
            float reach = clampf(M(m, "alcance"), 1, 12), far = fmaxf(.15f, 2 * reach / speed);
            if (s.step == 0) {
                float v = speed * fmaxf(.05f, 1 - s.age / far);
                vel(proj, cosf(s.ang) * v, sinf(s.ang) * v);
                if (s.age >= far) {
                    s.step = 1;
                    hitAgain(proj);
                    if (M(m, "estilhacos") > 0) play(*p, p->draw[0].end, at, spin(s.ang), p->draw[0].endMs, false, zoom);
                    for (int j = 0, k = std::min(30, (int)M(m, "estilhacos") + gSt.bounce); j < k; j++) spawn(*p, gun, 1, at, s.ang + j * 2 * (float)M_PI / k, .4f, .8f, .25f);
                }
            } else {
                float dx = me.x - at.x, dy = me.y - at.y, l = sqrtf(dx * dx + dy * dy), hold = M(m, "orbita");
                if (s.step == 1) {
                    float v = fminf(speed * 1.7f, 4 + (s.age - far) * speed * 3);
                    if (l > .01f) vel(proj, dx / l * v, dy / l * v);
                    if (hold > 0 ? l < 1.7f : l < .5f) { s.step = 2; s.next = hold; s.dir.z = atan2f(-dy, -dx); }
                } else {
                    int idx = held++;
                    s.dir.z += dt * 8;
                    if (holding > 1) s.dir.z += remainderf(heldAt + idx * 2 * (float)M_PI / holding - s.dir.z, 2 * (float)M_PI) * fminf(1, dt * 5);     // varios machados: espalha na roda
                    float before = s.next;
                    s.next -= dt;
                    if ((int)(before / .4f) != (int)(s.next / .4f)) hitAgain(proj);
                    goTo(proj, at, {me.x + cosf(s.dir.z) * 1.6f, me.y + sinf(s.dir.z) * 1.6f, 0}, dt, 40);
                }
                if (s.step == 2 && (hold <= 0 || s.next <= 0)) {
                    done = true;
                    play(*p, p->fx[FX_SHOT], me, spin(s.age), 36, false, .9f);                                 // brilho ao pegar
                    if (!s.extra && gLastAmmo > 0 && gRefund < (int)M(m, "devolve")) { gRefund++; gLastAmmo++; callI(mAmmo_GainAmmo1, ammo, 1); }   // limite por pente: senao nunca acaba
                }
            }
            float trail = M(m, "rastro");
            s.pos.z += dt;                         // pos.z serve de relogio do rastro
            if (trail > 0 && s.step < 2 && s.pos.z > fmaxf(.05f, trail)) {
                s.pos.z = 0;
                float a = s.age * 7;
                spawn(*p, gun, 1, at, a, .3f, .7f, .22f);
                spawn(*p, gun, 1, at, a + (float)M_PI, .3f, .7f, .22f);
            }
            turnTo(proj, s.ang); face = -s.age * 17; zoom = size / 1.15f * (.45f + .55f * pop(s.age / .14f)) * fmaxf(.7f, 1 - .08f * (gSt.shots - 1));     // muitos juntos: cada um menor
            done |= s.age > 7;
        } else {                                   // estilhaco
            if (!s.step) { s.step = 1; extra(s, proj, 1); }
            vel(proj, cosf(s.ang) * 11 * gSt.speed, sinf(s.ang) * 11 * gSt.speed);
            turnTo(proj, s.ang); zoom = gSt.size * (.4f + .6f * pop(s.age / .1f)) * fmaxf(.15f, fminf(1, (.5f - s.age) / .14f));
            done = s.age > .5f;
        }
        bool big = s.kind == WILD || p->type == SOULS || p->type == GARDEN || p->type == TURRET ? false : p->type == COMBO ? s.kind != 3 : p->type == SEAL ? s.kind != 1 : s.kind == 0;
        if (big && (done || (s.sweep -= dt) <= 0)) { s.sweep = .05f; hitArea(*p, proj, go, at, s.reach); }
        if (pinned || fixed) s.see = pinned ? me : at;
        else {                                     // antecipa o movimento e corrige aos poucos
            struct { float x, y; } v = get<decltype(v)>(get<Obj>(proj, fProjectile_move), fMoveComponent2D__vector);
            s.see.x += v.x * dt; s.see.y += v.y * dt;
            float dx = at.x - s.see.x, dy = at.y - s.see.y, k = dx * dx + dy * dy > 1 ? 1 : .35f;
            s.see.x += dx * k; s.see.y += dy * k;
        }
        if (p->type == GARDEN || p->type == TURRET) ; else if (p->type == SOULS ? s.kind == 1 : s.kind == 1 || s.kind == 2 || s.kind == 3) if (p->type != COMBO || s.kind != 1) face = look == 3 ? 0 : s.ang;    // ja com a curva deste quadro
        if (s.kind == 2 && s.body > 0) { struct { float x, y; } v = get<decltype(v)>(get<Obj>(proj, fProjectile_move), fMoveComponent2D__vector); showBody(*p, s, s.see, zoom, fabsf(v.x) + fabsf(v.y)); }
        else if (callV<uint8_t>(mGameObject_get_activeSelf0, go, 0)) show(*p, s, look, s.see, face, zoom, dt, (p->type == SOULS && s.kind == 2) || (p->type == GARDEN && s.kind == 2) || (p->type == TURRET && s.kind == T_TOWER) ? s.clock : -1);
        if (done) {
            bool boom = p->type != BOOMERANG || s.kind != 0;
            if (p->type == SOULS && s.kind == 2) look = 2;
            if (boom) if (auto e = p->draw.find(look); e != p->draw.end()) play(*p, e->second.end, s.see, spin(face), e->second.endMs, false, zoom);
            release(s);
        }
        gShots[i] = s;
    }
    gShots.erase(std::remove_if(gShots.begin(), gShots.end(), [](const Shot &s) { return !s.proj; }), gShots.end());
}

// ---------------------------------------------------------------- textos e evolucoes na tela do jogo
static void putText(const std::string &key, const std::u16string &text) {
    Obj k = il2cpp_string_new(key.c_str()), v = il2cpp_string_new_utf16((const uint16_t *)text.data(), (int32_t)text.size());
    for (const char *l : {"EN", "JP", "CH", "BR", "TC", "RU", "SP", "GR", "PL", "IT", "TR", "FR", "KR", "VIE"}) {
        Field f = il2cpp_class_get_field_from_name(kLocalizationSystem, (std::string("localized") + l).c_str());
        Obj d = f ? getStatic<Obj>(kLocalizationSystem, f) : nullptr;
        if (!d) continue;
        static Klass c = nullptr;
        static Method *set = nullptr;
        if (c != il2cpp_object_get_class(d)) { c = il2cpp_object_get_class(d); set = findMethod(c, "set_Item", 2, "String"); }
        void *a[] = {k, v};
        call(set, d, a);
    }
}
static void setKey(Obj o, Field f, const std::string &key) {      // LocalizedString e um struct com um unico campo
    static std::map<std::string, uintptr_t> keep;
    uintptr_t &h = keep[key];
    if (!h) h = il2cpp_gchandle_new(il2cpp_string_new(key.c_str()), false);
    Obj s = il2cpp_gchandle_get_target(h);
    il2cpp_field_set_value(o, f, &s);
}
static Obj emptyLike(Obj arrayObj) { return arrayObj ? il2cpp_array_new(il2cpp_class_get_element_class(il2cpp_object_get_class(arrayObj)), 0) : nullptr; }

static Fused *buildFused(const std::string &key);
static void addEvolutions(Pack &p, Obj data) {     // troca as evolucoes do revolver pelas da arma nova
    Obj old = get<Obj>(data, fGunData_gunEvolutions);
    auto src = list(old);
    if (p.evos.size() != 3 || src.empty()) return;             // a tela do jogo sorteia ate achar 3 diferentes: com menos, travaria
    Klass lk = il2cpp_object_get_class(old);
    Method *ctor = findMethod(lk, ".ctor", 0, ""), *add = findMethod(lk, "Add", 1, "GunEvolution");
    if (!ctor || !add) return;
    Obj l = il2cpp_object_new(lk);
    call(ctor, l);
    std::vector<Obj> forms;
    for (size_t i = 0; i < p.evos.size(); i++) {
        std::string id = "#" + p.id + "!" + std::to_string(i), txt = "modleve_" + p.id + "_evo" + std::to_string(i);
        Fused *f = buildFused(id);
        void *a[] = {src[i % src.size()]};
        Obj e = f ? call(mUObject_Instantiate1, nullptr, a) : nullptr;
        if (!e) continue;
        putText(txt, p.evos[i].name); putText(txt + "_d", p.evos[i].desc);
        setKey(e, fGunEvolution_nameStrID, txt); setKey(e, fGunEvolution_desStrID, txt + "_d");
        if (Obj s = fxFrame(p, p.evos[i].icon)) putRef(e, fGunEvolution_icon, s);
        putRef(e, fGunEvolution_gunData, il2cpp_gchandle_get_target(f->data));
        if (Obj x = emptyLike(get<Obj>(e, fGunEvolution_statChanges))) putRef(e, fGunEvolution_statChanges, x);
        if (Obj x = emptyLike(get<Obj>(e, fGunEvolution_effects))) putRef(e, fGunEvolution_effects, x);
        callO(add, l, e);
        forms.push_back(il2cpp_gchandle_get_target(f->data));
    }
    if (list(l).size() != 3) return;
    putRef(data, fGunData_gunEvolutions, l);
    for (Obj f : forms) putRef(f, fGunData_gunEvolutions, l);   // evoluida, ainda da para trocar entre as tres
}

// A tela de evolucao do jogo nao olha a arma da mao: ela le as evolucoes da ficha escolhida no menu (Loadout.GunSelection), que e um revolver
// copiado. Enquanto a arma nova estiver na mao, essa ficha mostra as evolucoes dela; depois, volta ao que era.
static uintptr_t gSel, gSelOld;
static void restoreEvolutions() {
    if (!gSel) return;
    putRef(il2cpp_gchandle_get_target(gSel), fGunData_gunEvolutions, il2cpp_gchandle_get_target(gSelOld));
    il2cpp_gchandle_free(gSel); il2cpp_gchandle_free(gSelOld);
    gSel = gSelOld = 0;
}
static void syncEvolutions() {
    auto f = gGunKey.empty() || gGunKey[0] != '#' ? gFused.end() : gFused.find(gGunKey);
    Obj want = f == gFused.end() ? nullptr : get<Obj>(il2cpp_gchandle_get_target(f->second.data), fGunData_gunEvolutions);
    Obj sel = getStatic<Obj>(kLoadout, fLoadout_GunSelection);
    if (gSel && (!want || il2cpp_gchandle_get_target(gSel) != sel)) restoreEvolutions();
    if (!want || !sel) return;
    Obj now = get<Obj>(sel, fGunData_gunEvolutions);
    if (now == want) return;
    if (!gSel) { gSel = il2cpp_gchandle_new(sel, false); gSelOld = il2cpp_gchandle_new(now, false); }
    putRef(sel, fGunData_gunEvolutions, want);
}

static Fused *buildFused(const std::string &key) {
    auto f = gFused.find(key);
    if (f != gFused.end()) return &f->second;
    Entry *a = nullptr, *b = nullptr;
    std::vector<Entry *> src;
    Fusion d{};
    std::u16string name;
    Pack *pack = nullptr;
    if (key[0] == 'F') {
        int i = atoi(key.c_str() + 1);
        if (i < 0 || i >= FUSIONS) return nullptr;
        d = kFusions[i];
        name = d.name;
        a = gunByKey(d.a); b = gunByKey(d.b);
        for (auto &n : split(d.bullets, ',')) if (Entry *e = gunByKey(n)) src.push_back(e);
    } else if (key[0] == '#') {
        if (!(pack = packById(packIdOf(key)))) return nullptr;
        int evo = evoOf(key);
        if (evo >= (int)pack->evos.size()) return nullptr;
        std::string plain = "#" + pack->id;
        if (evo >= 0 && !gFused.count(plain)) {              // a forma normal ja monta as tres evolucoes
            buildFused(plain);
            if (gFused.count(key)) return &gFused[key];
        }
        d = pack->d;
        name = evo < 0 ? pack->gun : pack->evos[evo].name;
        a = b = gunByKey(pack->base);
        for (auto &n : split(pack->bullets, ',')) if (Entry *e = gunByKey(n)) src.push_back(e);
    } else {
        auto n = split(key.substr(1), '+');
        if (n.size() != 2) return nullptr;
        a = gunByKey(n[0]); b = gunByKey(n[1]);
        if (!a || !b) return nullptr;
        src = {a, b};
        name = a->name + u" + " + b->name;
        Obj x = il2cpp_gchandle_get_target(a->h), y = il2cpp_gchandle_get_target(b->h);
        auto avg = [&](Field q) { return (get<float>(x, q) + get<float>(y, q)) / 2; };
        auto top = [&](Field q) { return std::max(get<int32_t>(x, q), get<int32_t>(y, q)); };
        float sx = get<float>(x, fGunData_spread), sy = get<float>(y, fGunData_spread);
        d.cd = fminf(.5f, fmaxf(.1f, avg(fGunData_shotCooldown)));
        d.ammo = std::min(60, std::max(10, get<int32_t>(x, fGunData_maxAmmo) + get<int32_t>(y, fGunData_maxAmmo)));
        d.reload = avg(fGunData_reloadDuration);
        d.shots = std::min(12, top(fGunData_numOfProjectiles));
        d.spread = fabsf(sx) > fabsf(sy) ? sx : sy;
        d.power = 1.2f;
    }
    if (!a || !b || src.empty()) return nullptr;
    Obj ga = il2cpp_gchandle_get_target(a->h), gb = il2cpp_gchandle_get_target(b->h);
    Obj pool = getStatic<Obj>(kObjectPooler, fObjectPooler_SharedInstance);
    Obj model = nullptr;
    if (!pack) model = fuseModels(ga, gb);
    else if (Obj h = holder()) if ((model = cloneUnder(get<Obj>(ga, fGunData_model), call(mGameObject_get_transform0, h)))) makeMold(model), dressGun(*pack, model, evoOf(key) + 1);
    if (!model || !pool) return nullptr;
    void *ca[] = {ga};
    Obj data = call(mUObject_Instantiate1, nullptr, ca);
    if (!data) return nullptr;
    Fused r;
    r.name = name;
    r.data = il2cpp_gchandle_new(data, false);
    for (Entry *e : src) {
        Obj g = il2cpp_gchandle_get_target(e->h), go = get<Obj>(g, fGunData_bullet), sfx = get<Obj>(g, fGunData_gunshotSFX);
        if (!go) continue;
        if (pack) go = dressBullet(*pack, go, r.bullets.size());
        float slow = fminf(3, fmaxf(1, d.cd / fmaxf(.05f, get<float>(g, fGunData_shotCooldown))));   // compensa armas de tiro rapido
        r.bullets.push_back({il2cpp_gchandle_new(go, false), sfx ? il2cpp_gchandle_new(sfx, false) : 0,
            fminf(60, get<float>(g, fGunData_damage)) * slow * d.power, get<float>(g, fGunData_projectileSpeed), get<float>(g, fGunData_knockback),
            std::max(d.bounce, get<int32_t>(g, fGunData_bounce)), std::max(d.pierce, get<int32_t>(g, fGunData_piercing))});
        int32_t vis = -1, max = 99999, init = 0;
        void *pa[] = {call(mUObject_get_name0, go), go, &vis, &max, &init};
        call(mObjectPooler_AddObject5, pool, pa);
    }
    if (r.bullets.empty()) return nullptr;
    if (pack && pack->type) for (size_t k = r.bullets.size(); k < pack->fx[FX_BULLET].size(); k++)      // balas que so nascem das mecanicas
        if (Obj go = dressBullet(*pack, get<Obj>(il2cpp_gchandle_get_target(src[0]->h), fGunData_bullet), k)) {
            int32_t vis = -1, max = 99999, init = 0;
            void *pa[] = {call(mUObject_get_name0, go), go, &vis, &max, &init};
            call(mObjectPooler_AddObject5, pool, pa);
        }
    putRef(data, fGunData_model, model);
    put<float>(data, fGunData_shotCooldown, d.cd);
    put<int32_t>(data, fGunData_maxAmmo, d.ammo);
    put<float>(data, fGunData_reloadDuration, d.reload);
    put<int32_t>(data, fGunData_numOfProjectiles, d.shots);
    put<float>(data, fGunData_spread, d.spread);
    put<uint8_t>(data, fGunData_isSummonGun, 0);
    Fused *out = &(gFused[key] = r);
    if (pack && pack->type) {
        writeMec(*pack, key, *out);
        std::string t = "modleve_" + pack->id + "_arma" + std::to_string(evoOf(key));
        putText(t, name); putText(t + "_d", evoOf(key) < 0 ? pack->gunDesc : pack->evos[evoOf(key)].desc);
        setKey(data, fBaseStaticData_nameStringID, t); setKey(data, fBaseStaticData_descriptionStringID, t + "_d");
        if (evoOf(key) < 0) { addEvolutions(*pack, data); out = &gFused[key]; }
    }
    return out;
}


// o contador do jogo so diminui; quando sobe, saiu um tiro: hora da proxima bala
static void rotateBullets(Obj gun, Obj data) {
    float t = get<float>(gun, fGun__shotTimer);
    bool shot = t > gLastTimer + .0001f;
    gShotSoon = !shot && t <= 3 * (gLastTimer - t) + .03f;      // com folga, para um quadro mais lento
    gLastTimer = t;
    if (!shot) return;
    gShotAt = nowMs();
    gShotNow = true;
    auto f = gFused.find(gGunKey);
    if (f == gFused.end() || f->second.bullets.size() < 2 || il2cpp_gchandle_get_target(f->second.data) != data) return;
    loadBullet(data, f->second.bullets[++gBulletAt % f->second.bullets.size()]);
}

static std::u16string gunName(Obj data) {
    for (auto &f : gFused) if (il2cpp_gchandle_get_target(f.second.data) == data) return f.second.name;
    for (auto &e : gGuns) if (il2cpp_gchandle_get_target(e.h) == data) return e.name;
    return clean(str(call(mBaseStaticData_get_nameString0, data)));
}


static void useGun(Obj player, Obj gun, Obj ammo, Entry &e) {
    Obj evo = e.evo ? il2cpp_gchandle_get_target(e.evo) : nullptr, perks = get<Obj>(player, fPlayerController_playerPerks);
    if (evo && perks && gEquipped.insert(e.key).second) callO(mPlayerPerks_Equip1, perks, evo);   // arma + efeitos da evolucao
    else callO(mGun_LoadGun1, gun, il2cpp_gchandle_get_target(e.h));
    call(mAmmo_Reload0, ammo);
    gGunKey = e.key;
}

static void useKey(Obj player, Obj gun, Obj ammo, const std::string &key) {
    if (key.empty()) return;
    if (Entry *e = gunByKey(key)) return useGun(player, gun, ammo, *e);
    if (key[0] != 'F' && key[0] != 'L' && key[0] != '#') return;
    Fused *f = buildFused(key);
    if (!f) { LOG("fusao falhou: %s", key.c_str()); return; }
    Obj data = il2cpp_gchandle_get_target(f->data);
    gBulletAt = 0;
    loadBullet(data, f->bullets[0]);
    callO(mGun_LoadGun1, gun, data);
    call(mAmmo_Reload0, ammo);
    gGunKey = key;
}

static void upgradePack(Obj gunData, int id) {
    int i = id / 100, j = id % 100 - 1;
    if (i >= (int)gPacks.size() || j < 0 || j >= (int)gPacks[i].ups.size()) return;
    Pack &p = gPacks[i];
    if (packIdOf(gunKey(gunData)) != p.id || !p.type || p.ups[j].count >= 5) return;          // so com a arma na mao
    p.ups[j].count++;
    for (auto &f : gFused) if (packIdOf(f.first) == p.id) writeMec(p, f.first, f.second);     // vale tambem para as evolucoes
    publishPacks(gPacks);
}

// ---------------------------------------------------------------- heroi criado pelo jogador
static std::map<std::string, uintptr_t> gPowers;   // poderes extras presos no heroi
static std::string gTint, gHeroGun;

static void buildHeroes(Obj current) {
    freeList(gHeroes);
    for (Obj c : allOf(kCharacterData)) {
        Entry e{};
        e.key = asset(c);
        if (e.key.rfind("ComingSoon", 0) == 0) continue;
        bool dup = false;
        for (auto &x : gHeroes) dup |= x.key == e.key;
        if (dup) continue;
        e.name = clean(str(call(mBaseStaticData_get_nameString0, c)));
        if (e.name.empty()) e.name = wide(e.key);
        e.desc = clean(str(call(mBaseStaticData_get_description0, c)));
        e.cat = get<Obj>(c, fCharacterData_passivePrefab) ? 1 : 0;       // 1 = tem poder para emprestar
        e.count = c == current;
        e.h = il2cpp_gchandle_new(c, false);
        gHeroes.push_back(e);
    }
    publish(3, gHeroes);
}

static void keepTint(Obj player) {
    if (gTint.size() != 6) return;
    long c = strtol(gTint.c_str(), nullptr, 16);
    float v[4] = {(c >> 16 & 255) / 255.f, (c >> 8 & 255) / 255.f, (c & 255) / 255.f, 1};
    void *a[] = {v};
    if (Obj s = get<Obj>(player, fPlayerController_playerSprite)) call(mSpriteRenderer_set_color1, s, a);
}

// ---------------------------------------------------------------- herois novos na tela de selecao
static std::atomic<int64_t> gTitleAt{-100000};        // ultimo quadro da tela inicial: o menu mostra a escolha de mapa nela
struct TitleHero { std::string id; uintptr_t data, toggle, image; bool on; };
static std::vector<TitleHero> gTitle;
static std::map<std::string, uintptr_t> gClones;   // ficha (CharacterData) de cada pacote; dura ate fechar o jogo
static uintptr_t gTitleMenu;

static bool takePacks() {
    if (!gPacksReady.exchange(false)) return false;
    std::lock_guard<std::mutex> l(gMx);
    gPacks = gPacksNew;
    return true;
}

// ficha nova: copia a do heroi que empresta o primeiro poder; o id continua o dele, para o save entender
// ---------------- habilidades com visual proprio: copia do molde do jogo, com outro nome e outros desenhos
static uintptr_t gKeep;                            // caixa desligada que sobrevive a troca de cena
static std::map<std::string, uintptr_t> gDressed;
static Obj keepBox() {
    if (Obj h = gKeep ? il2cpp_gchandle_get_target(gKeep) : nullptr) return h;
    static Method *ctor = findMethod(kGameObject, ".ctor", 1, "String");
    if (!ctor) return nullptr;
    Obj h = il2cpp_object_new(kGameObject);
    callO(ctor, h, il2cpp_string_new("ModLeveHab"));
    setActive(h, false);
    callO(mUObject_DontDestroyOnLoad1, nullptr, h);
    gKeep = il2cpp_gchandle_new(h, false);
    return h;
}
static V4 rgba(uint32_t c) { return {(c >> 24) / 255.f, (c >> 16 & 255) / 255.f, (c >> 8 & 255) / 255.f, (c & 255) / 255.f}; }
static void animate(Pack &p, Obj fx, const Hab &h, bool loop) {      // troca os quadros de um SpriteFX do jogo
    Obj a = il2cpp_array_new(kSprite, h.f.size());
    Obj *slot = (Obj *)((char *)a + il2cpp_array_object_header_size());
    for (size_t i = 0; i < h.f.size(); i++) slot[i] = fxFrame(p, h.f[i], 4);       // os sprites tem handle proprio: o coletor nao os perde
    putRef(fx, fSpriteFX_sprites, a);
    put<float>(fx, fSpriteFX_secPerFrame, h.ms / 1000.f);
    put<uint8_t>(fx, fSpriteFX_loop, loop);
}
static Obj donorFx() {                             // um filho com SpriteFX pronto, para dar animacao a quem nao tem
    for (Obj c : allOf(kCharacterData)) if (asset(c) == "Yuki")
        for (Obj g : parts(get<Obj>(c, fCharacterData_passivePrefab), kProjectileOnShoot))
            for (Obj f : parts(get<Obj>(g, fProjectileOnShoot_projectilePrefab), kSpriteFX)) return call(mComponent_get_gameObject0, f);
    return nullptr;
}
static void dressLook(Pack &p, Obj go, const Hab &h, bool loop) {
    Obj first = fxFrame(p, h.f[0], 4);
    if (!first) return;
    for (Obj x : parts(go, kShopColors)) enable(x, false);
    auto fx = parts(go, kSpriteFX);
    if (!fx.empty()) {
        animate(p, fx[0], h, loop);
        auto r = parts(call(mComponent_get_gameObject0, fx[0]), kSpriteRenderer);
        if (!r.empty()) callO(mSpriteRenderer_set_sprite1, r[0], first);
        return;
    }
    Obj main = nullptr;                            // o desenho principal (os circulos T_Circle sao so da neblina)
    for (Obj x : parts(go, kSpriteRenderer)) { Obj sp = call(mSpriteRenderer_get_sprite0, x); if (sp && asset(sp) != "T_Circle") { main = x; break; } }
    if (!main) return;
    if (h.f.size() == 1) { callO(mSpriteRenderer_set_sprite1, main, first); return; }
    Obj donor = donorFx(), child = donor ? cloneUnder(donor, call(mGameObject_get_transform0, go)) : nullptr;
    if (!child) { callO(mSpriteRenderer_set_sprite1, main, first); return; }
    float zero[3] = {0, 0, 0};
    void *z[] = {zero};
    call(mTransform_set_localPosition1, call(mGameObject_get_transform0, child), z);
    for (Obj f : parts(child, kSpriteFX)) animate(p, f, h, loop);
    for (Obj x : parts(child, kSpriteRenderer)) callO(mSpriteRenderer_set_sprite1, x, first);
    uint8_t off = 0;
    void *no[] = {&off};
    call(mRenderer_set_enabled1, main, no);
    for (Obj x : parts(go, kAnimator)) enable(x, false);
    for (Obj x : parts(go, kTransform)) { Obj g = call(mComponent_get_gameObject0, x); if (asset(g).find("Particle") != std::string::npos) setActive(g, false); }
}
// troca o molde guardado em um campo por uma copia vestida
static void dressField(Pack &p, Obj owner, Field f, const std::string &name, bool loop) {
    auto h = p.hab.find(name);
    Obj src = get<Obj>(owner, f), box = keepBox();
    if (h == p.hab.end() || h->second.f.empty() || !src || !box || !fxFrame(p, h->second.f[0], 4)) return;
    Obj c = cloneUnder(src, call(mGameObject_get_transform0, box));
    if (!c) return;
    callO(mUObject_set_name1, c, il2cpp_string_new(("ModLeve-" + p.id + "-" + name).c_str()));      // o jogo separa os objetos por nome
    dressLook(p, c, h->second, loop);
    if (p.noFire) for (Obj x : parts(c, kComponent)) if (std::string n = il2cpp_class_get_name(il2cpp_object_get_class(x)); n.find("Burn") != std::string::npos) callO(mUObject_DestroyImmediate1, nullptr, x);
    if (auto k = p.hab.find(name + ".golpe"); k != p.hab.end() && !k->second.f.empty()) for (Obj x : parts(c, kSpriteRenderer)) {
        Obj sp = call(mSpriteRenderer_get_sprite0, x);           // area de ataque: desenho com a ponta esquerda presa
        if (!sp || asset(sp).find("AttackIndicator") == std::string::npos || !p.sheet[4].tex) continue;
        auto q = k->second.f[0];
        if (Obj n = makeSprite(il2cpp_gchandle_get_target(p.sheet[4].tex), q.first * p.fxw, p.sheet[4].h - (q.second + 1) * p.fxh, p.fxw, p.fxh, p.fxPpu, 0)) callO(mSpriteRenderer_set_sprite1, x, n);
    }
    if (auto k = p.hab.find(name + ".rastro"); k != p.hab.end()) for (Obj t : parts(c, kTrailRenderer)) {
        V4 a = rgba(k->second.from), b = rgba(k->second.to);
        void *x[] = {&a}, *y[] = {&b};
        call(mTrailRenderer_set_startColor1, t, x); call(mTrailRenderer_set_endColor1, t, y);
    }
    putRef(owner, f, c);
}
static Obj dressPower(Pack &p, const std::string &power, Obj prefab) {
    bool mine = false;
    for (auto &h : p.hab) mine |= h.first == power || !h.first.compare(0, power.size() + 1, power + ".");
    Obj box = prefab && mine ? keepBox() : nullptr;
    if (!box) return prefab;
    uintptr_t &slot = gDressed[p.id + "|" + power];
    if (slot) if (Obj d = il2cpp_gchandle_get_target(slot)) return d;
    Obj c = cloneUnder(prefab, call(mGameObject_get_transform0, box));
    if (!c) return prefab;
    for (Obj x : parts(c, kProjectileOnShoot)) dressField(p, x, fProjectileOnShoot_projectilePrefab, power, true);
    for (Obj x : parts(c, kSpawnSummonOnReload)) dressField(p, x, fSpawnSummonOnReload_summonPrefab, power, true);
    for (Obj x : parts(c, kSummonOnEnemyDeath)) dressField(p, x, fSummonOnEnemyDeath_summonPrefab, power, true);
    for (Obj x : parts(c, kSpawnSummonPassive)) dressField(p, x, fSpawnSummonPassive_summonPrefab, power, true);
    for (Obj x : parts(c, kShootingSummon)) dressField(p, x, fShootingSummon_projectilePrefab, power + ".golpe", false);
    for (Obj x : parts(c, kShadowClonePassive)) {
        if (auto h = p.hab.find(power + ".clone"); h != p.hab.end() && !h->second.f.empty()) if (Obj g = get<Obj>(x, fShadowClonePassive_shadowClone)) dressLook(p, g, h->second, true);
        if (auto h = p.hab.find(power + ".icone"); h != p.hab.end() && !h->second.f.empty()) if (Obj s = fxFrame(p, h->second.f[0], 4)) putRef(x, fSkillPassive_SkillSpt, s);
    }
    if (auto h = p.hab.find(power + ".rastro"); h != p.hab.end()) for (Obj x : parts(c, kSpriteTrail)) {
        Obj t = get<Obj>(x, fSpriteTrail_mTrailObject), n = t ? cloneUnder(t, call(mGameObject_get_transform0, box)) : nullptr;
        if (!n) continue;
        for (Obj o : parts(n, kSpriteTrailObject)) { put<V4>(o, fSpriteTrailObject_mStartColor, rgba(h->second.from)); put<V4>(o, fSpriteTrailObject_mEndColor, rgba(h->second.to)); }
        putRef(x, fSpriteTrail_mTrailObject, n);
    }
    slot = il2cpp_gchandle_new(c, false);
    return c;
}
// dash: rajada na saida, cristais pelo caminho e o clone quebrando no fim
static uintptr_t gClone;
static void runDash(Obj player, Pack &p, V3 at) {
    static V3 last, was;
    static bool on = false;
    static int64_t t0 = 0, step = 0;
    auto burst = p.hab.find("Hina.dash"), path = p.hab.find("Hina.pista");
    if (burst == p.hab.end()) return;
    Obj c = gClone ? il2cpp_gchandle_get_target(gClone) : nullptr;
    if (!c) {
        if (gFrame % 30) return;
        Obj root = call(mTransform_get_root0, call(mComponent_get_transform0, player));
        for (Obj x : parts(call(mComponent_get_gameObject0, root), kShadowClonePassive)) if (Obj g = get<Obj>(x, fShadowClonePassive_shadowClone)) { gClone = il2cpp_gchandle_new_weakref(g, false); break; }
        on = false; was = at;
        return;
    }
    bool now = callV<uint8_t>(mGameObject_get_activeSelf0, c, 0);
    V3 pos = posOf(call(mGameObject_get_transform0, c));
    int64_t n = nowMs();
    if (now && (!on || fabsf(pos.x - last.x) + fabsf(pos.y - last.y) > .3f)) { t0 = n; step = 0; play(p, burst->second.f, pos, spin(atan2f(at.y - was.y, at.x - was.x)), burst->second.ms, false, 1.15f, 2, 4); }
    if (!now && on) if (auto e = p.draw.find(0); e != p.draw.end()) play(p, e->second.end, last, spin(0), e->second.endMs, false);
    if (path != p.hab.end() && t0 && n - t0 < 260 && n - step > 42) { step = n; play(p, path->second.f, at, spin(0), path->second.ms, false, 1, 0, 4); }
    on = now; last = pos; was = at;
}

static Obj packBase(Pack &p) {                     // heroi do jogo que empresta o primeiro poder
    std::string first = split(p.powers, ',')[0];
    Obj base = nullptr;
    for (Obj c : allOf(kCharacterData)) { std::string n = asset(c); if (n == first) return c; if (!base && n == "Shana") base = c; }
    return base;
}
// ---------------- cartas proprias do heroi: copias vazias de uma carta do jogo, com nome, texto e icone nossos. O efeito quem faz e o mod
static std::map<std::string, std::vector<uintptr_t>> gCards;       // duram ate fechar o jogo
static std::map<std::string, int> gCardTries;
static std::string gSkillPack;                     // heroi cujas cartas ja estao no sorteio desta partida
static Obj newList(Obj like) {
    Klass k = il2cpp_object_get_class(like);
    Method *ctor = findMethod(k, ".ctor", 0, "");
    Obj l = ctor ? il2cpp_object_new(k) : nullptr;
    if (l) call(ctor, l);
    return l;
}
static void blankCard(Obj c) {                     // tira efeitos e exigencias da carta copiada
    if (il2cpp_class_get_fields && il2cpp_field_get_type && il2cpp_field_get_flags) {
        for (Klass k = il2cpp_object_get_class(c); k; k = il2cpp_class_get_parent(k)) {
            void *it = nullptr;
            while (Field f = il2cpp_class_get_fields(k, &it)) {
                if (il2cpp_field_get_flags(f) & 0x10) continue;            // estatico
                std::string t = il2cpp_class_get_name(il2cpp_class_from_type(il2cpp_field_get_type(f)));
                bool vec = t.size() > 2 && !t.compare(t.size() - 2, 2, "[]"), lst = t == "List`1";
                Obj v = vec || lst ? get<Obj>(c, f) : nullptr;
                if (Obj n = !v ? nullptr : vec ? emptyLike(v) : newList(v)) putRef(c, f, n);
            }
            if (k == kPowerup) break;
        }
        return;
    }
    for (const char *n : {"effects", "statChanges"}) if (Field f = il2cpp_class_get_field_from_name(il2cpp_object_get_class(c), n)) if (Obj x = emptyLike(get<Obj>(c, f))) putRef(c, f, x);
}
static Field cardText(Klass k, std::initializer_list<const char *> names) {
    for (const char *n : names) if (Field f = il2cpp_class_get_field_from_name(k, n)) return f;
    return nullptr;
}
static std::vector<Obj> cardsOf(Pack &p) {
    std::vector<Obj> r;
    auto it = gCards.find(p.id);
    if (it == gCards.end()) {
        if (p.skills.empty() || gCardTries[p.id]++ >= 3) return r;
        Obj base = packBase(p), from = nullptr;
        for (Obj x : base ? list(get<Obj>(get<Obj>(base, fCharacterData_exclusivePowerups), fPowerupPoolProfile_powerupPool)) : r) if (!from || (il2cpp_object_get_class(from) != kPowerup && il2cpp_object_get_class(x) == kPowerup)) from = x;
        if (!from) return r;
        Klass k = il2cpp_object_get_class(from);
        Field fn = cardText(k, {"nameStrID", "nameStringID"}), fd = cardText(k, {"desStrID", "descriptionStrID", "descriptionStringID"});
        if (!fn || !fd) { LOG("carta sem campos de texto"); return r; }
        std::vector<uintptr_t> made;
        for (size_t i = 0; i < p.skills.size(); i++) {
            void *a[] = {from};
            Obj c = call(mUObject_Instantiate1, nullptr, a);
            if (!c) break;
            callI(mUObject_set_hideFlags1, c, 61);
            std::string t = "modleve_" + p.id + "_carta" + std::to_string(i);
            callO(mUObject_set_name1, c, il2cpp_string_new(t.c_str()));
            putText(t, p.skills[i].name); putText(t + "_d", p.skills[i].desc);
            setKey(c, fn, t); setKey(c, fd, t + "_d");
            blankCard(c);
            put<uint8_t>(c, fPowerup_isRepeatable, 0);
            if (Obj s = fxFrame(p, {(int)i, 0}, 6)) putRef(c, fPowerup_icon, s);
            if (str(call(mPowerup_get_nameString0, c)) != p.skills[i].name) { LOG("carta com outro nome"); break; }       // o jogo le o texto de outro lugar: melhor ficar com as dele
            made.push_back(il2cpp_gchandle_new(c, false));
        }
        if (made.size() != p.skills.size()) { for (auto h : made) il2cpp_gchandle_free(h); return r; }
        it = gCards.emplace(p.id, made).first;
    }
    for (auto h : it->second) r.push_back(il2cpp_gchandle_get_target(h));
    return r;
}
static bool addCards(Obj l, const std::vector<Obj> &v, bool clear) {
    Klass k = l ? il2cpp_object_get_class(l) : nullptr;
    Method *add = k ? findMethod(k, "Add", 1, "Powerup") : nullptr, *wipe = k ? findMethod(k, "Clear", 0, "") : nullptr;
    if (!add || !wipe) return false;
    if (clear) call(wipe, l);
    for (Obj c : v) callO(add, l, c);
    return true;
}
static void takeCard(Obj stats, Obj health, Pack &p, int i) {
    gTaken[p.id].insert(i);
    for (auto &f : gFused) if (packIdOf(f.first) == p.id) writeMec(p, f.first, f.second);
    Mec m;
    applyOps(m, p.skills[i].ops);
    auto stat = [&](int s) { void *a[] = {&s}; return call(mStatsHolder_get_Item1, stats, a); };
    for (auto q : {std::pair<const char *, int>{"heroi_passo", 10}, {"heroi_passo", 11}, {"heroi_invoc", S_SUMDMG}}) if (float v = M(m, q.first)) if (Obj o = stat(q.second)) callF(mStatMod_AddMultiplierBonus1, o, v);
    if (packIdOf(gGunKey) != p.id) if (Obj o = stat(S_DAMAGE)) callF(mStatMod_AddMultiplierBonus1, o, .15f);        // sem a arma do heroi, a carta ainda vale alguma coisa
    if (int v = (int)M(m, "heroi_vida")) if (Obj o = stat(S_MAXHP)) {
        callI(mStatMod_AddFlatBonus1, o, v);
        callI(mHealth_set_maxHP1, health, callV<int32_t>(mHealth_get_maxHP0, health, 1) + v);
        callI(mHealth_Heal1, health, v);
    }
}
// Cartas pegas saem do sorteio do jogo: e assim que o mod percebe a escolha
static void runSkills(Obj player, Obj gen, Obj health) {
    Pack *p = gLook.empty() || gLook[0] != '@' ? nullptr : packById(gLook.substr(1));
    if (!p || p->skills.empty()) return;
    auto cards = cardsOf(*p);
    Obj pool = get<Obj>(gen, fPowerupGenerator_characterPool);
    if (cards.empty() || !pool) return;
    auto now = list(pool);
    auto &taken = gTaken[p->id];
    std::vector<Obj> left;
    std::vector<int> gone;
    for (size_t i = 0; i < cards.size(); i++) if (!taken.count(i)) { left.push_back(cards[i]); if (!has(now, cards[i])) gone.push_back(i); }
    if (gSkillPack != p->id || gone.size() > 2) {  // comeco da partida, ou o jogo refez o sorteio
        if (!gone.empty() && !addCards(pool, left, true)) return;
        gSkillPack = p->id;
        buildPowerups(gen, {});
        return;
    }
    if (gFrame % 15 == 0) {
        auto all = list(call(mPowerupGenerator_GetTakenPowerups0, gen));
        for (size_t i = 0; i < cards.size(); i++) if (!taken.count(i) && has(all, cards[i]) && std::find(gone.begin(), gone.end(), (int)i) == gone.end()) gone.push_back(i);
    }
    for (int i : gone) takeCard(get<Obj>(player, fPlayerController_stats), health, *p, i);
}
static void fillPack(Pack &p, Obj d, Obj base) {
    std::string t = "modleve_" + p.id;
    putText(t, p.name); putText(t + "_d", p.text);
    setKey(d, fBaseStaticData_nameStringID, t); setKey(d, fBaseStaticData_descriptionStringID, t + "_d");
    putRef(d, fCharacterData_passivePrefab, dressPower(p, asset(base), get<Obj>(base, fCharacterData_passivePrefab)));
    if (p.life > 0) put<int32_t>(d, fCharacterData_startHP, p.life);
    if (auto cards = cardsOf(p); !cards.empty()) if (Obj prof = get<Obj>(base, fCharacterData_exclusivePowerups)) {
        void *a[] = {prof};
        Obj own = call(mUObject_Instantiate1, nullptr, a), l = own ? get<Obj>(own, fPowerupPoolProfile_powerupPool) : nullptr;
        if (l && addCards(l, cards, true)) { callI(mUObject_set_hideFlags1, own, 61); putRef(d, fCharacterData_exclusivePowerups, own); }
    }
    int w = 0, h = 0;
    if (Obj t = loadTexture(p.dir + "/portrait.png", w, h)) if (Obj s = makeSprite(t, 0, 0, w, h, 32)) putRef(d, fCharacterData_portrait, s);
}
static Obj packData(Pack &p) {
    auto it = gClones.find(p.id);
    if (it != gClones.end()) return il2cpp_gchandle_get_target(it->second);
    Obj base = packBase(p);
    if (!base) return nullptr;
    void *a[] = {base};
    Obj d = call(mUObject_Instantiate1, nullptr, a);
    if (!d) return nullptr;
    callI(mUObject_set_hideFlags1, d, 61);
    fillPack(p, d, base);
    gClones[p.id] = il2cpp_gchandle_new(d, false);
    return d;
}
// ---------------- armas novas e evolucoes na tela de escolher arma
struct TitleGun { std::string key; uintptr_t data, toggle; bool on; uintptr_t go; };
static std::vector<TitleGun> gTitleGuns;
static std::map<std::string, uintptr_t> gGunClones; // "#id" ou "#id!n" -> ficha mostrada no menu; dura ate fechar o jogo
static uintptr_t gGunMenu;
static bool gMoreGuns, gMoreHeroes;                // chegaram pacotes novos: faltam botoes
static std::string gPick, gCfgGun;                 // escolha do menu nesta partida e a arma do "Criar heroi" naquele momento
static bool gPickDone;
static std::string gWantGun, gAutoGun;             // heroi que ainda vai receber a arma dele / heroi que ja recebeu

// ficha so para o menu: um revolver com nome e numeros da arma nova; na partida ela vira a arma de verdade
static Obj gunCard(Pack &p, int evo, bool again = false) {     // again: refaz a ficha que ja existe
    std::string key = "#" + p.id + (evo < 0 ? "" : "!" + std::to_string(evo));
    auto it = gGunClones.find(key);
    if (it != gGunClones.end() && !again) return il2cpp_gchandle_get_target(it->second);
    Obj base = nullptr;
    for (Obj g : allOf(kGunData)) if (asset(g) == p.base) { base = g; break; }
    void *a[] = {base};
    bool old = it != gGunClones.end();
    Obj d = old ? il2cpp_gchandle_get_target(it->second) : base ? call(mUObject_Instantiate1, nullptr, a) : nullptr;
    if (!d) return nullptr;
    if (!old) callI(mUObject_set_hideFlags1, d, 61);
    Mec m = p.mec;
    if (evo >= 0) applyOps(m, p.evos[evo].ops);
    put<float>(d, fGunData_damage, M(m, "dano"));
    put<float>(d, fGunData_shotCooldown, clampf(M(m, "intervalo"), .04f, 5));
    put<int32_t>(d, fGunData_maxAmmo, (int)clampf(M(m, "pente"), 1, 400));
    put<float>(d, fGunData_reloadDuration, clampf(M(m, "recarga"), .1f, 10));
    put<int32_t>(d, fGunData_numOfProjectiles, (int)clampf(M(m, "tiros"), 1, 20));
    std::string t = "modleve_menu_" + key;
    putText(t, evo < 0 ? p.gun : p.evos[evo].name);
    putText(t + "_d", evo < 0 ? p.gunDesc : u"Evolu\u00e7\u00e3o de " + p.gun + u". " + p.evos[evo].desc);
    setKey(d, fBaseStaticData_nameStringID, t); setKey(d, fBaseStaticData_descriptionStringID, t + "_d");
    if (!old) gGunClones[key] = il2cpp_gchandle_new(d, false);
    return d;
}
static std::string pickedGun() {                   // arma nova escolhida no menu, ou vazio
    Obj d = getStatic<Obj>(kLoadout, fLoadout_GunSelection);
    if (d) for (auto &c : gGunClones) if (il2cpp_gchandle_get_target(c.second) == d) return c.first;
    return "";
}
static void clearTitleGuns() {
    for (auto &t : gTitleGuns) { il2cpp_gchandle_free(t.go); il2cpp_gchandle_free(t.data); il2cpp_gchandle_free(t.toggle); }
    gTitleGuns.clear();
}
static void gunPic(Pack &p, int evo, Obj go) {    // figura do botao
    auto an = parts(go, kAnimator);
    if (an.empty()) return;
    auto im = parts(call(mComponent_get_gameObject0, an[0]), kImage);
    Obj pic = gunLook(p, evo + 1);
    if (im.empty() || !pic) return;
    callO(mImage_set_sprite1, im[0], pic);
    uint8_t yes = 1;
    void *k[] = {&yes};
    call(mImage_set_preserveAspect1, im[0], k);
}
static void buildTitleGuns(Obj menu) {
    static Field entryData = il2cpp_class_get_field_from_name(kGunEntry, "_data");
    if (!entryData) return;
    Obj src = nullptr;                             // botao modelo: um que nao esteja marcado
    for (Obj e : parts(call(mComponent_get_gameObject0, menu), kGunEntry)) {
        Obj go = call(mComponent_get_gameObject0, e);
        auto t = parts(go, kToggle);
        if (!t.empty() && !callV<uint8_t>(mToggle_get_isOn0, t[0], 1)) { src = go; break; }
    }
    if (!src) return;
    Obj parent = call(mTransform_get_parent0, call(mGameObject_get_transform0, src));
    int32_t at = 1;
    for (auto &p : gPacks) if (p.type) for (int evo = -1; evo < (int)p.evos.size(); evo++) {
        std::string key = "#" + p.id + (evo < 0 ? "" : "!" + std::to_string(evo));
        bool have = false;
        for (auto &t : gTitleGuns) have |= t.key == key;
        if (have) { at++; continue; }              // so entra o que falta
        Obj d = gunCard(p, evo), go = d ? cloneUnder(src, parent) : nullptr;
        if (!go) continue;
        auto e = parts(go, kGunEntry), t = parts(go, kToggle), an = parts(go, kAnimator);
        if (e.empty() || t.empty()) { setActive(go, false); continue; }
        putRef(e[0], entryData, d);
        if (!an.empty()) enable(an[0], false);
        gunPic(p, evo, go);
        for (Obj x : parts(go, kTransform)) {      // marcas de vitoria sao da arma copiada
            Obj g = call(mComponent_get_gameObject0, x);
            std::string n = asset(g);
            if (n.find("Victories") != std::string::npos || n.find("Highest") != std::string::npos) setActive(g, false);
        }
        callI(mTransform_SetSiblingIndex1, call(mGameObject_get_transform0, go), at++);
        setActive(go, true);
        gTitleGuns.push_back({key, il2cpp_gchandle_new(d, false), il2cpp_gchandle_new(t[0], false), false, il2cpp_gchandle_new(go, false)});
    }
}
static void tickTitleGuns(Obj self) {
    static int age = 0;
    Obj menu = get<Obj>(self, fTitleScreenController_gunSelectMenu);
    if (!menu) return;
    if (!gGunMenu || il2cpp_gchandle_get_target(gGunMenu) != menu) {
        if (gGunMenu) il2cpp_gchandle_free(gGunMenu);
        gGunMenu = il2cpp_gchandle_new_weakref(menu, false);
        clearTitleGuns();
        gWantGun.clear(); gAutoGun.clear();
        age = 0;
    }
    age++;
    if (age >= 110 && age % 20 == 0 && (gTitleGuns.empty() || gMoreGuns) && !gPacks.empty() && age < 100000) { gMoreGuns = false; buildTitleGuns(menu); }
    if (gTitleGuns.empty() || !callV<uint8_t>(mGameObject_get_activeInHierarchy0, call(mComponent_get_gameObject0, menu), 0)) return;
    if (!gWantGun.empty()) {                       // heroi novo: a tela ja abre com a arma dele marcada, mas da para trocar
        for (auto &g : gTitleGuns) if (g.key == "#" + gWantGun) {
            uint8_t yes = 1;
            void *a[] = {&yes};
            call(mToggle_set_isOn1, il2cpp_gchandle_get_target(g.toggle), a);
            gAutoGun = gWantGun;
        }
        gWantGun.clear();
    }
    for (auto &g : gTitleGuns) {
        bool on = callV<uint8_t>(mToggle_get_isOn0, il2cpp_gchandle_get_target(g.toggle), 0), fresh = on && !g.on;
        g.on = on;
        if (!on) continue;
        Obj d = il2cpp_gchandle_get_target(g.data);
        if (getStatic<Obj>(kLoadout, fLoadout_GunSelection) != d) il2cpp_field_static_set_value(fLoadout_GunSelection, d);
        if (!fresh) continue;
        static Method *refresh = nullptr;          // painel com nome, texto e numeros
        for (Klass k = il2cpp_object_get_class(menu); k && !refresh; k = il2cpp_class_get_parent(k)) refresh = findMethod(k, "RefreshDescription", 0, "");
        call(refresh, menu);
    }
}
static std::string packOf(Obj data) {
    for (auto &c : gClones) if (data && il2cpp_gchandle_get_target(c.second) == data) return c.first;
    return "";
}

static void clearTitle() {
    for (auto &t : gTitle) { il2cpp_gchandle_free(t.data); il2cpp_gchandle_free(t.toggle); if (t.image) il2cpp_gchandle_free(t.image); }
    gTitle.clear();
}

static std::map<std::string, uint64_t> gStamp;     // versao de cada pacote que esta na tela
// o download terminou com o jogo aberto: atualiza retrato, poderes, armas e botoes sem precisar reiniciar
static void freshPacks() {
    for (auto &p : gPacks) {
        auto was = gStamp.find(p.id);
        if (was == gStamp.end()) { gMoreHeroes = gMoreGuns = true; continue; }
        if (was->second == p.stamp) continue;
        was->second = p.stamp;
        for (auto i = gDressed.begin(); i != gDressed.end();) if (!i->first.compare(0, p.id.size() + 1, p.id + "|")) i = gDressed.erase(i); else ++i;
        gCards.erase(p.id); gCardTries.erase(p.id);
        auto c = gClones.find(p.id);
        Obj d = c == gClones.end() ? nullptr : il2cpp_gchandle_get_target(c->second), base = d ? packBase(p) : nullptr;
        if (base) fillPack(p, d, base);
        for (auto &h : gTitle) if (h.id == p.id) {
            h.on = false;                          // se for o escolhido, a tela mostra o retrato novo
            if (Obj f = h.image && !p.idle.empty() ? frameOf(p, p.idle[0]) : nullptr) callO(mImage_set_sprite1, il2cpp_gchandle_get_target(h.image), f);
        }
        if (p.type) for (int evo = -1; evo < (int)p.evos.size(); evo++) {
            std::string key = "#" + p.id + (evo < 0 ? "" : "!" + std::to_string(evo));
            if (gGunClones.count(key)) gunCard(p, evo, true);
            for (auto &t : gTitleGuns) if (t.key == key) gunPic(p, evo, il2cpp_gchandle_get_target(t.go));
        }
    }
}
static void buildTitle(Obj menu) {
    static Field entryData = il2cpp_class_get_field_from_name(kCharacterEntry, "_data");
    if (!entryData) return;
    Obj src = nullptr;                             // botao modelo: um que nao esteja marcado
    for (Obj e : parts(call(mComponent_get_gameObject0, menu), kCharacterEntry)) {
        Obj go = call(mComponent_get_gameObject0, e);
        auto t = parts(go, kToggle);
        if (!t.empty() && !callV<uint8_t>(mToggle_get_isOn0, t[0], 1)) { src = go; break; }
    }
    if (!src) return;
    Obj parent = call(mTransform_get_parent0, call(mGameObject_get_transform0, src));
    int32_t at = 1;
    for (auto &p : gPacks) {
        if (std::any_of(gTitle.begin(), gTitle.end(), [&](const TitleHero &h) { return h.id == p.id; })) { at++; continue; }
        gStamp[p.id] = p.stamp;
        Obj d = packData(p), go = d ? cloneUnder(src, parent) : nullptr;
        if (!go) continue;
        auto e = parts(go, kCharacterEntry), t = parts(go, kToggle), an = parts(go, kAnimator);
        if (e.empty() || t.empty()) { setActive(go, false); continue; }
        putRef(e[0], entryData, d);
        TitleHero h{p.id, il2cpp_gchandle_new(d, false), il2cpp_gchandle_new(t[0], false), 0, false};
        if (!an.empty()) {                         // desenho animado do heroi
            enable(an[0], false);
            auto im = parts(call(mComponent_get_gameObject0, an[0]), kImage);
            Obj f = frameOf(p, p.idle[0]);
            if (!im.empty() && f) { callO(mImage_set_sprite1, im[0], f); h.image = il2cpp_gchandle_new(im[0], false); }
        }
        for (Obj x : parts(go, kTransform)) {      // estrelas de vitoria sao do heroi copiado
            Obj g = call(mComponent_get_gameObject0, x);
            if (asset(g).find("Victories") != std::string::npos) setActive(g, false);
        }
        callI(mTransform_SetSiblingIndex1, call(mGameObject_get_transform0, go), at++);
        setActive(go, true);
        gTitle.push_back(h);
    }
}

static void tickTitle(Obj self) {
    static int age = 0;
    Obj menu = get<Obj>(self, fTitleScreenController_characterSelectMenu);
    if (!menu) return;
    if (!gTitleMenu || il2cpp_gchandle_get_target(gTitleMenu) != menu) {
        if (gTitleMenu) il2cpp_gchandle_free(gTitleMenu);
        gTitleMenu = il2cpp_gchandle_new_weakref(menu, false);
        clearTitle();
        age = 0;
    }
    age++;
    if (takePacks() || age == 1) if (!gStamp.empty()) freshPacks();
    if (age >= 100 && age % 20 == 0 && (gTitle.empty() || gMoreHeroes) && !gPacks.empty() && age < 100000) { gMoreHeroes = false; buildTitle(menu); }
    for (auto &h : gTitle) {
        Pack *p = packById(h.id);
        bool on = callV<uint8_t>(mToggle_get_isOn0, il2cpp_gchandle_get_target(h.toggle), 0);
        bool fresh = on && !h.on;
        h.on = on;
        if (fresh) { gWantGun = h.id; gAutoGun.clear(); }
        if (!p) continue;
        if (h.image && (on || fresh)) if (Obj f = frameOf(*p, p->walk[(nowMs() / 140) % p->walk.size()])) callO(mImage_set_sprite1, il2cpp_gchandle_get_target(h.image), f);
        if (!on || !(fresh || age % 10 == 0)) continue;
        static Method *refresh = nullptr;          // metodo da classe generica por tras do menu
        if (fresh) {
            for (Klass k = il2cpp_object_get_class(menu); k && !refresh; k = il2cpp_class_get_parent(k)) refresh = findMethod(k, "RefreshDescription", 0, "");
            call(refresh, menu);
        }
        void *a[] = {typeOf(kCharacterDescription)};
        for (Obj c : arr(call(mUObject_FindObjectsOfType1, nullptr, a))) {
            auto text = [&](Field f, const std::u16string &s) {
                Obj o = get<Obj>(c, f);
                static Klass tmp = nullptr;
                static Method *set = nullptr;
                if (o && tmp != il2cpp_object_get_class(o)) {              // set_text e virtual
                    tmp = il2cpp_object_get_class(o); set = nullptr;
                    for (Klass k = tmp; k && !set; k = il2cpp_class_get_parent(k)) set = findMethod(k, "set_text", 1, "String");
                }
                if (o) callO(set, o, il2cpp_string_new_utf16((const uint16_t *)s.data(), (int32_t)s.size()));
            };
            text(fCharacterDescription_nameTMP, p->name);
            text(fCharacterDescription_descriptionTMP, p->text);
        }
    }
}

static void applyHero(Obj player, Obj gen, Obj gun, Obj ammo, Obj current) {
    std::string cfg;
    { std::lock_guard<std::mutex> l(gMx); cfg = gHeroCfg; }
    auto f = split(cfg, '|');
    f.resize(4);
    std::string chosen = packOf(current);                                // escolhido na tela de selecao: vale mais que o "Criar heroi"
    if (Pack *p = chosen.empty() ? nullptr : packById(chosen)) {
        size_t c = p->powers.find(',');                                  // o primeiro poder ja veio na ficha
        bool asked = gAutoGun == p->id;                                  // a arma dele ja veio marcada: se a pessoa trocou, vale a troca
        f = {"@" + p->id, "", p->gun.empty() || asked ? "" : "#" + p->id, c == std::string::npos ? "" : p->powers.substr(c + 1)};
    }
    if (!gPickDone) { gPickDone = true; gPick = pickedGun(); gCfgGun = split(cfg + "|||", '|')[2]; }
    if (!gPick.empty() && split(cfg + "|||", '|')[2] == gCfgGun) f[2] = gPick;      // trocar a arma pelo menu MOD vale mais
    if (f[0] != gLook) {
        Obj c = current;
        for (auto &e : gHeroes) if (e.key == f[0]) c = il2cpp_gchandle_get_target(e.h);
        if (Obj an = get<Obj>(player, fPlayerController_playerAnimator)) enable(an, true), callO(mAnimator_set_runtimeAnimatorController1, an, get<Obj>(c, fCharacterData_animController));
        gLook = f[0];
    }
    if (f[1] != gTint) {
        gTint = f[1].empty() ? "FFFFFF" : f[1];
        keepTint(player);
        gTint = f[1];
    }
    std::set<std::string> want;
    for (auto &k : split(f[3], ',')) if (!k.empty()) want.insert(k);
    std::vector<Obj> extra;
    for (auto &e : gHeroes) {
        Obj c = il2cpp_gchandle_get_target(e.h);
        bool on = want.count(e.key) && c != current;                     // o poder do proprio heroi ja vem ligado
        auto it = gPowers.find(e.key);
        if (it != gPowers.end()) setActive(il2cpp_gchandle_get_target(it->second), on);
        else if (Obj prefab = on ? get<Obj>(c, fCharacterData_passivePrefab) : nullptr) {
            if (Pack *own = !gLook.empty() && gLook[0] == '@' ? packById(gLook.substr(1)) : nullptr) prefab = dressPower(*own, e.key, prefab);
            void *a[] = {prefab};
            Obj go = call(mUObject_Instantiate1, nullptr, a);            // mesma sequencia que o jogo usa ao iniciar a partida
            if (!go) continue;
            Obj t = call(mGameObject_get_transform0, go), root = call(mTransform_get_root0, call(mComponent_get_transform0, player));
            uint8_t stay = 0;
            void *b[] = {root, &stay};
            call(mTransform_SetParent2, t, b);
            float zero[3] = {0, 0, 0};
            void *z[] = {zero};
            call(mTransform_set_localPosition1, t, z);
            gPowers[e.key] = il2cpp_gchandle_new(go, false);
        }
        Pack *me = !gLook.empty() && gLook[0] == '@' ? packById(gLook.substr(1)) : nullptr;
        if (on && !(me && !me->skills.empty())) for (Obj p : list(get<Obj>(get<Obj>(c, fCharacterData_exclusivePowerups), fPowerupPoolProfile_powerupPool))) extra.push_back(p);
    }
    buildPowerups(gen, extra);
    if (f[2] != gHeroGun) { gHeroGun = f[2]; if (f[2] != gGunKey) useKey(player, gun, ammo, f[2]); }
}

// ---------------------------------------------------------------- contorno branco e cores: inimigos e tiros deles
// Cada inimigo ganha tres filhos de cor chapada com o mesmo desenho: dois brancos atras, deslocados 1 pixel nas diagonais opostas (juntos,
// fecham o contorno), e um colorido e transparente por cima. O jogo reaproveita os inimigos, entao os filhos sao criados uma vez so.
// Tudo usa a mesma textura e o mesmo material: o celular desenha a horda em poucos lotes.
struct Mark { uintptr_t comp, sr, kid[3]; Obj shown; int seen; bool shot, flip, hidden; };     // sr = 0: ja foi olhado e nao interessa
static std::map<Obj, Mark> gMarks;
static uintptr_t gFlatBox;                            // molde pronto, dentro do objeto desligado
static int gFlatTries, gMarkPass[3], gMarkFoes, gMarkShots, gLateAt = -100, gGround = INT32_MIN;
static bool gMarkOn;
static struct {                                    // so existe se o jogo tiver; a falta nao aparece como erro no menu
    Klass ai, touch, area, flash, tiles;
    Method *layer, *order, *enabled, *flip, *setFlip;
    Field flashSr, touchTag, shotTag, native;
} gOpt;

static void resolveMarks() {
    void *cs = image(CS), *tm = image("UnityEngine.TilemapModule.dll");
    auto cls = [&](const char *n) { Klass k = nullptr; for (const char *ns : {"flanne", ""}) if (cs && !k) k = il2cpp_class_from_name(cs, ns, n); return k; };
    auto text = [](Klass k) -> Field {             // so vale se for mesmo um texto
        Field f = k ? il2cpp_class_get_field_from_name(k, "hitTag") : nullptr;
        return f && il2cpp_field_get_type && !strcmp(il2cpp_class_get_name(il2cpp_class_from_type(il2cpp_field_get_type(f))), "String") ? f : nullptr;
    };
    gOpt.ai = cls("AIComponent"); gOpt.touch = cls("HarmfulOnContact"); gOpt.area = cls("EnemyAreaProjectile"); gOpt.flash = cls("FlashSprite");
    gOpt.tiles = tm ? il2cpp_class_from_name(tm, "UnityEngine.Tilemaps", "TilemapRenderer") : nullptr;
    if (kGameObject) gOpt.layer = findMethod(kGameObject, "get_layer", 0, "");
    if (kRenderer) { gOpt.order = findMethod(kRenderer, "get_sortingOrder", 0, ""); gOpt.enabled = findMethod(kRenderer, "get_enabled", 0, ""); }
    if (kSpriteRenderer) { gOpt.flip = findMethod(kSpriteRenderer, "get_flipX", 0, ""); gOpt.setFlip = findMethod(kSpriteRenderer, "set_flipX", 1, "Boolean"); }
    if (gOpt.flash) gOpt.flashSr = il2cpp_class_get_field_from_name(gOpt.flash, "Flashsprite");
    if (kUObject) gOpt.native = il2cpp_class_get_field_from_name(kUObject, "m_CachedPtr");
    gOpt.touchTag = text(gOpt.touch); gOpt.shotTag = text(kProjectile);
    LOG("contorno: ai=%d toque=%d/%d area=%d camada=%d ordem=%d virar=%d/%d", !!gOpt.ai, !!gOpt.touch, !!gOpt.touchTag, !!gOpt.area, !!gOpt.layer, !!gOpt.order, !!gOpt.flip, !!gOpt.setFlip);
}
// leitura direta, sem criar objeto na memoria do jogo: roda para cada inimigo em todo quadro
static bool flag(Method *m, Obj o, bool def) {
    if (!m) return def;
    return m->methodPointer ? ((bool (*)(Obj, Method *))m->methodPointer)(o, m) : callV<uint8_t>(m, o, def) != 0;
}
static void setFlip(Obj sr, bool on) { uint8_t v = on; void *a[] = {&v}; call(gOpt.setFlip, sr, a); }

// Se o jogo foi montado sem get_flipX: vira um desenho nosso de um lado para o outro e ve qual byte dele acompanha
static int gFlipAt = -1;
static bool peek(Obj sr, int at, uint8_t *to, size_t n) {
    char *p = get<char *>(sr, gOpt.native);
    if (!p) return false;
    iovec a{to, n}, b{p + at, n};
    return process_vm_readv(getpid(), &a, 1, &b, 1, 0) == (ssize_t)n;
}
static void learnFlip(Obj sr) {
    const int N = 0x280;
    uint8_t was[N], now[N];
    std::vector<bool> ok(N, true);
    for (int i = 0; i < 6; i++) {
        setFlip(sr, i & 1);
        if (!peek(sr, 0, now, N)) return;
        for (int k = 0; k < N; k++) if (now[k] != (i & 1) || (i && was[k] == now[k])) ok[k] = false;
        memcpy(was, now, N);
    }
    setFlip(sr, false);
    if (std::count(ok.begin(), ok.end(), true) == 1) gFlipAt = std::find(ok.begin(), ok.end(), true) - ok.begin();
    LOG("contorno: lado do desenho no byte %d", gFlipAt);
}
static bool flipped(Obj sr) {
    if (gOpt.flip) return flag(gOpt.flip, sr, false);
    uint8_t v = 0;
    return gFlipAt >= 0 && peek(sr, gFlipAt, &v, 1) && v == 1;
}

static Obj flatMold() {
    if (Obj m = gFlatBox ? il2cpp_gchandle_get_target(gFlatBox) : nullptr) return m;
    if (gFlatTries >= 5) return nullptr;
    gFlatTries++;
    Obj src = glowMold(), h = holder(), c = src && h ? cloneUnder(src, call(mGameObject_get_transform0, h)) : nullptr;
    if (!c) return nullptr;
    for (Obj x : parts(c, kSpriteTrailObject)) enable(x, false);
    callO(mUObject_set_name1, c, il2cpp_string_new("ModLeveContorno"));
    auto r = parts(c, kSpriteRenderer);
    if (r.empty()) return nullptr;
    if (!gOpt.flip && gOpt.setFlip && gOpt.native && gFlipAt < 0) learnFlip(r[0]);
    gFlatBox = il2cpp_gchandle_new(c, false);
    return c;
}
static int orderOf(Obj r) { return callV<int32_t>(gOpt.order, r, 0); }
static bool groundName(const std::string &n) { for (const char *w : {"Tile", "Ground", "Floor", "Background"}) if (n.find(w) != std::string::npos) return true; return false; }
static int groundTop() {                           // ordem de desenho mais alta do chao: o contorno nao pode ir para baixo dele
    int top = -30000;
    if (gOpt.tiles) { void *a[] = {typeOf(gOpt.tiles)}; for (Obj r : arr(call(mUObject_FindObjectsOfType1, nullptr, a))) top = std::max(top, orderOf(r)); }
    void *b[] = {typeOf(kSpriteRenderer)};
    for (Obj r : arr(call(mUObject_FindObjectsOfType1, nullptr, b))) if (Obj q = call(mSpriteRenderer_get_sprite0, r)) if (groundName(asset(q))) top = std::max(top, orderOf(r));
    return top;
}
static V4 foeColor(const std::string &n) {         // por especie; claras, porque os desenhos do jogo sao escuros. Vermelho fica so para os tiros
    static const V4 c[6] = {{1, .82f, .25f, .42f}, {1, .55f, .2f, .42f}, {.72f, .45f, 1, .42f}, {.3f, .85f, 1, .42f}, {1, .5f, .8f, .42f}, {.62f, 1, .35f, .42f}};
    static const struct { const char *w; int c; } kinds[] = {{"EyeBat", 4}, {"Eye", 0}, {"Brain", 4}, {"Lamprey", 2}, {"Squid", 3}, {"Ghost", 3}, {"Pumpkin", 1}, {"Spawner", 5}, {"Tentacle", 2}, {"Tree", 5}, {"Rhogog", 1}};
    for (auto &k : kinds) if (n.find(k.w) != std::string::npos) return c[k.c];
    unsigned h = 0;
    for (char x : n) { if (x == '_' && h) break; h = h * 31 + (unsigned char)x; }
    return c[h % 6];
}
// o desenho principal: nem os circulos que abrem a neblina, nem o brilho dos olhos, nem o clarao de quando apanha
static Obj mainSprite(Obj go, std::string &name) {
    std::vector<Obj> skip;
    if (gOpt.flash && gOpt.flashSr) for (Obj f : parts(go, gOpt.flash)) skip.push_back(get<Obj>(f, gOpt.flashSr));
    Obj circle = nullptr;
    for (Obj r : parts(go, kSpriteRenderer)) {
        Obj q = has(skip, r) ? nullptr : call(mSpriteRenderer_get_sprite0, r);
        if (!q) continue;
        name = asset(q);
        std::string end = name.size() > 2 ? name.substr(name.size() - 2) : "";
        if (end == "Em" || end == "EM" || asset(call(mComponent_get_gameObject0, r)).find("ModLeve") != std::string::npos) continue;
        if (name != "T_Circle") return r;
        if (!circle && gOpt.layer && callV<int32_t>(gOpt.layer, call(mComponent_get_gameObject0, r), 8) != 8) circle = r;
    }
    name = "T_Circle";
    return circle;
}
static void paintMark(Mark &m, Obj sr) {           // repete nos filhos o quadro e o lado do desenho
    Obj s = call(mSpriteRenderer_get_sprite0, sr);
    bool hide = !s || !flag(gOpt.enabled, sr, true), flip = s && flipped(sr);
    if (hide == m.hidden && (hide || (s == m.shown && flip == m.flip))) return;
    for (uintptr_t h : m.kid) {
        Obj k = il2cpp_gchandle_get_target(h);
        if (!k) continue;
        if (hide != m.hidden) { uint8_t v = !hide; void *a[] = {&v}; call(mRenderer_set_enabled1, k, a); }
        if (hide) continue;
        if (s != m.shown) callO(mSpriteRenderer_set_sprite1, k, s);
        if (flip != m.flip) setFlip(k, flip);
    }
    m.hidden = hide;
    if (!hide) { m.shown = s; m.flip = flip; }
}
static bool dressMark(Mark &m, Obj sr, const std::string &name) {
    if (gGround == INT32_MIN) { gGround = groundTop(); LOG("contorno: chao na ordem %d", gGround); }
    Obj mold = flatMold(), body = call(mComponent_get_transform0, sr);
    if (!mold || !body) return false;
    Obj go = call(mComponent_get_gameObject0, sr);
    int base = orderOf(sr), layer = callV<int32_t>(gOpt.layer, go, m.shot ? 9 : 0), under = gGround < base - 1 ? base - 1 : base;
    V4 white{1, 1, 1, .9f}, over = m.shot ? V4{1, .13f, .22f, .85f} : foeColor(name);
    float unit = 0;
    for (int i = 0; i < 3; i++) {
        Obj c = cloneUnder(mold, body), tr = c ? call(mGameObject_get_transform0, c) : nullptr;
        auto r = c ? parts(c, kSpriteRenderer) : std::vector<Obj>{};
        if (r.empty()) return false;
        m.kid[i] = il2cpp_gchandle_new(r[0], false);
        V3 at{1, 0, 0};
        void *a[] = {&at};
        if (!i) {                                  // quanto vale 1 unidade do desenho na tela (as balas do jogo sao encolhidas 10 vezes)
            call(mTransform_set_localPosition1, tr, a);
            V3 p = posOf(tr), q = posOf(body);
            unit = clampf(hypotf(p.x - q.x, p.y - q.y), .05f, 20);
        }
        float px = (m.shot ? 1.4f : 1) / 32 / unit;
        at = i == 2 ? V3{0, 0, -.01f} : V3{i ? px : -px, i ? -px : px, .01f};
        call(mTransform_set_localPosition1, tr, a);
        scaleTo(tr, 1);
        void *col[] = {i == 2 ? &over : &white};
        call(mSpriteRenderer_set_color1, r[0], col);
        callI(mRenderer_set_sortingOrder1, r[0], i < 2 ? under : m.shot ? base + 1 : base);
        callI(mGameObject_set_layer1, c, layer);
        setActive(c, true);
    }
    return true;
}
static bool foeWord(const std::string &n) { for (const char *w : {"Monster", "Rhogog", "Enemy", "Boss", "Lamprey"}) if (n.find(w) != std::string::npos) return true; return false; }
static void freeMark(Mark &m) { for (uintptr_t h : {m.comp, m.sr, m.kid[0], m.kid[1], m.kid[2]}) if (h) il2cpp_gchandle_free(h); }
static void endMarks() {                           // a cena acabou: os desenhos vao junto com ela
    for (auto &m : gMarks) freeMark(m.second);
    gMarks.clear();
    if (gFlatBox) il2cpp_gchandle_free(gFlatBox);
    gFlatBox = 0; gFlatTries = 0; gMarkFoes = gMarkShots = 0; gLateAt = -100; gGround = INT32_MIN;
    memset(gMarkPass, 0, sizeof gMarkPass);
}
static bool findMarks(int kind) {                  // verdadeiro se sobrou gente para o proximo quadro; 0 = inimigos, 1 = o que machuca ao encostar, 2 = tiros
    Klass k = kind == 0 ? (gOpt.ai ? gOpt.ai : kHealth) : kind == 1 ? gOpt.touch : kProjectile;
    std::vector<Obj> all;
    for (Klass q : {k, kind == 1 ? gOpt.area : nullptr}) if (q) { void *a[] = {typeOf(q)}; for (Obj c : arr(call(mUObject_FindObjectsOfType1, nullptr, a))) all.push_back(c); }
    int pass = ++gMarkPass[kind], fresh = 0;
    bool more = false;
    for (Obj c : all) {
        auto it = gMarks.find(c);
        if (it != gMarks.end() && il2cpp_gchandle_get_target(it->second.comp) != c) { freeMark(it->second); gMarks.erase(it); it = gMarks.end(); }   // endereco reaproveitado
        if (it != gMarks.end()) { it->second.seen = pass * 3 + kind; continue; }
        if (fresh >= 4) { more = true; continue; } // poucos por quadro, para nao engasgar quando nasce uma horda
        Obj go = call(mComponent_get_gameObject0, c);
        if (!go) continue;
        std::string name;
        bool foe = kind == 0;
        Mark m{};
        m.comp = il2cpp_gchandle_new_weakref(c, false);
        m.shot = !foe; m.seen = pass * 3 + kind;
        if (foe && !gOpt.ai && callV<uint8_t>(mHealth_get_IsPlayer0, c, 1)) { gMarks[c] = m; continue; }
        std::vector<Obj> ours;                     // ja marcado por outro componente, ou copia que o jogo fez de um inimigo marcado
        for (Obj x : parts(go, kSpriteRenderer)) if (Obj g = call(mComponent_get_gameObject0, x)) if (asset(g).find("ModLeveContorno") != std::string::npos) ours.push_back(g);
        if (foe) for (Obj g : ours) setActive(g, false);
        Obj sr = nullptr;
        if (foe) sr = mainSprite(go, name);
        else if (!ours.empty()) ;
        else if (parts(go, kHealth).empty()) {     // o corpo do inimigo tambem machuca, mas ja entrou como inimigo
            bool area = gOpt.area && il2cpp_object_get_class(c) == gOpt.area;
            Field f = kind == 2 ? gOpt.shotTag : area ? nullptr : gOpt.touchTag;
            std::u16string tag = f ? str(get<Obj>(c, f)) : u"";
            if (area || tag.empty() || tag.find(u"Player") != std::u16string::npos) sr = mainSprite(go, name);
            if (sr && !area && tag.empty() && !foeWord(name)) sr = nullptr;
        }
        if (foe && !sr) { il2cpp_gchandle_free(m.comp); continue; }        // ainda surgindo, sem desenho: tenta de novo
        if (sr) {
            fresh++;
            if (!dressMark(m, sr, name)) { freeMark(m); if (!gFlatBox) return false; continue; }
            m.sr = il2cpp_gchandle_new(sr, false);
            paintMark(m, sr);
        }
        gMarks[c] = m;
    }
    return more;
}
static void hideMarks(bool hide) {
    for (auto &q : gMarks) for (uintptr_t h : q.second.kid) if (Obj k = h ? il2cpp_gchandle_get_target(h) : nullptr) setActive(call(mComponent_get_gameObject0, k), !hide);
}
static void runMarks() {
    bool on = gTog[T_MARK] && (gOpt.flip || !gOpt.setFlip || gFlipAt >= 0 || !gFlatBox);      // sem saber o lado do desenho, o contorno sairia torto
    if (on != gMarkOn) { gMarkOn = on; hideMarks(!on); }
    if (!on || gFrame < 40) return;
    static int left = -1;
    if (left >= 0 || gFrame % 4 == 0) { int k = left >= 0 ? left : gFrame / 4 % 3; left = findMarks(k) ? k : -1; }
    int foes = 0, shots = 0;
    for (auto &q : gMarks) {
        Mark &m = q.second;
        if (!m.sr || m.seen / 3 != gMarkPass[m.seen % 3]) continue;        // guardado pelo jogo
        Obj sr = il2cpp_gchandle_get_target(m.sr);
        if (!sr) continue;
        (m.shot ? shots : foes)++;
        paintMark(m, sr);
        if (m.hidden) m.seen %= 3;                 // sumiu ou foi destruido: so olha de novo na proxima busca
    }
    gMarkFoes = foes; gMarkShots = shots;
}

#include "mapas.h"

static void resetCustom() {                        // partida nova: a cena antiga ja foi destruida
    endMarks();
    resetMap();
    endPlanes();
    restoreEvolutions();
    gTaken.clear(); gSkillPack.clear();
    for (auto &f : gFused) {
        il2cpp_gchandle_free(f.second.data);
        for (auto &b : f.second.bullets) { il2cpp_gchandle_free(b.go); if (b.sfx) il2cpp_gchandle_free(b.sfx); }
    }
    gFused.clear();
    for (auto &x : gShots) if (x.proj) forget(x);
    gShots.clear();
    gLastAmmo = -1;
    gCorpses = 0; gNextTower = 0; gArcTick = 0;
    gFlora = {};
    freeFoes();
    for (auto &h : gHooks) il2cpp_gchandle_free(h.tr);
    gHooks.clear();
    bool had = false;
    for (auto &p : gPacks) for (auto &u : p.ups) had |= u.count, u.count = 0;
    if (had) publishPacks(gPacks);
    for (auto &p : gPowers) il2cpp_gchandle_free(p.second);
    gPowers.clear();
    if (gHolder) il2cpp_gchandle_free(gHolder);
    gHolder = 0;
    for (auto &l : gLive) { il2cpp_gchandle_free(l.go); il2cpp_gchandle_free(l.tr); il2cpp_gchandle_free(l.sr); }
    gLive.clear();
    if (gFxMold) il2cpp_gchandle_free(gFxMold);
    gFxMold = 0;
    if (gClone) il2cpp_gchandle_free(gClone);
    gClone = 0;
    gEquipped.clear();
    gPickDone = false;
    gGunKey.clear(); gLook.clear(); gTint.clear(); gHeroGun.clear();
    gLastTimer = 0;
}

static void publishFusions() {
    std::vector<Entry> v;
    for (auto &f : kFusions) { Entry e{}; e.name = f.name; e.desc = f.desc; e.key = "F" + std::to_string(v.size()); v.push_back(e); }
    publish(2, v);
}

// Soma apenas a diferenca necessaria para que (1+bonus) fique multiplicado por "want",
// mesmo que o jogador pegue outros upgrades depois.
static bool tuneMul(Obj mod, float want, float &ours) {
    if (!mod) return false;
    float cur = get<float>(mod, fStatMod__multiplierBonus);
    float d = want == 1 ? 0 : (1 + cur - ours) * (want - 1);
    if (fabsf(d - ours) <= 0.0005f * (1 + fabsf(d))) return false;
    callF(mStatMod_AddMultiplierBonus1, mod, d - ours);
    ours = d;
    return true;
}

static void scaleObj(Obj go, float s) {
    if (!go) return;
    float v[3] = {s, s, s};
    void *a[] = {v};
    call(mTransform_set_localScale1, call(mGameObject_get_transform0, go), a);
}

static void setToggle(Obj toggle, bool want, bool &on) {
    if (!toggle || want == on) return;
    call(want ? mBoolToggle_Flip0 : mBoolToggle_UnFlip0, toggle);
    on = want;
}

static void applyPowerup(Obj player, Obj gen, int i) {
    if (i < 0 || i >= (int)gPow.size()) return;
    Entry &e = gPow[i];
    Obj p = il2cpp_gchandle_get_target(e.h);
    if (!p) return;
    callO(mPlayerController_ApplyPowerup1, player, p);
    if (e.cat == CAT_DEVIL) callO(mPowerupGenerator_RemoveFromDevilPool1, gen, p);
    else if (e.cat == CAT_HERO) callO(mPowerupGenerator_RemoveFromCharacterPool1, gen, p);
    else if (!e.repeat) { uint8_t rec = 1; void *a[] = {p, &rec}; call(mPowerupGenerator_RemoveFromPool2, gen, a); }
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
    Obj gunData = gun ? call(mGun_get_gunData0, gun) : nullptr;
    if (!stats || !gen || !health || !xp || !hero || !gunData) return;   // partida ainda carregando

    if (!gRun || il2cpp_gchandle_get_target(gRun) != stats) {             // partida nova
        if (gRun) il2cpp_gchandle_free(gRun);
        gRun = il2cpp_gchandle_new_weakref(stats, false);
        memset(gMul, 0, sizeof gMul); memset(gFlat, 0, sizeof gFlat);
        gGodOn = gAmmoOn = gFreezeOn = false;
        gLevelUps = gLevelWait = gFrame = 0;
        resetCustom();
        gApply.clear();
        std::lock_guard<std::mutex> l(gMx);
        gQueue.clear();
    }
    gFrame++;
    if (takePacks()) {                                                   // pacotes novos: refaz as armas deles
        endFlora();
        stopFx();
        endShots();
        for (auto f = gFused.begin(); f != gFused.end();) if (f->first[0] == '#') f = gFused.erase(f); else ++f;
        gLook.clear();
        std::string k = gGunKey;
        if (gFrame > 30 && !k.empty() && k[0] == '#') { gGunKey.clear(); useKey(player, gun, ammo, k); }   // a arma na mao tambem
    }
    if (gFrame == 30) {                                                   // espera os pools ficarem prontos
        buildGuns();
        buildHeroes(hero);
        buildPowerups(gen, {});
        gHeroDirty = true;
    }
    if (gFrame > 35 && gHeroDirty.exchange(false)) applyHero(player, gen, gun, ammo, hero);
    if (gFrame > 35 && gFrame % 20 == 0) keepTint(player);
    if (gFrame > 35) runSkills(player, gen, health);
    if (std::string k = gunKey(gunData); !k.empty() && k[0] == '#' && k != gGunKey) { gGunKey = k; gBulletAt = 0; endShots(); }
    if (gFrame > 35) syncEvolutions();
    rotateBullets(gun, gunData);
    runMec(player, gun, ammo, gunData, callV<float>(mTime_get_timeScale0, nullptr, 1) == 0);
    animatePack(player, health);
    runFx(player, gun, health, callV<float>(mTime_get_timeScale0, nullptr, 1) == 0);
    runMap(player, health, gunData, callV<float>(mTime_get_timeScale0, nullptr, 1) == 0);
    if (gFrame - gLateAt > 2) runMarks();                                // o normal e rodar no LateUpdate, depois da animacao do jogo

    // estatisticas
    for (int s = 0; s < STATS; s++) {
        float want = gVal[s];
        if (s == S_DAMAGE && gTog[T_ONEHIT]) want = 5000;
        if (want == (isFlat(s) ? 0 : 1) && gMul[s] == 0 && gFlat[s] == 0) continue;
        Obj mod; { int32_t i = s; void *a[] = {&i}; mod = call(mStatsHolder_get_Item1, stats, a); }
        if (!mod) continue;
        bool changed;
        if (isFlat(s)) {
            int d = (int)want - gFlat[s];
            if ((changed = d != 0)) { callI(mStatMod_AddFlatBonus1, mod, d); gFlat[s] += d; }
        } else changed = tuneMul(mod, want, gMul[s]);
        if (!changed) continue;
        // estas quatro o jogo so aplica na hora em que o upgrade e pego
        if (s == S_MAXHP) callI(mHealth_set_maxHP1, health, (int)fmaxf(1, floorf(modify(mod, get<int32_t>(hero, fCharacterData_startHP)))));
        if (s == S_PICKUP || s == S_VISION)
            scaleObj(call(mGameObject_FindGameObjectWithTag1, nullptr, (void *[]){il2cpp_string_new(s == S_PICKUP ? "Pickupper" : "PlayerVision")}), modify(mod, 1));
        if (s == S_SIZE) {
            Obj spr = get<Obj>(player, fPlayerController_playerSprite);
            float m = modify(mod, 1), v[3] = {m, m, m};
            void *a[] = {v};
            if (Obj t = spr ? call(mComponent_get_transform0, spr) : nullptr) call(mTransform_set_localScale1, t, a);
        }
    }
    tuneMul(get<Obj>(xp, fPlayerXP_xpMultiplier), gVal[V_XP], gMul[STATS]);
    setToggle(get<Obj>(health, fHealth_isInvincible), gTog[T_GOD], gGodOn);
    setToggle(get<Obj>(ammo, fAmmo_infiniteAmmo), gTog[T_AMMO], gAmmoOn);

    // relogio e velocidade (o jogo usa timeScale 0 quando pausa: ai nao mexemos)
    Obj timer = getStatic<Obj>(kGameTimer, fGameTimer_SharedInstance);
    float now = timer ? callV<float>(mGameTimer_get_timer0, timer, 0) : 0;
    if (gTog[T_FREEZE] && timer) {
        if (!gFreezeOn) gFrozenAt = now;
        else callF(mGameTimer_SetTimer1, timer, gFrozenAt);
    }
    gFreezeOn = gTog[T_FREEZE];
    float scale = callV<float>(mTime_get_timeScale0, nullptr, 1), speed = gVal[V_SPEED];
    if (scale != speed && (scale == 1 || scale == gSpeedSet)) { callF(mTime_set_timeScale1, nullptr, speed); gSpeedSet = speed; }
    bool paused = scale == 0 || getStatic<uint8_t>(kPauseController, fPauseController_isPaused);

    // pedidos do menu
    std::vector<Action> q;
    { std::lock_guard<std::mutex> l(gMx); q.swap(gQueue); }
    bool listChanged = false;
    for (Action &c : q) switch (c.id) {
        case A_HEAL: callI(mHealth_Heal1, health, callV<int32_t>(mHealth_get_maxHP0, health, 1)); break;
        case A_KILL: {
            void *a[] = {typeOf(kHealth)};
            for (Obj h : arr(call(mUObject_FindObjectsOfType1, nullptr, a)))
                if (h != health && !callV<uint8_t>(mHealth_get_IsPlayer0, h, 1)) { uint8_t n = 1; void *b[] = {&n}; call(mHealth_AutoKill1, h, b); }
            break;
        }
        case A_LEVEL: gLevelUps += c.arg; break;
        case A_FORWARD:
            if (timer) { callF(mGameTimer_FastForward1, timer, c.arg); gFrozenAt += c.arg; }
            break;
        case A_POWERUP: gApply.push_back(c.arg); break;
        case A_ALL:
            for (size_t i = 0; i < gPow.size(); i++) if (gPow[i].cat == c.arg && !gPow[i].count) gApply.push_back(i);
            break;
        case A_GUN:
            if (c.arg >= 0 && c.arg < (int)gGuns.size()) useGun(player, gun, ammo, gGuns[c.arg]);
            break;
        case A_FUSION:
            if (c.arg >= 0 && c.arg < FUSIONS) useKey(player, gun, ammo, "F" + std::to_string(c.arg));
            break;
        case A_PACK:
            if (c.arg < 0 || c.arg / 100 >= (int)gPacks.size()) break;
            if (c.arg % 100 >= 50) useKey(player, gun, ammo, "#" + gPacks[c.arg / 100].id + "!" + std::to_string(c.arg % 100 - 50));
            else if (c.arg % 100) upgradePack(gunData, c.arg);
            else useKey(player, gun, ammo, "#" + gPacks[c.arg / 100].id);
            break;
        case A_FUSE: {
            int a = c.arg / 1000, b = c.arg % 1000;
            if (a >= 0 && a < (int)gGuns.size() && b < (int)gGuns.size()) useKey(player, gun, ammo, "L" + gGuns[a].key + "+" + gGuns[b].key);
            break;
        }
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
    else if (gLevelUps > 0) { gLevelUps--; gLevelWait = 45; void *a[] = {nullptr, nullptr}; call(mPlayerXP_GmLvUp2, xp, a); }

    if (gFrame % 15 == 0) {
        std::u16string s = num(callV<int32_t>(mPlayerXP_get_level0, xp, 0)) + u"\t" + num(callV<int32_t>(mHealth_get_HP0, health, 0)) + u"\t" +
            num(callV<int32_t>(mHealth_get_maxHP0, health, 0)) + u"\t" + num((long)now) + u"\t" + gunName(gunData) + u"\t" + wide(gunKey(gunData)) + u"\t" + num(gMarkFoes) + u"\t" + num(gMarkShots);
        std::lock_guard<std::mutex> l(gMx);
        gStatus = s;
    }
    gBeat = nowMs();
}

// ---------------------------------------------------------------- tudo liberado (na tela inicial)
// So o que o jogo libera com almas ganhas jogando: herois, armas e runas. A loja fica como esta.
static void unlockAll() {
    if (!call(mSaveSystem_get_data0, nullptr)) return;
    bool changed = false;
    uint8_t no = 0;
    auto item = [&](int32_t id) {
        void *q[] = {&id}, *a[] = {&id, &no};
        if (callV<uint8_t>(mSaveSystem_IsUnlock1, nullptr, 0, q)) return;
        call(mSaveSystem_UnclockItem2, nullptr, a);
        changed = true;
    };
    auto rune = [&](int32_t id) {
        int32_t lv = 5;
        void *q[] = {&id}, *a[] = {&id, &lv, &no};
        if (callV<int32_t>(mSaveSystem_GetRuneLv1, nullptr, 5, q) >= lv) return;
        call(mSaveSystem_SetRuneLv3, nullptr, a);
        changed = true;
    };
    for (int i = 101; i <= 115; i++) item(i);
    for (int i = 201; i <= 212; i++) item(i);
    for (int i = 1; i <= 12; i++) rune(1000 + i), rune(2000 + i);
    if (changed) { void *a[] = {&no}; call(mSaveSystem_Save1, nullptr, a); }        // salva so no aparelho
    LOG("liberar tudo: %s", changed ? "feito" : "ja estava");
}

typedef void (*UpdateFn)(Obj, Method *);
static UpdateFn gOrigLate;
static void hookLate(Obj self, Method *m) {
    gOrigLate(self, m);
    if (il2cpp_object_get_class(self) == kGameController && gRun && gFrame != gLateAt) { gLateAt = gFrame; runMarks(); return; }
    if (il2cpp_object_get_class(self) != kTitleScreenController) return;
    static int wait = 0;                           // espera o jogo ler o progresso salvo
    if (wait < 90 && ++wait == 90) unlockAll();
    gTitleAt = nowMs();
    if (wait >= 90) { tickTitle(self); tickTitleGuns(self); }
}
static UpdateFn gOrigUpdate;
static void hookUpdate(Obj self, Method *m) {
    gOrigUpdate(self, m);
    tick(self);
}

// ---------------------------------------------------------------- ponte com o menu (Java)
static jstring toJ(JNIEnv *e, const std::u16string &s) { return e->NewString((const jchar *)s.data(), (jsize)s.size()); }
static void nSet(JNIEnv *, jclass, jint id, jfloat v) { if (id >= 0 && id < V_COUNT && std::isfinite(v)) gVal[id] = v; }
static void nToggle(JNIEnv *, jclass, jint id, jboolean on) { if (id >= 0 && id < T_COUNT) gTog[id] = on; }
static void nAct(JNIEnv *, jclass, jint id, jint arg) {
    if (id == A_MAP) { if (arg >= 0 && arg < MAPS) gMapWant = arg; return; }       // vale tambem fora da partida
    std::lock_guard<std::mutex> l(gMx); if (gQueue.size() < 200) gQueue.push_back({id, arg});
}
static jint nVersion(JNIEnv *, jclass) { return gVersion; }
static jstring nList(JNIEnv *e, jclass, jint w) { std::lock_guard<std::mutex> l(gMx); return toJ(e, w >= 0 && w < 8 ? gList[w] : w == 8 ? gMapNote : w == 9 && nowMs() - gTitleAt < 1200 ? u"1" : u""); }
static jstring nStatus(JNIEnv *e, jclass) {   // vazio = fora de partida
    if (nowMs() - gBeat > 1500) return e->NewStringUTF("");
    std::lock_guard<std::mutex> l(gMx);
    return toJ(e, gStatus);
}
static void nHero(JNIEnv *e, jclass, jstring js) {
    const char *c = e->GetStringUTFChars(js, nullptr);
    { std::lock_guard<std::mutex> l(gMx); gHeroCfg = c; }
    e->ReleaseStringUTFChars(js, c);
    gHeroDirty = true;
}
static void nPacks(JNIEnv *e, jclass, jstring js) {
    const char *c = e->GetStringUTFChars(js, nullptr);
    std::string dir = c;
    e->ReleaseStringUTFChars(js, c);
    loadPacks(dir);
    publishMaps(dir);
}
static jstring nMissing(JNIEnv *e, jclass) { return e->NewStringUTF(gMissing.c_str()); }

static bool bad(JNIEnv *e, const char *where) {
    if (!e->ExceptionCheck()) return false;
    LOG("erro java em %s", where);
    e->ExceptionDescribe(); e->ExceptionClear();
    return true;
}

static jbyteArray nBundle(JNIEnv *e, jclass) {       // zip com os herois que vem dentro do programa
    jsize n = (jsize)(packs_zip_end - packs_zip);
    jbyteArray r = e->NewByteArray(n);
    if (r) e->SetByteArrayRegion(r, 0, n, (const jbyte *)packs_zip);
    return r;
}
static jint nBuild(JNIEnv *, jclass) { return MOD_VERSION; }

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
        {"hero", "(Ljava/lang/String;)V", (void *)nHero},
        {"packs", "(Ljava/lang/String;)V", (void *)nPacks},
        {"build", "()I", (void *)nBuild}, {"bundle", "()[B", (void *)nBundle},
        {"status", "()Ljava/lang/String;", (void *)nStatus}, {"missing", "()Ljava/lang/String;", (void *)nMissing}};
    e->RegisterNatives(menu, nm, sizeof nm / sizeof *nm);
    if (bad(e, "RegisterNatives")) return false;
    e->NewGlobalRef(menu);
    e->CallStaticVoidMethod(menu, e->GetStaticMethodID(menu, "start", "(Landroid/app/Activity;)V"), act);
    return !bad(e, "start");
}

static void *worker(void *) {
    std::string dir = updateDir();
    if (loadUpdate(dir, MOD_VERSION)) { LOG("versao %d passou a vez para a atualizacao", MOD_VERSION); return nullptr; }
    LOG("versao %d", MOD_VERSION);
    void *h = nullptr;
    while (!(h = dlopen("libil2cpp.so", RTLD_NOW | RTLD_NOLOAD))) usleep(200000);
    bool ok = true;
#define X(r, n, a) if (!(*(void **)&n = dlsym(h, #n))) { LOG("sem %s", #n); ok = false; }
    API(X)
#undef X
    *(void **)&il2cpp_class_get_fields = dlsym(h, "il2cpp_class_get_fields");
    *(void **)&il2cpp_field_get_type = dlsym(h, "il2cpp_field_get_type");
    *(void **)&il2cpp_field_get_flags = dlsym(h, "il2cpp_field_get_flags");
    if (!ok) return nullptr;
    while (!il2cpp_get_corlib()) usleep(200000);   // so existe depois do il2cpp_init
    sleep(4);                                      // deixa o jogo terminar de iniciar

    void *t = il2cpp_thread_attach(il2cpp_domain_get());
    resolveAll();
    resolveMarks();
    publishFusions();
    JavaVM *vm = (JavaVM *)callV<void *>(mAndroidJNI_GetJavaVM0, nullptr, nullptr);
    if (mGameController_Update0) {
        gOrigUpdate = (UpdateFn)mGameController_Update0->methodPointer;
        __atomic_store_n(&mGameController_Update0->methodPointer, (void *)hookUpdate, __ATOMIC_RELEASE);
    }
    if (mStateMachine_LateUpdate0) {
        gOrigLate = (UpdateFn)mStateMachine_LateUpdate0->methodPointer;
        __atomic_store_n(&mStateMachine_LateUpdate0->methodPointer, (void *)hookLate, __ATOMIC_RELEASE);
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
    sleep(20);
    if (readInt(dir + "/tries")) writeInt(dir + "/tries", 0);   // rodou bem: versao aprovada
    return nullptr;
}

__attribute__((constructor)) static void init() {
    for (int i = 0; i < V_COUNT; i++) gVal[i] = i < STATS && isFlat(i) ? 0 : 1;
    pthread_t t;
    if (!pthread_create(&t, nullptr, worker, nullptr)) pthread_detach(t);
}
