// Mapas novos: chao, arvores, casas, baus e santuarios desenhados por cima da fase do jogo.
// O mundo e sorteado em quadrados de 16 unidades; so os que estao perto da camera existem de verdade.
// Este arquivo entra no meio do main.cpp e usa as funcoes dele. Os dados ficam em mapas/<id>/ (veja mapas/README.md).
#pragma once

static const float CH = 16;                        // lado de um quadrado do mundo
static const char *const kMaps[] = {"", "cerejeiras", "oasis"};       // 0 = mapa do jogo; a ordem e a do menu e do que fica salvo
static const int MAPS = sizeof kMaps / sizeof *kMaps;
static std::atomic<int> gMapWant{0};
static std::string gMapDir;                        // pasta dos pacotes; protegida por gMx

// ---------------- dados de um mapa
struct Cut { int x, y, w, h; };
struct Def {
    std::string name;
    std::vector<Cut> cut;                          // um recorte por quadro
    std::vector<uintptr_t> spr;
    float w = 1, h = 1, rx = 0, ry = 0;            // tamanho e base (sombra e alcance), em unidades do jogo
    int glow = 0;                                  // 1 = luz quente, 2 = luz da area sombria
    bool shadow = true;
    int use = 0;
};
enum { U_NONE, U_CHEST, U_GOLD, U_DARK, U_SHRINE, U_WELL, U_FIRE };
struct Put { int def; float x, y; };
struct Scene { bool dark; int floor, weight; std::vector<Put> puts; };
struct Lake { int floor; float x, y, rx, ry; };
struct Loose { float chance = 0; std::vector<std::pair<int, int>> pick; int sum = 0; };
struct MapData {
    bool ok = false;
    std::string dir;
    std::u16string name, text, safe, dark;
    std::vector<Def> defs;
    std::vector<Scene> scenes;
    Scene start{};
    std::vector<Lake> lakes;
    Loose loose[2];
    float veil[4] = {.1f, .05f, .2f, .3f};         // cor e forca do escuro
    uintptr_t floorTex = 0, artTex = 0, floor[32] = {};
    int floorW = 0, floorH = 0, artW = 0, artH = 0;
    int find(const std::string &n) const { for (size_t i = 0; i < defs.size(); i++) if (defs[i].name == n) return (int)i; return -1; }
};
static const float ART = 32, FLOOR = 16;           // pixels por unidade

static bool readMap(const std::string &dir, MapData &m) {
    m = MapData();
    m.dir = dir;
    auto lines = split(readFile(dir + "/mapa.txt", 65536), '\n');
    for (auto &l : lines) if (!l.empty() && l.back() == '\r') l.pop_back();
    for (auto &l : lines) if (!l.rfind("coisa=", 0)) {                     // primeiro os recortes: o resto usa os nomes
        size_t s = l.find(';');
        if (s == std::string::npos) continue;
        Def d;
        d.name = l.substr(6, s - 6);
        for (auto &q : split(l.substr(s + 1), '|')) { Cut c; if (sscanf(q.c_str(), "%d,%d,%d,%d", &c.x, &c.y, &c.w, &c.h) == 4 && c.x >= 0 && c.y >= 0 && c.w > 0 && c.h > 0 && c.w <= 1024 && c.h <= 1024) d.cut.push_back(c); }
        if (d.cut.empty()) continue;
        d.w = d.cut[0].w / ART; d.h = d.cut[0].h / ART;
        d.spr.resize(d.cut.size());
        if (d.name == "bau") d.use = U_CHEST; else if (d.name == "bau_ouro") d.use = U_GOLD; else if (d.name == "bau_sombrio") d.use = U_DARK;
        m.defs.push_back(d);
    }
    auto puts = [&](const std::string &s) {
        std::vector<Put> r;
        for (auto &q : split(s, ' ')) {
            size_t a = q.find('@');
            Put p;
            if (a == std::string::npos || sscanf(q.c_str() + a + 1, "%f,%f", &p.x, &p.y) != 2 || !(fabsf(p.x) <= CH / 2 && fabsf(p.y) <= CH / 2)) continue;
            if ((p.def = m.find(q.substr(0, a))) >= 0 && r.size() < 40) r.push_back(p);
        }
        return r;
    };
    auto each = [&](const std::string &v, char c, auto f) { for (auto &q : split(v, c)) if (int i = m.find(q.substr(0, q.find_first_of(",:"))); i >= 0) f(m.defs[i], q); };
    for (auto &l : lines) {
        size_t e = l.find('=');
        if (l.empty() || l[0] == '#' || e == std::string::npos) continue;
        std::string k = l.substr(0, e), v = l.substr(e + 1);
        auto u = split(v, ';');
        if (k == "nome") m.name = utf8(v);
        else if (k == "texto") m.text = utf8(v);
        else if (k == "seguro") m.safe = utf8(v);
        else if (k == "sombrio") m.dark = utf8(v);
        else if (k == "veu") {
            unsigned c; float a;
            if (sscanf(v.c_str(), "%x,%f", &c, &a) == 2) { m.veil[0] = (c >> 16 & 255) / 255.f; m.veil[1] = (c >> 8 & 255) / 255.f; m.veil[2] = (c & 255) / 255.f; m.veil[3] = clampf(a, 0, .8f); }
        }
        else if (k == "solido") each(v, ';', [](Def &d, const std::string &q) { float a, b; if (sscanf(q.c_str() + d.name.size(), ",%f,%f", &a, &b) == 2) { d.rx = clampf(a, .1f, 4); d.ry = clampf(b, .1f, 4); } });
        else if (k == "altar") each(v, ',', [](Def &d, const std::string &) { d.use = U_SHRINE; });
        else if (k == "fonte") each(v, ',', [](Def &d, const std::string &) { d.use = U_WELL; });
        else if (k == "fogo") each(v, ',', [](Def &d, const std::string &) { d.use = U_FIRE; });
        else if (k == "sem_sombra") each(v, ',', [](Def &d, const std::string &) { d.shadow = false; });
        else if (k == "brilho") each(v, ';', [](Def &d, const std::string &q) { d.glow = q.find(":quente") != std::string::npos ? 1 : 2; });
        else if (k == "lago" && u.size() > 1) for (size_t i = 1; i < u.size(); i++) { Lake a{atoi(u[0].c_str()), 0, 0, 0, 0}; if (sscanf(u[i].c_str(), "%f,%f,%f,%f", &a.x, &a.y, &a.rx, &a.ry) == 4 && a.rx > .1f && a.ry > .1f) m.lakes.push_back(a); }
        else if (k == "inicio" && u.size() == 2) m.start = {false, 14 + std::max(0, std::min(atoi(u[0].c_str()), 10)), 1, puts(u[1])};
        else if (k == "cena" && u.size() == 4) { int f = atoi(u[1].c_str()); bool d = u[0] == "sombra"; m.scenes.push_back({d, std::max(0, std::min(d ? f : 14 + f, 31)), std::max(1, std::min(atoi(u[2].c_str()), 1000)), puts(u[3])}); }
        else if (k == "solto" && u.size() == 3) {
            Loose &o = m.loose[u[0] == "sombra"];
            o.chance = clampf(strtof(u[1].c_str(), nullptr), 0, 1);
            for (auto &q : split(u[2], ',')) { size_t a = q.find(':'); int i = m.find(q.substr(0, a)), w = a == std::string::npos ? 1 : atoi(q.c_str() + a + 1); if (i >= 0 && w > 0 && w < 1000) { o.pick.push_back({i, w}); o.sum += w; } }
        }
    }
    for (auto &a : m.lakes) if (a.floor < 25) a.floor += 14;               // no arquivo, os claros contam do zero
    bool light = false, dark = false;
    for (auto &s : m.scenes) (s.dark ? dark : light) = true;
    return m.ok = !m.name.empty() && light && dark && m.loose[0].sum > 0 && m.loose[1].sum > 0;
}

// ---------------- mundo sorteado
struct Item { int def; float x, y; };
struct Chunk { int floor = 14; std::vector<Item> items; };
static uint64_t gSeed;
static uint32_t dice(int a, int b, int k) {        // sempre o mesmo numero para o mesmo lugar
    uint64_t h = gSeed ^ (uint64_t)(uint32_t)a * 0x9E3779B97F4A7C15ull ^ (uint64_t)(uint32_t)b * 0xC2B2AE3D27D4EB4Full ^ (uint64_t)(uint32_t)k * 0x165667B19E3779F9ull;
    h = (h ^ h >> 30) * 0xBF58476D1CE4E5B9ull; h = (h ^ h >> 27) * 0x94D049BB133111EBull;
    return (uint32_t)(h ^ h >> 31);
}
static float dicef(int a, int b, int k) { return (dice(a, b, k) & 0xFFFFFF) / 16777216.f; }
static int floorDiv(int a, int b) { return a >= 0 ? a / b : -((-a + b - 1) / b); }

static bool darkCorner(int i, int j) {             // canto (i, j) do mundo, em (i - .5, j - .5) quadrados
    static const int R = 8;
    if (abs(i) <= 2 && abs(j) <= 2 && i * i + j * j <= 5) return false;                      // o comeco e sempre claro
    int a = floorDiv(i, R), b = floorDiv(j, R);
    for (int y = b - 1; y <= b + 1; y++) for (int x = a - 1; x <= a + 1; x++) {
        float cx = x * R + 2 + 4 * dicef(x, y, 1), cy = y * R + 2 + 4 * dicef(x, y, 2), r = 1.5f + dicef(x, y, 3);
        if (!x && !y) { cx = 4.2f; cy = dice(0, 0, 4) & 1 ? 1.5f : 3.5f; r = 1.9f; }           // a primeira area sombria fica perto
        if ((i - cx) * (i - cx) + (j - cy) * (j - cy) < r * r) return true;
    }
    return false;
}
static float darkAt(float x, float y) {            // 0 = claro, 1 = sombrio
    float u = x / CH + .5f, v = y / CH + .5f;
    int i = (int)floorf(u), j = (int)floorf(v);
    u -= i; v -= j;
    float a = darkCorner(i, j), b = darkCorner(i + 1, j), c = darkCorner(i, j + 1), d = darkCorner(i + 1, j + 1);
    return (a * (1 - u) + b * u) * (1 - v) + (c * (1 - u) + d * u) * v;
}
static const Def *defOf(const MapData &m, int i) { return &m.defs[i]; }

static const Scene *sceneAt(const MapData &m, int cx, int cy, bool dark) {
    int sum = 0;
    for (auto &q : m.scenes) if (q.dark == dark) sum += q.weight;
    int r = dice(cx, cy, 10) % std::max(1, sum);
    for (auto &q : m.scenes) if (q.dark == dark && (r -= q.weight) < 0) return &q;
    return nullptr;
}
static Chunk makeChunk(const MapData &m, int cx, int cy) {
    Chunk c;
    int k = darkCorner(cx, cy + 1) | darkCorner(cx + 1, cy + 1) << 1 | darkCorner(cx, cy) << 2 | darkCorner(cx + 1, cy) << 3;
    float ox = cx * CH, oy = cy * CH;
    const Scene *s = nullptr;
    if (k && k < 15) c.floor = k - 1;
    else if (!cx && !cy) s = &m.start;
    else {
        s = sceneAt(m, cx, cy, k == 15);
        // vizinhos iguais ficam repetidos: um deles vira campo aberto
        if (s && !s->puts.empty() && (s == sceneAt(m, cx - 1, cy, k == 15) || s == sceneAt(m, cx, cy - 1, k == 15) || s == sceneAt(m, cx - 1, cy - 1, k == 15) || s == sceneAt(m, cx + 1, cy - 1, k == 15)))
            for (auto &q : m.scenes) if (q.dark == (k == 15) && q.puts.empty()) { s = &q; break; }
    }
    if (s) {
        c.floor = s->floor;
        static const float keep[] = {1, .5f, .3f, .75f};                   // nem toda cena tem bau: um a cada 15 ou 20 segundos de caminhada
        int n = 200;
        for (auto &p : s->puts) { int u = m.defs[p.def].use; n++; if (s == &m.start || u < U_CHEST || u > U_DARK || dicef(cx, cy, n) < keep[u]) c.items.push_back({p.def, ox + p.x, oy + p.y}); }
    }
    // o que cresce solto: uma casa de 4 unidades por vez, longe do que ja esta la
    for (int j = 0; j < 4; j++) for (int i = 0; i < 4; i++) {
        int n = 20 + (j * 4 + i) * 5;
        float x = ox - CH / 2 + 4 * i + .7f + 2.6f * dicef(cx, cy, n), y = oy - CH / 2 + 4 * j + .4f + 2.6f * dicef(cx, cy, n + 1), d = darkAt(x, y);
        if (d > .36f && d < .6f) continue;         // a divisa fica livre
        const Loose &o = m.loose[d >= .6f];
        if (dicef(cx, cy, n + 2) >= o.chance) continue;
        int r = dice(cx, cy, n + 3) % o.sum, def = 0;
        for (auto &q : o.pick) if ((r -= q.second) < 0) { def = q.first; break; }
        const Def &t = *defOf(m, def);
        bool ok = true;
        for (auto &a : m.lakes) if (a.floor == c.floor) ok &= hypotf((x - ox - a.x) / (a.rx + t.w / 2), (y - oy - a.y) / (a.ry + .5f)) > 1;
        for (auto &q : c.items) { const Def &e = *defOf(m, q.def); ok &= fabsf(q.x - x) > (e.w + t.w) * .5f + .3f || y > q.y + e.h + .1f || q.y > y + t.h + .1f || (fabsf(q.y - y) > 1.7f && !e.use && !t.use && e.h < 3.2f); }
        if (s && !s->puts.empty() && fabsf(x - ox) < 5 && fabsf(y - oy) < 5) ok = false;       // o meio das cenas fica como foi pensado
        if (!cx && !cy && hypotf(x, y) < 5) ok = false;
        if (ok) c.items.push_back({def, x, y});
    }
    return c;
}

// ---------------- objetos na tela
struct Spr { uintptr_t go, tr, sr; bool on; int order; float col[4]; uintptr_t img; };
static std::vector<Spr> gSpr;                      // reaproveitados: nada e criado depois que o mapa enche
static std::vector<int> gSprFree;
struct Prop { int def; float x, y; int spr, shade, glow, fx; bool front; int shown; };
struct Room { int cx, cy, floor; std::vector<Prop> props; size_t next; Chunk plan; };        // next: quantas coisas ja apareceram
struct Mote { int spr; float x, y, vx, vy, t; int kind; };                 // kind: 0 = claro, 1 = sombrio
struct Spark { int spr; float x, y, vx, vy, t; };
static struct World {
    int id = 0;                                    // mapa ligado agora
    float ox = 0, oy = 0;                          // onde a partida comecou
    int layer = 0, order = -50, sortLayer = 0;     // camada do chao do jogo
    bool known = false, sorted = false;
    std::vector<Room> rooms;
    std::map<std::pair<int, int>, Chunk> plans;
    std::set<std::pair<int, int>> used;            // (quadrado, coisa): baus abertos, santuarios usados
    std::vector<uintptr_t> hidden;                 // cenario do jogo, escondido enquanto o mapa esta ligado
    std::vector<uintptr_t> walls;                  // paredes do cenario escondido, desligadas para ninguem bater no que nao ve
    std::vector<Mote> motes;
    std::vector<Spark> sparks;
    std::vector<int> mist;
    int veil = -1, edge = -1, arrow = -1;
    float dark = 0, fireUp = 0, stand = 0;
    float goalX = 0, goalY = 0; bool goal = false;
    int zone = -1;
    float lastX = 0, lastY = 0, stuckX = 0, stuckY = 0, pace = 4, tryIn = 0; bool walked = false, foe = false;       // heroi preso em algo que nao aparece
    uintptr_t eye = 0; float eyeK = 0;             // circulo de visao do jogo e o tamanho que ele deve ter
    int64_t last = 0, look = 0;
    float px = 0, py = 0; bool moved = false;
    struct Buff { int stat; float v, left; };
    std::vector<Buff> buffs;
} gW;
static MapData gMap;                               // so um mapa fica carregado
static int gMapLoaded = 0;
static uintptr_t gSprMold;
static std::u16string gMapNote;                    // o que foi encontrado na fase: aparece na aba Mapas
static int gBannerN;

static void banner(const std::u16string &s) {
    std::lock_guard<std::mutex> l(gMx);
    gList[7] = num(++gBannerN) + u"\t" + s;
}
static void publishMaps(const std::string &dir) {  // chamado pelo menu, junto com os pacotes
    std::u16string s = u"0\t0\t0\t0\tMapa do jogo\tA fase normal, sem mudanças.\t-\n";
    for (int i = 1; i < MAPS; i++) { MapData m; if (readMap(dir + "/mapa-" + kMaps[i], m)) s += num(i) + u"\t0\t0\t0\t" + m.name + u"\t" + m.text + u"\t" + wide(kMaps[i]) + u"\n"; }
    { std::lock_guard<std::mutex> l(gMx); gMapDir = dir; gList[6] = s; }
    gVersion++;
}

static Obj artOf(MapData &m, int def, int frame) {
    Def &d = m.defs[def];
    uintptr_t &s = d.spr[frame % d.spr.size()];
    const Cut &c = d.cut[frame % d.cut.size()];
    if (!s && m.artTex && c.x + c.w <= m.artW && c.y + c.h <= m.artH) if (Obj x = makeSprite(il2cpp_gchandle_get_target(m.artTex), c.x, m.artH - c.y - c.h, c.w, c.h, ART)) s = il2cpp_gchandle_new(x, false);
    return s ? il2cpp_gchandle_get_target(s) : nullptr;
}
static Obj floorOf(MapData &m, int i) {
    uintptr_t &s = m.floor[i];
    const int L = (int)(CH * FLOOR);
    if (!s && m.floorTex && (i % 8 + 1) * L <= m.floorW && (i / 8 + 1) * L <= m.floorH) if (Obj x = makeSprite(il2cpp_gchandle_get_target(m.floorTex), i % 8 * L, m.floorH - (i / 8 + 1) * L, L, L, FLOOR)) s = il2cpp_gchandle_new(x, false);
    return s ? il2cpp_gchandle_get_target(s) : nullptr;
}
static void dropArt(MapData &m) {                  // devolve a memoria das imagens do mapa anterior
    auto kill = [](uintptr_t &h) { if (!h) return; if (Obj o = il2cpp_gchandle_get_target(h)) callO(mUObject_DestroyImmediate1, nullptr, o); il2cpp_gchandle_free(h); h = 0; };
    for (auto &d : m.defs) for (auto &s : d.spr) kill(s);
    for (auto &s : m.floor) kill(s);
    kill(m.floorTex); kill(m.artTex);
}

static Obj newSpriteObject() {
    static Method *ctor = findMethod(kGameObject, ".ctor", 1, "String"), *add = findMethod(kGameObject, "AddComponent", 1, "Type");
    auto copy = [](uintptr_t h) { Obj m = h ? il2cpp_gchandle_get_target(h) : nullptr; void *a[] = {m}; return m ? call(mUObject_Instantiate1, nullptr, a) : nullptr; };
    if (Obj c = copy(gSprMold)) return c;
    if (ctor && add) {
        Obj go = il2cpp_object_new(kGameObject);
        callO(ctor, go, il2cpp_string_new("ModLeveMapa"));
        void *a[] = {typeOf(kSpriteRenderer)};
        if (call(add, go, a)) return go;
        setActive(go, false);
    }
    Obj c = copy(gFxMold);                         // jogo sem AddComponent: usa o clarao de tiro como molde
    if (c) callO(mUObject_set_name1, c, il2cpp_string_new("ModLeveMapa"));
    return c;
}
static void paint(Spr &s, float r, float g, float b, float a) {
    if (s.col[0] == r && s.col[1] == g && s.col[2] == b && s.col[3] == a) return;
    V4 c{r, g, b, a};
    void *v[] = {&c};
    call(mSpriteRenderer_set_color1, il2cpp_gchandle_get_target(s.sr), v);
    s.col[0] = r; s.col[1] = g; s.col[2] = b; s.col[3] = a;
}
static void setOrder(Spr &s, int order) { if (s.order != order) { s.order = order; callI(mRenderer_set_sortingOrder1, il2cpp_gchandle_get_target(s.sr), order); } }
static void setImage(Spr &s, Obj img) { callO(mSpriteRenderer_set_sprite1, il2cpp_gchandle_get_target(s.sr), img); }
static void moveSpr(Spr &s, float x, float y, float z) { V3 p{gW.ox + x, gW.oy + y, z}; void *a[] = {&p}; call(mTransform_set_position1, il2cpp_gchandle_get_target(s.tr), a); }
static void sizeSpr(Spr &s, float x, float y) { float v[3] = {x, y, 1}; void *a[] = {v}; call(mTransform_set_localScale1, il2cpp_gchandle_get_target(s.tr), a); }

// ordens abaixo do chao do jogo, de baixo para cima
enum { L_FLOOR = -5, L_SHADE, L_PROP, L_VEIL, L_GLOW, L_AIR, L_FRONT = 100 };
static int layerOf(int l) { return l == L_FRONT ? 10 : gW.order + l; }

static int show(Obj img, float x, float y, float z, int layer, float size = 1, float alpha = 1) {
    if (!img) return -1;
    int i;
    if (!gSprFree.empty()) { i = gSprFree.back(); gSprFree.pop_back(); }
    else {
        if (gSpr.size() >= 420) return -1;
        Obj go = newSpriteObject();
        auto r = go ? parts(go, kSpriteRenderer) : std::vector<Obj>();
        if (r.empty()) return -1;
        static Method *setSort = findMethod(kRenderer, "set_sortingLayerID", 1, "Int32");
        callI(mGameObject_set_layer1, go, gW.layer);
        if (gW.sorted) callI(setSort, r[0], gW.sortLayer);
        gSpr.push_back({il2cpp_gchandle_new(go, false), il2cpp_gchandle_new(call(mGameObject_get_transform0, go), false), il2cpp_gchandle_new(r[0], false), false, 1 << 20, {-1, -1, -1, -1}, 0});
        i = (int)gSpr.size() - 1;
    }
    Spr &s = gSpr[i];
    setImage(s, img);
    setOrder(s, layerOf(layer));
    paint(s, 1, 1, 1, alpha);
    sizeSpr(s, size, size);
    moveSpr(s, x, y, z);
    if (!s.on) setActive(il2cpp_gchandle_get_target(s.go), true);
    s.on = true;
    return i;
}
static void hide(int &i) {
    if (i < 0) return;
    if (gSpr[i].on) setActive(il2cpp_gchandle_get_target(gSpr[i].go), false);
    gSpr[i].on = false;
    gSprFree.push_back(i);
    i = -1;
}
static void hideArrow(int &i) {                    // a seta gira: volta reta antes de o objeto virar outra coisa
    V4 q = spin(0);
    void *a[] = {&q};
    if (i >= 0) call(mTransform_set_rotation1, il2cpp_gchandle_get_target(gSpr[i].tr), a);
    hide(i);
}
static float depth(float y) { return clampf((y - gW.py) * .01f, -2, 2); }     // quem esta mais em cima fica atras

// ---------------- cenario do jogo: descobre a camada do chao e esconde o que o mapa novo substitui
static void findScenery() {
    static Method *bounds = findMethod(kRenderer, "get_bounds", 0, ""), *getOrder = findMethod(kRenderer, "get_sortingOrder", 0, ""), *getSort = findMethod(kRenderer, "get_sortingLayerID", 0, ""),
        *getLayer = findMethod(kGameObject, "get_layer", 0, ""), *enabled = findMethod(kRenderer, "get_enabled", 0, "");
    static Klass kSort = nullptr;
    static Method *rank = nullptr;
    if (!kSort) if (void *i = image(UC)) if ((kSort = il2cpp_class_from_name(i, "UnityEngine", "SortingLayer"))) rank = findMethod(kSort, "GetLayerValueFromID", 1, "Int32");
    struct Box { V3 mid, half; };
    struct Seen { Obj r, go; int sort, order, rank; Box b; };
    std::vector<Seen> all;
    void *a[] = {typeOf(kRenderer)};
    for (Obj r : arr(call(mUObject_FindObjectsOfType1, nullptr, a))) {
        if (enabled && !callV<uint8_t>(enabled, r, 1)) continue;
        Obj go = call(mComponent_get_gameObject0, r);
        if (!go || asset(go).rfind("ModLeve", 0) == 0) continue;
        Seen s{r, go, getSort ? callV<int32_t>(getSort, r, 0) : 0, getOrder ? callV<int32_t>(getOrder, r, 0) : 0, 0, bounds ? callV<Box>(bounds, r, Box{}) : Box{}};
        if (rank) { void *v[] = {&s.sort}; s.rank = callV<int32_t>(rank, nullptr, 0, v); }
        all.push_back(s);
    }
    auto big = [](const Seen &s) { return s.b.half.x >= 3 && s.b.half.y >= 3; };
    auto ground = [](const std::string &n) { for (const char *w : {"round", "Floor", "floor", "Tile", "tile", "Grass", "grass", "Map", "Back", "BG"}) if (n.find(w) != std::string::npos) return true; return false; };
    for (auto &s : all) if (big(s) && il2cpp_object_get_class(s.r) == kSpriteRenderer) {        // circulos que abrem a neblina nao sao cenario
        Obj i = call(mSpriteRenderer_get_sprite0, s.r), top = call(mTransform_get_root0, call(mGameObject_get_transform0, s.go));
        if ((i && asset(i) == "T_Circle") || (top && !parts(call(mComponent_get_gameObject0, top), kPlayerController).empty())) s.b = Box{};
    }
    const Seen *g = nullptr;
    for (auto &s : all) if (bounds ? big(s) : ground(asset(s.go))) if (!g || s.rank < g->rank || (s.rank == g->rank && s.order < g->order)) g = &s;
    if (!gW.known) {
        int low = 0;
        for (auto &s : all) low = std::min(low, s.order);
        if (g) { gW.order = g->order; gW.sortLayer = g->sort; gW.sorted = getSort && getOrder; gW.layer = getLayer ? callV<int32_t>(getLayer, g->go, 0) : 0; }
        else gW.order = low;
        gW.known = true;
        std::u16string t = u"Versão " + num(MOD_VERSION) + u". Desenhos na fase: " + num(all.size()) + u". Chão: " + (g ? wide(asset(g->go)) + u" (camada " + num(g->rank) + u", ordem " + num(g->order) + u")" : u"não achei") + u".";
        std::set<std::string> names;               // os de tras primeiro: e o que interessa se algo sair errado
        std::sort(all.begin(), all.end(), [](const Seen &p, const Seen &q) { return p.rank != q.rank ? p.rank < q.rank : p.order < q.order; });
        for (auto &s : all) if (names.size() < 14 && names.insert(asset(s.go)).second) t += u" " + wide(asset(s.go)) + u"[" + num(s.rank) + u"/" + num(s.order) + u"]";
        std::lock_guard<std::mutex> l(gMx);
        gMapNote = t;
        gVersion++;
        g = nullptr;                               // a lista foi reordenada
        for (auto &s : all) if (s.order == gW.order && s.sort == gW.sortLayer && (bounds ? big(s) : ground(asset(s.go)))) { g = &s; break; }
    }
    if (!g) return;
    // esconde o chao e o que e enfeite da mesma peca de cenario; nunca algo com vida
    Obj root = call(mTransform_get_root0, call(mGameObject_get_transform0, g->go)), rootGo = root ? call(mComponent_get_gameObject0, root) : nullptr;
    bool scenery = rootGo && parts(rootGo, kHealth).empty() && parts(rootGo, kPlayerController).empty();
    auto off = [&](Obj r) { uint8_t no = 0; void *v[] = {&no}; call(mRenderer_set_enabled1, r, v); gW.hidden.push_back(il2cpp_gchandle_new_weakref(r, false)); };
    int rk = g->rank, od = g->order;
    for (auto &s : all) if ((s.rank == rk && s.order == od && (bounds ? big(s) : ground(asset(s.go)))) || (scenery && call(mTransform_get_root0, call(mGameObject_get_transform0, s.go)) == root)) off(s.r);
}

static void wallNote(const std::u16string &s) {
    std::lock_guard<std::mutex> l(gMx);
    if (gMapNote.size() < 1200) gMapNote += s;
    gVersion++;
}
// As paredes da fase original continuam no lugar mesmo sem desenho. So sai o que e cenario puro: parado, solido, sem vida e sem script.
static void openWalls() {
    static Klass kCol = nullptr, kBody = nullptr, kScript = nullptr;
    static Method *trigger = nullptr, *body = nullptr, *type = nullptr, *enabled = nullptr, *comps = nullptr;
    static bool looked = false;
    if (!looked) {
        looked = true;
        if (void *i = image(UP)) { kCol = il2cpp_class_from_name(i, "UnityEngine", "Collider2D"); kBody = il2cpp_class_from_name(i, "UnityEngine", "Rigidbody2D"); }
        if (void *i = image(UC)) { kScript = il2cpp_class_from_name(i, "UnityEngine", "MonoBehaviour"); if (Klass b = il2cpp_class_from_name(i, "UnityEngine", "Behaviour")) enabled = findMethod(b, "get_enabled", 0, ""); }
        if (kCol) { trigger = findMethod(kCol, "get_isTrigger", 0, ""); body = findMethod(kCol, "get_attachedRigidbody", 0, ""); }
        if (kBody) type = findMethod(kBody, "get_bodyType", 0, "");
        comps = findMethod(kGameObject, "GetComponents", 1, "Type");
    }
    if (!kCol || !kScript || !trigger || !body || !enabled || !comps) {
        static bool told = false;
        if (!told) { told = true; wallNote(u" (busca de paredes incompleta)"); }
        return;                                    // unstick() ainda abre as que o heroi encontrar
    }
    auto scripted = [&](Obj go) { void *a[] = {typeOf(kScript)}; return !arr(call(comps, go, a)).empty(); };
    std::set<std::string> names;
    void *a[] = {typeOf(kCol)};
    for (Obj c : arr(call(mUObject_FindObjectsOfType1, nullptr, a))) {
        if (callV<uint8_t>(trigger, c, 1) || !callV<uint8_t>(enabled, c, 0)) continue;
        Obj b = call(body, c);
        if (b && (!type || callV<int32_t>(type, b, 0) != 2)) continue;    // 2 = corpo parado
        Obj go = call(mComponent_get_gameObject0, c), tr = go ? call(mGameObject_get_transform0, go) : nullptr;
        if (!tr || scripted(go) || !parts(go, kHealth).empty()) continue;
        Obj up = call(mTransform_get_parent0, tr), root = call(mTransform_get_root0, tr);
        if (up && up != root && scripted(call(mComponent_get_gameObject0, up))) continue;
        Obj top = root ? call(mComponent_get_gameObject0, root) : nullptr;
        if (top && (!parts(top, kPlayerController).empty() || (root == up && !parts(top, kHealth).empty()))) continue;
        enable(c, false);
        gW.walls.push_back(il2cpp_gchandle_new_weakref(c, false));
        names.insert(asset(go));
    }
    if (names.empty()) return;
    std::u16string t = u" Paredes abertas: " + num(gW.walls.size());
    int n = 0;
    for (auto &q : names) if (n++ < 8) t += u" " + wide(q);
    wallNote(t);
}

// O heroi quer andar e nao sai do lugar: tem algo que nao aparece na frente dele. Abre o que for, e se nao achar nada, passa por cima.
static void unstick(Obj player, Obj health, float dt) {
    V3 want = get<V3>(player, fPlayerController_moveVec);
    Obj tr = call(mComponent_get_transform0, player);
    V3 at = posOf(tr);
    float dx = at.x - gW.lastX, dy = at.y - gW.lastY, len = hypotf(want.x, want.y);
    bool first = !gW.walked;
    gW.lastX = at.x; gW.lastY = at.y; gW.walked = true;
    if (first || dt <= 0 || len < .2f || hypotf(dx, dy) > 1 || callV<int32_t>(mHealth_get_HP0, health, 1) <= 0) { gW.stuckX = gW.stuckY = 0; return; }
    float ux = want.x / len, uy = want.y / len;
    auto axis = [&](float u, float d, float &t) { if (fabsf(u) < .3f || d * u > .1f * fabsf(u) * dt) t = 0; else t += dt; return t > .2f; };       // cada lado por si: escorregar na parede tambem conta
    bool bx = axis(ux, dx, gW.stuckX), by = axis(uy, dy, gW.stuckY);
    if (!bx && !by) { float v = hypotf(dx, dy) / dt; if (v > 1 && v < 12) gW.pace += (v - gW.pace) * .05f; return; }
    static Klass kCol = nullptr;
    static Method *trigger = nullptr;
    if (!kCol) if (void *i = image(UP)) if ((kCol = il2cpp_class_from_name(i, "UnityEngine", "Collider2D"))) trigger = findMethod(kCol, "get_isTrigger", 0, "");
    if ((gW.tryIn -= dt) <= 0) {
        gW.tryIn = .1f;
        gW.foe = false;                            // inimigo na frente nao e parede: so passa por cima depois de 1 segundo
        float c[2] = {at.x + ux * .4f, at.y + uy * .4f}, rad = 1.1f;
        int mask = -1;
        void *a[] = {c, &rad, &mask};
        std::set<std::string> names;
        for (Obj q : arr(call(mPhysics2D_OverlapCircleAll3, nullptr, a), 60)) {
            if (trigger && callV<uint8_t>(trigger, q, 1)) continue;
            Obj go = call(mComponent_get_gameObject0, q), t = go ? call(mGameObject_get_transform0, go) : nullptr;
            if (!t || asset(go).rfind("ModLeve", 0) == 0) continue;
            Obj root = call(mTransform_get_root0, t), up = call(mTransform_get_parent0, t), top = root ? call(mComponent_get_gameObject0, root) : nullptr;
            if (top && !parts(top, kPlayerController).empty()) continue;
            if (!parts(go, kHealth).empty() || (up && !parts(call(mComponent_get_gameObject0, up), kHealth).empty() && up != root)) { gW.foe = true; continue; }
            if (!parts(go, kProjectile).empty() || (!trigger && !parts(go, kSpriteRenderer).empty())) continue;    // sem saber se e solido, nao mexe no que aparece
            enable(q, false);
            gW.walls.push_back(il2cpp_gchandle_new_weakref(q, false));
            names.insert(asset(go));
        }
        if (!names.empty()) {
            std::u16string t = u" Travou em:";
            for (auto &n : names) t += u" " + wide(n);
            wallNote(t);
            gW.stuckX = gW.stuckY = 0;
            return;
        }
    }
    if (gW.foe && fmaxf(gW.stuckX, gW.stuckY) < 1) return;
    if (bx) at.x += (ux > 0 ? 1 : -1) * fabsf(ux) * gW.pace * dt;
    if (by) at.y += (uy > 0 ? 1 : -1) * fabsf(uy) * gW.pace * dt;
    void *a[] = {&at};
    call(mTransform_set_position1, tr, a);
    gW.lastX = at.x; gW.lastY = at.y;              // so conta como andar o que o jogo mover
}

// ---------------- camera
static void cameraBox(Obj player, float &x, float &y, float &hx, float &hy) {
    static Klass k = nullptr;
    static Method *cur = nullptr, *size = nullptr, *aspect = nullptr;
    if (!k) if (void *i = image(UC)) if ((k = il2cpp_class_from_name(i, "UnityEngine", "Camera"))) { cur = findMethod(k, "get_main", 0, ""); size = findMethod(k, "get_orthographicSize", 0, ""); aspect = findMethod(k, "get_aspect", 0, ""); }
    Obj cam = cur ? call(cur, nullptr) : nullptr;
    V3 p = posOf(call(mComponent_get_transform0, cam ? cam : player));
    x = p.x - gW.ox; y = p.y - gW.oy;
    hy = clampf(cam && size ? callV<float>(size, cam, 8) : 8, 3, 16);
    hx = hy * clampf(cam && aspect ? callV<float>(aspect, cam, 2.2f) : 2.2f, 1, 2.6f);
}

// ---------------- vida do mapa
static void clearRoom(Room &r) {
    hide(r.floor);
    for (auto &p : r.props) { hide(p.spr); hide(p.shade); hide(p.glow); hide(p.fx); }
    r.props.clear();
}
static void endBuffs() {
    Obj stats = gRun ? il2cpp_gchandle_get_target(gRun) : nullptr;
    for (auto &b : gW.buffs) { void *a[] = {&b.stat}; if (Obj m = stats ? call(mStatsHolder_get_Item1, stats, a) : nullptr) callF(mStatMod_AddMultiplierBonus1, m, -b.v); }
    gW.buffs.clear();
}
// O circulo de visao do jogo tem borda dura e fica feio num mapa claro: aqui ele cresce ate a borda sair da tela.
// Sao dois circulos, um dentro do outro: quem manda e o menor.
static void wideVision(bool on, float hx, float hy) {
    static Method *bounds = findMethod(kRenderer, "get_bounds", 0, ""), *getScale = findMethod(kTransform, "get_localScale", 0, "");
    Obj tr = gW.eye ? il2cpp_gchandle_get_target(gW.eye) : nullptr;
    if (!on || !tr || gFrame % 15 == 0) {
        int s = S_VISION;
        void *a[] = {&s}, *t[] = {il2cpp_string_new("PlayerVision")};
        Obj stats = gRun ? il2cpp_gchandle_get_target(gRun) : nullptr, mod = stats ? call(mStatsHolder_get_Item1, stats, a) : nullptr, go = call(mGameObject_FindGameObjectWithTag1, nullptr, t);
        if (!mod || !go) return;
        Obj now = call(mGameObject_get_transform0, go);
        if (now != tr) { if (gW.eye) il2cpp_gchandle_free(gW.eye); gW.eye = il2cpp_gchandle_new_weakref(now, false); tr = now; }
        float game = modify(mod, 1), k = getScale ? callV<V3>(getScale, tr, V3{}).x : 0, small = 1e9f;
        gW.eyeK = game;
        if (on) {
            if (bounds && k > .01f) for (Obj x : parts(go, kSpriteRenderer)) {
                struct Box { V3 mid, half; };
                Obj i = call(mSpriteRenderer_get_sprite0, x);
                float w = i && asset(i) == "T_Circle" ? callV<Box>(bounds, x, Box{}).half.x : 0;
                if (w > .1f) small = fminf(small, w / k);
            }
            gW.eyeK = game * 4.5f;                 // pelo print do jogo, 4 vezes ja passa dos cantos
            if (small < 1e8f) gW.eyeK = clampf(hypotf(hx, hy) * 1.25f / small, gW.eyeK, game * 9);
        }
    }
    if (getScale && fabsf(callV<V3>(getScale, tr, V3{}).x - gW.eyeK) < .03f * gW.eyeK) return;
    if (!getScale && gFrame % 15 && on) return;
    float v[3] = {gW.eyeK, gW.eyeK, gW.eyeK};
    void *b[] = {v};
    call(mTransform_set_localScale1, tr, b);
}
static void leaveMap() {                           // volta a fase normal no meio da partida
    if (!gW.id) return;
    endBuffs();
    wideVision(false, 0, 0);
    if (gW.eye) il2cpp_gchandle_free(gW.eye);
    for (auto &r : gW.rooms) clearRoom(r);
    for (auto &m : gW.motes) hide(m.spr);
    for (auto &s : gW.sparks) hide(s.spr);
    for (auto &m : gW.mist) hide(m);
    hide(gW.veil); hide(gW.edge); hideArrow(gW.arrow);
    uint8_t yes = 1;
    void *v[] = {&yes};
    for (auto h : gW.hidden) { if (Obj r = il2cpp_gchandle_get_target(h)) call(mRenderer_set_enabled1, r, v); il2cpp_gchandle_free(h); }
    for (auto h : gW.walls) { if (Obj c = il2cpp_gchandle_get_target(h)) enable(c, true); il2cpp_gchandle_free(h); }
    World w;
    w.known = gW.known; w.sorted = gW.sorted; w.layer = gW.layer; w.order = gW.order; w.sortLayer = gW.sortLayer;
    gW = w;
}
static void resetMap() {                           // partida nova: os objetos ja foram destruidos com a cena
    for (auto &s : gSpr) { il2cpp_gchandle_free(s.go); il2cpp_gchandle_free(s.tr); il2cpp_gchandle_free(s.sr); }
    for (auto h : gW.hidden) il2cpp_gchandle_free(h);
    for (auto h : gW.walls) il2cpp_gchandle_free(h);
    if (gW.eye) il2cpp_gchandle_free(gW.eye);
    gSpr.clear(); gSprFree.clear();
    if (gSprMold) il2cpp_gchandle_free(gSprMold);
    gSprMold = 0;
    gW = World();
}
static bool enterMap(int id, Obj player, Obj gunData) {
    if (gMapLoaded != id) {
        dropArt(gMap);
        gMapLoaded = 0;
        std::string dir;
        { std::lock_guard<std::mutex> l(gMx); dir = gMapDir; }
        if (dir.empty() || !readMap(dir + "/mapa-" + kMaps[id], gMap)) return false;
        Obj f = loadTexture(gMap.dir + "/chao.png", gMap.floorW, gMap.floorH);
        if (f) gMap.floorTex = il2cpp_gchandle_new(f, false);
        Obj c = f ? loadTexture(gMap.dir + "/coisas.png", gMap.artW, gMap.artH) : nullptr;
        if (c) gMap.artTex = il2cpp_gchandle_new(c, false);
        if (!f || !c) { dropArt(gMap); return false; }
        gMapLoaded = id;
    }
    findScenery();
    openWalls();
    if (!gFxMold && holder()) if (Obj model = get<Obj>(gunData, fGunData_model)) makeMold(model);
    if (!gSprMold) {
        Obj go = newSpriteObject();
        if (!go) return false;
        setActive(go, false);
        gSprMold = il2cpp_gchandle_new(go, false);
    }
    V3 p = posOf(call(mComponent_get_transform0, player));
    gW.id = id; gW.ox = p.x; gW.oy = p.y; gW.last = 0;
    gSeed = (uint64_t)nowMs() * 6364136223846793005ull + id;
    banner(gMap.name);
    LOG("mapa %s: ordem %d, camada %d", kMaps[id], gW.order, gW.layer);
    return true;
}
static const Chunk &planOf(int cx, int cy) {
    auto it = gW.plans.find({cx, cy});
    if (it == gW.plans.end()) {
        if (gW.plans.size() > 400) gW.plans.clear();
        it = gW.plans.emplace(std::make_pair(cx, cy), makeChunk(gMap, cx, cy)).first;
    }
    return it->second;
}
static std::pair<int, int> placeKey(int cx, int cy, size_t i) { return {cx * 4096 + cy, (int)i}; }

static void growRoom(Room &r) {                    // faz aparecer a proxima coisa do quadrado
    size_t i = r.next++;
    const Item &it = r.plan.items[i];
    const Def &d = gMap.defs[it.def];
    bool used = gW.used.count(placeKey(r.cx, r.cy, i));
    int frame = d.use >= U_CHEST && d.use <= U_DARK && used;
    static const char *kShade = "sombra";
    Prop p{it.def, it.x, it.y, -1, -1, -1, -1, false, frame};
    p.spr = show(artOf(gMap, it.def, frame), it.x, it.y + d.h / 2, depth(it.y), L_PROP);
    int sh = d.shadow ? gMap.find(kShade) : -1;
    if (sh >= 0) if ((p.shade = show(artOf(gMap, sh, 0), it.x, it.y + .06f, 0, L_SHADE)) >= 0) { float k = fmaxf(.5f, d.rx > 0 ? d.rx * 2.5f : d.w * .95f) / gMap.defs[sh].w; sizeSpr(gSpr[p.shade], k, fminf(k, 1.6f)); }
    int gl = d.glow ? gMap.find(d.glow == 1 ? "luz_quente" : "luz_area") : -1;
    if (gl >= 0) p.glow = show(artOf(gMap, gl, 0), it.x, it.y + d.h * .55f, 0, L_GLOW, d.use == U_FIRE ? 2.2f : .7f + d.w * .5f);
    int fx = d.use == U_FIRE ? gMap.find("fogo") : d.use && !used ? gMap.find("faisca") : -1;
    if (fx >= 0) p.fx = show(artOf(gMap, fx, 0), it.x, it.y + (d.use == U_FIRE ? d.h * .5f + .35f : d.h + .3f), 0, L_AIR, d.use == U_FIRE ? 1.4f : 1.5f);
    r.props.push_back(p);
}

static void burst(float x, float y, int n) {
    int k = gMap.find("faisca");
    if (k < 0) return;
    for (int i = 0; i < n && gW.sparks.size() < 40; i++) {
        float a = 6.2832f * i / n + (rand() % 100) * .004f, v = 2.2f + (rand() % 100) * .02f;
        int s = show(artOf(gMap, k, i), x, y, -1, L_AIR, 1.6f);
        if (s >= 0) gW.sparks.push_back({s, x, y, cosf(a) * v, sinf(a) * v * .7f + 1.6f, .7f});
    }
}
static void buff(int stat, float v, float secs) {
    Obj stats = gRun ? il2cpp_gchandle_get_target(gRun) : nullptr;
    for (auto &b : gW.buffs) if (b.stat == stat && b.v == v) { b.left = fmaxf(b.left, secs); return; }
    void *a[] = {&stat};
    Obj m = stats ? call(mStatsHolder_get_Item1, stats, a) : nullptr;
    if (!m) return;
    callF(mStatMod_AddMultiplierBonus1, m, v);
    gW.buffs.push_back({stat, v, secs});
}
static bool hurt(Obj health) { return callV<int32_t>(mHealth_get_HP0, health, 1) < callV<int32_t>(mHealth_get_maxHP0, health, 1); }
enum { S_WALK = 10, S_WALKFIRE = 11 };

static void reward(int use, Obj health) {
    if (use == U_CHEST) {
        int r = rand() % 10;
        if (r < 4 && hurt(health)) { callI(mHealth_Heal1, health, 1); banner(u"Baú: +1 de vida"); }
        else if (r < 6) { buff(S_DAMAGE, .4f, 15); banner(u"Baú: 40% mais dano por 15 s"); }
        else if (r < 8) { buff(S_FIRE, .35f, 15); banner(u"Baú: tiro 35% mais rápido por 15 s"); }
        else { buff(S_WALK, .3f, 15); buff(S_WALKFIRE, .3f, 15); banner(u"Baú: corrida 30% mais rápida por 15 s"); }
    } else if (use == U_GOLD) { gLevelUps++; banner(u"Baú dourado: +1 nível"); }
    else if (use == U_DARK) {                      // um upgrade sorteado entre os que ainda faltam
        std::vector<int> can;
        for (size_t i = 0; i < gPow.size(); i++) if (gPow[i].cat == CAT_TREE && !gPow[i].count) can.push_back((int)i);
        if (can.empty()) { gLevelUps++; banner(u"Baú sombrio: +1 nível"); return; }
        int i = can[rand() % can.size()];
        gApply.push_back(i);
        banner(u"Baú sombrio: " + gPow[i].name);
    } else if (use == U_SHRINE) { buff(S_DAMAGE, .3f, 25); buff(S_FIRE, .2f, 25); banner(u"Bênção do santuário: mais dano e tiro mais rápido por 25 s"); }
    else if (use == U_WELL) { callI(mHealth_Heal1, health, 1); banner(u"Água fresca: +1 de vida"); }
}

// o jogador encostou em alguma coisa?
static void touch(Room &r, Prop &p, size_t i, Obj health, float x, float y, float dt, bool &standing) {
    const Def &d = gMap.defs[p.def];
    float dx = x - p.x, dy = y - p.y;
    if (d.use == U_FIRE) { if (dx * dx + dy * dy < 9) { if (gW.fireUp <= 0) { buff(S_WALK, .2f, 40); buff(S_WALKFIRE, .2f, 40); banner(u"Fogueira: você anda 20% mais rápido por 40 s"); gW.fireUp = 40; } } return; }
    auto key = placeKey(r.cx, r.cy, i);
    if (gW.used.count(key)) return;
    bool chest = d.use <= U_DARK;
    float reach = chest ? 1.15f : d.rx > 0 ? d.rx + 1 : 1.3f;
    if (dx * dx + (dy - .2f) * (dy - .2f) > reach * reach) return;
    if (d.use == U_WELL && !hurt(health)) return;                         // guarda a agua para quando precisar
    if (d.use == U_SHRINE) { standing = true; if ((gW.stand += dt) < 1.5f) { if (gFrame % 12 == 0) burst(p.x, p.y + .3f, 2); return; } gW.stand = 0; }
    gW.used.insert(key);
    if (chest) { p.shown = 1; if (p.spr >= 0) if (Obj s = artOf(gMap, p.def, 1)) { setImage(gSpr[p.spr], s); moveSpr(gSpr[p.spr], p.x, p.y + gMap.defs[p.def].cut.back().h / ART / 2, depth(p.y)); } }
    hide(p.fx);
    burst(p.x, p.y + d.h * .6f, chest ? 12 : 16);
    reward(d.use, health);
    gW.look = 0;                                   // a seta procura o proximo
}

static void seekChest() {
    int cx = (int)roundf(gW.px / CH), cy = (int)roundf(gW.py / CH);
    float best = 1e9f;
    gW.goal = false;
    for (int j = cy - 3; j <= cy + 3; j++) for (int i = cx - 3; i <= cx + 3; i++) {
        const Chunk &c = planOf(i, j);
        for (size_t k = 0; k < c.items.size(); k++) {
            int u = gMap.defs[c.items[k].def].use;
            if (u < U_CHEST || u > U_DARK || gW.used.count(placeKey(i, j, k))) continue;
            float d = hypotf(c.items[k].x - gW.px, c.items[k].y - gW.py);
            if (d < best) { best = d; gW.goal = true; gW.goalX = c.items[k].x; gW.goalY = c.items[k].y + .4f; }
        }
    }
}

static void runMap(Obj player, Obj health, Obj gunData, bool paused) {
    int want = gMapWant;
    static int failed = 0;                         // mapa que nao abriu: nao fica tentando
    if (want != failed) failed = 0;
    if (want != gW.id && gFrame > 40) {
        leaveMap();
        if (want && want != failed && !enterMap(want, player, gunData)) { failed = want; banner(u"Não consegui abrir o mapa. Ficou o do jogo."); LOG("mapa %d nao abriu", want); }
    }
    if (!gW.id || paused) { gW.last = 0; return; }
    int64_t now = nowMs();
    float clock = (now % 3600000) / 1000.f;
    float dt = gW.last ? clampf((now - gW.last) / 1000.f, 0, .05f) : 0, scale = callV<float>(mTime_get_timeScale0, nullptr, 1);
    gW.last = now;
    if (gFrame == 200 || gFrame == 500 || gFrame % 900 == 0) { findScenery(); openWalls(); }        // pedacos de cenario que o jogo criou depois

    if (scale > .01f) unstick(player, health, dt * scale);
    V3 at = posOf(call(mComponent_get_transform0, player));
    float x = at.x - gW.ox, y = at.y - gW.oy - .45f;                       // y: nos pes
    gW.px = x; gW.py = y;
    float cx, cy, hx, hy;
    cameraBox(player, cx, cy, hx, hy);
    wideVision(true, hx, hy);                                              // sempre: o jogo refaz o tamanho ao pegar upgrade

    // quadrados perto da camera; por baixo a folga e maior, por causa das coisas altas
    auto inside = [&](int i, int j, float pad) { return fabsf(i * CH - cx) < hx + CH / 2 + pad && j * CH - cy < hy + CH / 2 + pad && cy - j * CH < hy + CH / 2 + pad + 5; };
    for (size_t i = 0; i < gW.rooms.size();) if (!inside(gW.rooms[i].cx, gW.rooms[i].cy, 5)) { clearRoom(gW.rooms[i]); std::swap(gW.rooms[i], gW.rooms.back()); gW.rooms.pop_back(); } else i++;
    int i0 = (int)floorf((cx - hx) / CH) - 1, i1 = (int)ceilf((cx + hx) / CH) + 1, j0 = (int)floorf((cy - hy) / CH) - 2, j1 = (int)ceilf((cy + hy) / CH) + 1;
    for (int j = j0; j <= j1; j++) for (int i = i0; i <= i1; i++) {
        if (!inside(i, j, 2) || std::any_of(gW.rooms.begin(), gW.rooms.end(), [&](const Room &r) { return r.cx == i && r.cy == j; })) continue;
        Room r{i, j, -1, {}, 0, planOf(i, j)};
        r.floor = show(floorOf(gMap, r.plan.floor), i * CH, j * CH, 3, L_FLOOR, 1.002f);      // um fio maior: sem risco entre dois quadrados
        gW.rooms.push_back(r);
    }
    int budget = gW.moved ? 8 : 400;               // no comeco aparece tudo; depois, um pouco por quadro
    gW.moved = true;
    for (auto &r : gW.rooms) while (budget > 0 && r.next < r.plan.items.size()) { growRoom(r); budget--; }

    // tocar, piscar e ficar na frente do heroi
    bool standing = false;
    for (auto &r : gW.rooms) for (size_t i = 0; i < r.props.size(); i++) {
        Prop &p = r.props[i];
        const Def &d = gMap.defs[p.def];
        float dx = fabsf(p.x - x), dy = y - p.y;
        if (d.use && dx < 5 && fabsf(dy) < 5) touch(r, p, i, health, x, y, dt * scale, standing);
        if (p.spr >= 0 && d.h > 1.1f && gFrame % 3 == 0) {
            bool front = dx < d.w / 2 + .1f && dy > .05f && dy < d.h - .1f;
            if (front != p.front) { p.front = front; setOrder(gSpr[p.spr], layerOf(front ? L_FRONT : L_PROP)); paint(gSpr[p.spr], 1, 1, 1, front ? .55f : 1); }
        }
        if (p.fx >= 0 && gFrame % 8 == (int)(i % 8) && dx < hx + 2) { int k = gMap.find(d.use == U_FIRE ? "fogo" : "faisca"); if (k >= 0) if (Obj s = artOf(gMap, k, (int)(now / 130 + i) % 3)) setImage(gSpr[p.fx], s); }
    }
    if (!standing) gW.stand = 0;
    for (size_t i = 0; i < gW.buffs.size();) {
        auto &b = gW.buffs[i];
        if ((b.left -= dt * scale) > 0) { i++; continue; }
        Obj stats = il2cpp_gchandle_get_target(gRun);
        void *a[] = {&b.stat};
        if (Obj m = call(mStatsHolder_get_Item1, stats, a)) callF(mStatMod_AddMultiplierBonus1, m, -b.v);
        gW.buffs.erase(gW.buffs.begin() + i);
    }

    // area sombria
    float d = darkAt(x, y);
    d = clampf((d - .35f) / .3f, 0, 1);
    gW.dark += clampf(d - gW.dark, -dt * 1.2f, dt * 1.2f);
    int zone = d > .7f ? 1 : d < .3f ? 0 : gW.zone;
    if (zone != gW.zone) { if (gW.zone >= 0 && zone >= 0) banner(zone ? gMap.dark : gMap.safe); gW.zone = zone; }
    if (gW.fireUp > 0) gW.fireUp -= dt * scale;
    if (gW.dark > .01f) {
        if (gW.veil < 0) if (int k = gMap.find("escuro"); k >= 0) { gW.veil = show(artOf(gMap, k, 0), cx, cy, 0, L_VEIL); if (gW.veil >= 0) sizeSpr(gSpr[gW.veil], (hx + 4) * 2 / gMap.defs[k].w, (hy + 4) * 2 / gMap.defs[k].h); }
        if (gW.veil >= 0) { moveSpr(gSpr[gW.veil], cx, cy, 0); paint(gSpr[gW.veil], gMap.veil[0], gMap.veil[1], gMap.veil[2], roundf(gMap.veil[3] * gW.dark * 32) / 32); }
        // cantos um pouco mais escuros, sem borda dura
        if (gW.edge < 0) if (int k = gMap.find("cantos"); k >= 0) { gW.edge = show(artOf(gMap, k, 0), cx, cy, 0, L_VEIL); if (gW.edge >= 0) sizeSpr(gSpr[gW.edge], (hx + .5f) * 2 / gMap.defs[k].w, (hy + .5f) * 2 / gMap.defs[k].h); }
        if (gW.edge >= 0) { moveSpr(gSpr[gW.edge], cx, cy, 0); paint(gSpr[gW.edge], gMap.veil[0], gMap.veil[1], gMap.veil[2], roundf(.55f * gW.dark * 32) / 32); }
        if (int k = gMap.find("nevoa"); k >= 0) for (int i = 0; i < 4; i++) {
            float w = hx * 2 + 12, nx = fmodf(i * w / 4 + clock * .35f * (1 + i % 2) + 1000 * w - cx, w), ny = cy + hy * (i * .5f - .75f) + sinf(clock * .4f + i * 2) * .6f;
            if ((int)gW.mist.size() <= i) gW.mist.push_back(-1);
            if (gW.mist[i] < 0) gW.mist[i] = show(artOf(gMap, k, 0), 0, 0, 0, L_AIR, 2);
            if (gW.mist[i] >= 0) { moveSpr(gSpr[gW.mist[i]], cx - w / 2 + nx, ny, 0); paint(gSpr[gW.mist[i]], 1, 1, 1, roundf(gW.dark * 16) / 16); }
        }
    } else { hide(gW.veil); hide(gW.edge); for (auto &m : gW.mist) hide(m); }

    // petalas, areia e vaga-lumes: um quarto deles muda a cada quadro
    static const int MOTES = 28;
    int part[2] = {gMap.find("p0"), gMap.find("p1")};
    while ((int)gW.motes.size() < MOTES && part[0] >= 0 && part[1] >= 0) gW.motes.push_back({-1, cx + hx * (rand() % 200 / 100.f - 1), cy + hy * (rand() % 200 / 100.f - 1), 0, 0, rand() % 628 / 100.f, -1});
    for (size_t i = gFrame % 2; i < gW.motes.size(); i += 2) {
        Mote &m = gW.motes[i];
        float t = dt * 2;
        bool out = fabsf(m.x - cx) > hx + 1 || fabsf(m.y - cy) > hy + 1;
        if (m.kind < 0 || out) {
            if (out) {                             // volta pelo outro lado
                m.x = m.x > cx + hx + 1 ? cx - hx - .9f : m.x < cx - hx - 1 ? cx + hx + .9f : m.x;
                m.y = m.y > cy + hy + 1 ? cy - hy - .9f : m.y < cy - hy - 1 ? cy + hy + .9f : m.y;
                if (fabsf(m.x - cx) > hx + 1 || fabsf(m.y - cy) > hy + 1) { m.x = cx + hx * (rand() % 200 / 100.f - 1); m.y = cy + hy * (rand() % 200 / 100.f - 1); }
            }
            int kind = darkAt(m.x, m.y) > .5f;
            if (kind != m.kind) { m.kind = kind; hide(m.spr); m.spr = show(artOf(gMap, part[kind], (int)i), m.x, m.y, 0, L_AIR, kind ? 1.5f : 1.8f); }
            m.vx = kind ? (rand() % 100 - 50) * .008f : .9f + rand() % 100 * .008f; m.vy = kind ? (rand() % 100 - 50) * .006f : -.35f - rand() % 100 * .005f;
        }
        m.t += t * (m.kind ? 2.2f : 1.6f);
        m.x += (m.vx + (m.kind ? .3f * cosf(m.t * .7f) : .5f * sinf(m.t))) * t; m.y += (m.vy + (m.kind ? .3f * sinf(m.t * .9f) : 0)) * t;
        if (m.spr < 0) continue;
        moveSpr(gSpr[m.spr], m.x, m.y, 0);
        if (m.kind) paint(gSpr[m.spr], 1, 1, 1, .25f * roundf(2 + 2 * sinf(m.t)));
    }
    for (size_t i = 0; i < gW.sparks.size();) {
        Spark &s = gW.sparks[i];
        if ((s.t -= dt) <= 0) { hide(s.spr); gW.sparks.erase(gW.sparks.begin() + i); continue; }
        s.vy -= 6 * dt; s.x += s.vx * dt; s.y += s.vy * dt;
        moveSpr(gSpr[s.spr], s.x, s.y, -1);
        paint(gSpr[s.spr], 1, 1, 1, s.t < .3f ? .5f : 1);
        i++;
    }

    // seta para o bau mais perto que esta fora da tela
    if (now - gW.look > 700) { gW.look = now; seekChest(); }
    bool far = gW.goal && (fabsf(gW.goalX - cx) > hx - .5f || fabsf(gW.goalY - cy) > hy - .5f);
    if (far && gW.arrow < 0) if (int k = gMap.find("seta"); k >= 0) { gW.arrow = show(artOf(gMap, k, 0), x, y, 0, L_FRONT, 1.5f, .85f); }
    if (!far) hideArrow(gW.arrow);
    if (gW.arrow >= 0) {
        float a = atan2f(gW.goalY - y, gW.goalX - x), r = 2.5f + .12f * sinf(clock * 6);
        Spr &s = gSpr[gW.arrow];
        V3 p{gW.ox + x + cosf(a) * r, gW.oy + y + .45f + sinf(a) * r, 0};
        place(il2cpp_gchandle_get_target(s.tr), p, spin(a));
    }
}
