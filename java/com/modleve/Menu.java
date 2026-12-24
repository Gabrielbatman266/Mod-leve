package com.modleve;

import android.app.Activity;
import android.app.AlertDialog;
import android.content.Context;
import android.content.DialogInterface;
import android.content.SharedPreferences;
import android.graphics.Typeface;
import android.graphics.drawable.ClipDrawable;
import android.graphics.drawable.Drawable;
import android.graphics.drawable.GradientDrawable;
import android.graphics.drawable.LayerDrawable;
import android.graphics.drawable.StateListDrawable;
import android.text.TextUtils;
import android.view.Gravity;
import android.view.MotionEvent;
import android.view.View;
import android.view.ViewGroup;
import android.widget.BaseAdapter;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ListView;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.TextView;

import java.io.ByteArrayOutputStream;
import java.io.File;
import java.io.FileOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.net.HttpURLConnection;
import java.net.URL;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Locale;
import java.util.Random;
import java.util.Set;

/** Menu flutuante do Mod Leve. Os numeros aqui sao os mesmos do main.cpp. */
public final class Menu extends FrameLayout {
    static native void set(int id, float v);
    static native void toggle(int id, boolean on);
    static native void act(int id, int arg);
    static native int version();
    static native String list(int which);
    static native String status();
    static native String missing();
    static native void hero(String cfg);
    static native void packs(String dir);
    static native byte[] bundle();
    static native int build();

    static final int HEAL = 1, KILL = 2, LEVEL = 3, FORWARD = 4, POWERUP = 5, ALL = 6, GUN = 7, FUSION = 8, FUSE = 9, PACK = 10, MAP = 11;
    static final int FREEZE = 3, MARK = 4;           // FREEZE nao fica salvo: toda partida comecaria com o relogio parado. MARK ja vem ligado
    static final int BG = 0xF2131019, RAIL = 0xFF1C1724, LINE = 0xFF3A3146, RED = 0xFFE5304B, CREAM = 0xFFF4E8D3, DIM = 0xFFA79DB3;

    static final float[] MUL = {.25f, .5f, .75f, 1, 1.25f, 1.5f, 2, 2.5f, 3, 4, 5, 7, 10, 15, 20};
    static final float[] SMALL = {.5f, .75f, 1, 1.25f, 1.5f, 1.75f, 2, 2.5f, 3, 4, 5};
    static final float[] DMG = {.5f, 1, 1.5f, 2, 3, 5, 10, 20, 50, 100};
    static final float[] SPREAD = {0, .25f, .5f, .75f, 1, 1.5f, 2, 3, 5};
    static final float[] GAME = {.25f, .5f, .75f, 1, 1.25f, 1.5f, 2, 3};
    static final float[] PLUS = {0, 1, 2, 3, 4, 5, 6, 8, 10, 15, 20};
    static final float[] AMMO = {0, 5, 10, 20, 30, 50, 100, 200};
    static final float[] HP = {0, 1, 2, 3, 4, 5, 6, 8, 10, 15, 20};

    static final class Item { int id, cat, count; boolean repeat; String name, desc, key; }
    static final class Slider { int id, normal; float[] vals; SeekBar bar; }
    static final class Switch { int id; boolean on; TextView box; }

    final float dp;
    final LinearLayout panel;
    static final String MARKS = "Contorno branco e cores nos inimigos";
    TextView marks;
    final TextView bubble, info;
    final FrameLayout page;
    final View[] pages = new View[7];
    final TextView[] tabs = new TextView[7];
    final List<Slider> sliders = new ArrayList<>();
    final List<Switch> switches = new ArrayList<>();
    final TextView[] chips = new TextView[4];
    final Items powerups = new Items(POWERUP), guns = new Items(-1);
    final TextView[] gunChips = new TextView[5];
    TextView mixText, mixGo;
    View mixBar;
    int gunCat = 0;
    Item mixA, mixB;
    LinearLayout creator;
    final Hero[] heroes = new Hero[3];
    int active = -1;
    String gunNow = "", gunNowName = "", heroRaw = "";
    SharedPreferences prefs;
    TextView empty, toast, mapNote;
    LinearLayout maps;
    TextView mapPill;                                // botao da tela inicial
    View chooser;                                    // escolha de mapa aberta, ou nulo
    int map;                                         // mapa escolhido; 0 = o do jogo
    String toastSeen = "";
    int cat = 0, seen = -1;
    boolean inRun, ready;                            // ready: menu montado; so entao mexer nos controles salva

    public static void start(final Activity a) {
        a.runOnUiThread(new Runnable() {
            @Override public void run() {
                Menu m = new Menu(a);
                a.addContentView(m, new ViewGroup.LayoutParams(-1, -1));
                m.pushHero();
                m.startPacks();
                m.checkUpdate();
            }
        });
    }

    Menu(Context c) {
        super(c);
        dp = getResources().getDisplayMetrics().density;
        prefs = c.getSharedPreferences("modleve", 0);
        for (int i = 0; i < 3; i++) heroes[i] = new Hero(i, prefs.getString("hero" + i, ""));
        active = prefs.getInt("active", -1);
        heroRaw = prefs.getString("heroes", "");

        bubble = text("MOD", 12, CREAM, true);
        bubble.setGravity(Gravity.CENTER);
        bubble.setBackground(box(0xE6131019, RED, 2));
        LayoutParams bp = new LayoutParams(px(46), px(46), Gravity.TOP | Gravity.LEFT);
        bp.leftMargin = px(12);
        bp.topMargin = px(140);                      // abaixo do contador de municao do jogo
        addView(bubble, bp);
        bubble.setContentDescription("Abrir Mod Leve");
        bubble.setOnTouchListener(new Drag());

        panel = new LinearLayout(c);
        panel.setOrientation(LinearLayout.VERTICAL);
        panel.setBackground(box(BG, LINE, 1));
        panel.setClickable(true);
        panel.setVisibility(GONE);

        LinearLayout head = row();
        head.setPadding(px(14), 0, 0, 0);
        TextView title = text("Mod Leve " + build(), 16, CREAM, true);
        head.addView(title);
        info = text("", 12, DIM, false);
        info.setMaxLines(1);
        info.setEllipsize(TextUtils.TruncateAt.END);
        info.setPadding(px(12), 0, px(8), 0);
        head.addView(info, new LinearLayout.LayoutParams(0, -2, 1));
        TextView close = text("Fechar", 13, CREAM, true);
        close.setGravity(Gravity.CENTER);
        close.setPadding(px(16), 0, px(16), 0);
        close.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { open(false); } });
        head.addView(close, new LinearLayout.LayoutParams(-2, px(44)));
        panel.addView(head, new LinearLayout.LayoutParams(-1, px(44)));
        panel.addView(line(), new LinearLayout.LayoutParams(-1, 1));

        LinearLayout body = new LinearLayout(c);
        LinearLayout rail = new LinearLayout(c);
        rail.setOrientation(LinearLayout.VERTICAL);
        rail.setBackgroundColor(RAIL);
        String[] names = {"Tiro", "Herói", "Criar herói", "Upgrades", "Armas", "Mapas", "Partida"};
        for (int i = 0; i < names.length; i++) {
            final int n = i;
            TextView t = tabs[i] = text(names[i], 13, DIM, true);
            t.setGravity(Gravity.CENTER_VERTICAL);
            t.setPadding(px(14), 0, px(6), 0);
            t.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { show(n); } });
            rail.addView(t, new LinearLayout.LayoutParams(-1, 0, 1));
        }
        body.addView(rail, new LinearLayout.LayoutParams(px(96), -1));
        page = new FrameLayout(c);
        body.addView(page, new LinearLayout.LayoutParams(0, -1, 1));
        panel.addView(body, new LinearLayout.LayoutParams(-1, 0, 1));
        addView(panel, new LayoutParams(-1, -1, Gravity.CENTER));

        pages[0] = shotPage();
        pages[1] = heroPage();
        pages[2] = creatorPage();
        pages[3] = upgradePage();
        pages[4] = gunPage();
        pages[5] = mapPage();
        pages[6] = runPage();
        for (View p : pages) page.addView(p, new LayoutParams(-1, -1));
        show(0);
        ready = true;

        toast = text("", 14, CREAM, true);
        toast.setGravity(Gravity.CENTER);
        toast.setPadding(px(16), px(7), px(16), px(7));
        toast.setBackground(box(0xD9131019, LINE, 1));
        toast.setVisibility(GONE);
        LayoutParams tp = new LayoutParams(-2, -2, Gravity.TOP | Gravity.CENTER_HORIZONTAL);
        tp.topMargin = px(64);                       // abaixo do relogio do jogo
        addView(toast, tp);
        mapPill = text("", 13, CREAM, true);
        mapPill.setGravity(Gravity.CENTER);
        mapPill.setPadding(px(16), 0, px(16), 0);
        mapPill.setBackground(box(0xE6131019, RED, 2));
        mapPill.setVisibility(GONE);
        mapPill.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { openChooser(); } });
        LayoutParams mp = new LayoutParams(-2, px(40), Gravity.TOP | Gravity.CENTER_HORIZONTAL);
        mp.topMargin = px(8);
        addView(mapPill, mp);
        act(MAP, map);
        toastPoll.run();
    }

    final Runnable toastHide = new Runnable() { @Override public void run() { toast.setVisibility(GONE); } };
    final Runnable toastPoll = new Runnable() {      // avisos do mapa: bau aberto, area nova
        @Override public void run() {
            String s = list(7);
            if (s.length() > 0 && !s.equals(toastSeen)) {
                toastSeen = s;
                toast.setText(s.substring(s.indexOf('\t') + 1));
                toast.setVisibility(VISIBLE);
                removeCallbacks(toastHide);
                postDelayed(toastHide, 3000);
            }
            drawMapPill();
            postDelayed(this, 350);
        }
    };

    // ------------------------------------------------------------ paginas
    View shotPage() {
        LinearLayout l = column();
        toggle(l, "Munição infinita", 1);
        toggle(l, "Matar com 1 tiro", 2);
        slider(l, "Velocidade do tiro", 0, MUL, 1);
        slider(l, "Dano", 3, DMG, 1);
        slider(l, "Projéteis por tiro", 6, PLUS, 0);
        slider(l, "Balas atravessam inimigos", 14, PLUS, 0);
        slider(l, "Balas ricocheteiam", 13, PLUS, 0);
        slider(l, "Tamanho das balas", 8, SMALL, 1);
        slider(l, "Rapidez das balas", 7, SMALL, 1);
        slider(l, "Espalhamento", 12, SPREAD, 1);
        slider(l, "Empurrão", 9, SMALL, 1);
        slider(l, "Rapidez da recarga", 1, MUL, 1);
        slider(l, "Munição no pente", 2, AMMO, 0);
        return scroll(l);
    }

    View heroPage() {
        LinearLayout l = column();
        toggle(l, "Invencível", 0);
        buttons(l, "Curar tudo", HEAL, 0);
        slider(l, "Vida máxima", 15, HP, 0);
        slider(l, "Velocidade de movimento", 10, SMALL, 1);
        slider(l, "Velocidade andando e atirando", 11, SMALL, 1);
        slider(l, "Alcance para pegar XP", 17, MUL, 1);
        slider(l, "Campo de visão", 18, SMALL, 1);
        slider(l, "Tamanho do herói", 16, SMALL, 1);
        slider(l, "Dano das invocações", 4, DMG, 1);
        slider(l, "Rapidez das invocações", 5, MUL, 1);
        return scroll(l);
    }

    View upgradePage() {
        LinearLayout l = new LinearLayout(getContext());
        l.setOrientation(LinearLayout.VERTICAL);
        LinearLayout r = chipRow(chips, "Comuns", "Do herói", "Pactos", "Outros");
        for (int i = 0; i < 4; i++) {
            final int k = i;
            chips[i].setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { cat = k; refreshLists(); } });
        }
        TextView all = button("Pegar todos");
        all.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { act(ALL, cat); } });
        r.addView(all, new LinearLayout.LayoutParams(-2, px(38)));
        l.addView(r);
        FrameLayout f = new FrameLayout(getContext());
        f.addView(listView(powerups), new LayoutParams(-1, -1));
        empty = text("", 13, DIM, false);
        empty.setGravity(Gravity.CENTER);
        empty.setPadding(px(24), 0, px(24), 0);
        f.addView(empty, new LayoutParams(-1, -1));
        l.addView(f, new LinearLayout.LayoutParams(-1, 0, 1));
        return l;
    }

    LinearLayout chipRow(TextView[] to, String... names) {
        LinearLayout r = row();
        r.setPadding(px(10), px(8), px(4), px(8));
        for (int i = 0; i < names.length; i++) {
            to[i] = text(names[i], 12, CREAM, true);
            to[i].setGravity(Gravity.CENTER);
            to[i].setMaxLines(1);
            LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, px(38), 1);
            p.rightMargin = px(6);
            r.addView(to[i], p);
        }
        return r;
    }

    void mark(TextView t, boolean on) { t.setBackground(on ? box(RED, RED, 1) : box(0, LINE, 1)); }

    // ------------------------------------------------------------ armas e fusoes
    TextView gunEmpty;

    View gunPage() {
        LinearLayout l = new LinearLayout(getContext());
        l.setOrientation(LinearLayout.VERTICAL);
        l.addView(chipRow(gunChips, "Fundidas", "Novas", "Fundir", "Armas", "Evoluções"));
        for (int i = 0; i < 5; i++) {
            final int k = i;
            gunChips[i].setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { gunCat = k; refreshLists(); } });
        }
        LinearLayout m = row();
        m.setPadding(px(14), 0, px(10), px(8));
        mixText = text("", 13, CREAM, true);
        m.addView(mixText, new LinearLayout.LayoutParams(0, -2, 1));
        mixGo = button("Fundir");
        mixGo.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) {
            if (mixA != null && mixB != null) act(FUSE, mixA.id * 1000 + mixB.id);
        } });
        m.addView(mixGo, new LinearLayout.LayoutParams(px(84), px(40)));
        mixBar = m;
        l.addView(m);
        drawMix();
        FrameLayout f = new FrameLayout(getContext());
        f.addView(listView(guns), new LayoutParams(-1, -1));
        gunEmpty = text("Entre numa partida para ver as armas.", 13, DIM, false);
        gunEmpty.setGravity(Gravity.CENTER);
        f.addView(gunEmpty, new LayoutParams(-1, -1));
        l.addView(f, new LinearLayout.LayoutParams(-1, 0, 1));
        return l;
    }

    static boolean same(Item a, Item b) { return a != null && b != null && a.key.equals(b.key); }

    void mix(Item it) {
        if (same(mixA, it)) { mixA = mixB; mixB = null; }
        else if (same(mixB, it)) mixB = null;
        else if (mixA == null) mixA = it;
        else mixB = it;
        drawMix();
        guns.notifyDataSetChanged();
    }

    void drawMix() {
        mixText.setText(mixA == null ? "Escolha duas armas na lista" : mixB == null ? mixA.name + " + escolha a segunda" : mixA.name + " + " + mixB.name);
        mixGo.setAlpha(mixB == null ? .4f : 1);
    }

    // ------------------------------------------------------------ criador de heroi
    static final String[] TINTS = {"", "6FB7FF", "FF6B6B", "7CE38B", "C58BFF", "FFD35C", "6A6A80"};
    static final String[] TINT_NAMES = {"Normal", "Gelo", "Fogo", "Veneno", "Magia", "Ouro", "Sombra"};

    static final class Hero {
        String name, look = "", tint = "", gun = "", gunName = "";
        final Set<String> powers = new LinkedHashSet<>();
        Hero(int n, String s) {
            name = "Herói " + (n + 1);
            String[] f = s.split("\t", -1);
            if (f.length < 6) return;
            name = f[0]; look = f[1]; tint = f[2]; gun = f[3]; gunName = f[4];
            for (String p : f[5].split(",")) if (p.length() > 0) powers.add(p);
        }
        String save() { return name + "\t" + look + "\t" + tint + "\t" + gun + "\t" + gunName + "\t" + TextUtils.join(",", powers); }
        String cfg() { return look + "|" + tint + "|" + gun + "|" + TextUtils.join(",", powers); }
    }

    void pushHero() { hero(active < 0 ? "|||" : heroes[active].cfg()); }

    void heroChanged() {
        SharedPreferences.Editor e = prefs.edit().putInt("active", active);
        for (int i = 0; i < 3; i++) e.putString("hero" + i, heroes[i].save());
        e.apply();
        pushHero();
        drawCreator();
    }

    View creatorPage() {
        creator = column();
        drawCreator();
        return scroll(creator);
    }

    void drawCreator() {
        creator.removeAllViews();
        LinearLayout r = row();
        for (int i = -1; i < 3; i++) {
            final int k = i;
            chip(r, i < 0 ? "Nenhum" : heroes[i].name, i == active, new Runnable() { @Override public void run() { active = k; heroChanged(); } });
        }
        creator.addView(r);
        if (active < 0) { note("Escolha um dos três espaços para montar seu herói. Ele entra sozinho em toda partida."); return; }
        List<Item> all = parse(heroRaw);
        if (all.isEmpty()) { note("Entre numa partida uma vez para o jogo carregar os heróis."); return; }
        final Hero h = heroes[active];

        r = row();
        TextView ren = button("Mudar nome"), rnd = button("Sortear"), clr = button("Limpar");
        ren.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { rename(h); } });
        final List<Item> pool = all;
        rnd.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { shuffle(h, pool); } });
        clr.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) {
            h.look = h.tint = h.gun = h.gunName = ""; h.powers.clear(); heroChanged();
        } });
        place(r, ren, true); place(r, rnd, true); place(r, clr, false);
        creator.addView(r);

        head("Aparência");
        r = null;
        for (int i = -1; i < all.size(); i++) {
            if ((i + 1) % 4 == 0) { r = row(); creator.addView(r); }
            final String key = i < 0 ? "" : all.get(i).key;
            chip(r, i < 0 ? "Original" : all.get(i).name, h.look.equals(key), new Runnable() { @Override public void run() { h.look = key; heroChanged(); } });
        }
        for (int i = all.size() + 1; i % 4 != 0; i++) r.addView(new View(getContext()), new LinearLayout.LayoutParams(0, 1, 1));

        head("Heróis novos (com arma e upgrades próprios)");
        List<Item> fresh = parse(5);
        r = null;
        for (int i = 0; i < fresh.size(); i++) {
            if (i % 3 == 0) { r = row(); creator.addView(r); }
            final Item it = fresh.get(i);
            final String[] k = it.key.split(":", 2);
            chip(r, it.name, h.look.equals(k[0]), new Runnable() { @Override public void run() {
                h.look = k[0];
                h.tint = "";
                h.gun = "#" + k[0].substring(1);
                h.gunName = it.desc;
                h.powers.clear();
                for (String q : k[1].split(",")) if (q.length() > 0) h.powers.add(q);
                heroChanged();
            } });
        }
        if (r != null) for (int i = fresh.size(); i % 3 != 0; i++) r.addView(new View(getContext()), new LinearLayout.LayoutParams(0, 1, 1));
        r = row();
        r.addView(text(packMsg, 12, DIM, false), new LinearLayout.LayoutParams(0, -2, 1));
        TextView dl = button("Baixar novos");
        dl.setAlpha(loading ? .4f : 1);
        dl.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { download(); } });
        r.addView(dl, new LinearLayout.LayoutParams(-2, px(38)));
        creator.addView(r);

        head("Cor");
        r = row();
        for (int i = 0; i < TINTS.length; i++) {
            final String t = TINTS[i];
            TextView c = chip(r, TINT_NAMES[i], h.tint.equals(t), new Runnable() { @Override public void run() { h.tint = t; heroChanged(); } });
            c.setTextSize(11);
            if (t.length() > 0 && !h.tint.equals(t)) c.setTextColor(0xFF000000 | Integer.parseInt(t, 16));
            if (i == 6 && !h.tint.equals(t)) c.setTextColor(DIM);
        }
        creator.addView(r);

        head("Arma inicial");
        r = row();
        r.addView(text(h.gun.length() > 0 ? h.gunName : "A escolhida no jogo", 13, CREAM, false), new LinearLayout.LayoutParams(0, -2, 1));
        TextView take = button("Usar arma atual"), drop = button("Tirar");
        take.setAlpha(inRun && gunNow.length() > 0 ? 1 : .4f);
        take.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) {
            if (inRun && gunNow.length() > 0) { h.gun = gunNow; h.gunName = gunNowName; heroChanged(); }
        } });
        drop.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { h.gun = h.gunName = ""; heroChanged(); } });
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-2, px(38));
        p.rightMargin = px(6);
        r.addView(take, p);
        r.addView(drop, new LinearLayout.LayoutParams(-2, px(38)));
        creator.addView(r);

        head("Poderes: " + h.powers.size() + " ligados (escolha quantos quiser)");
        for (final Item i : all) {
            if (i.cat != 1) continue;
            final boolean own = inRun && i.count > 0, on = own || h.powers.contains(i.key);
            r = row();
            r.setPadding(0, px(6), 0, px(6));
            LinearLayout c = new LinearLayout(getContext());
            c.setOrientation(LinearLayout.VERTICAL);
            c.addView(text("Poder de " + i.name + (own ? " (herói desta partida)" : ""), 13, CREAM, true));
            if (i.desc.length() > 0) c.addView(text(i.desc, 12, DIM, false));
            r.addView(c, new LinearLayout.LayoutParams(0, -2, 1));
            TextView b = text(on ? "Ligado" : "Desligado", 12, on ? CREAM : DIM, true);
            b.setGravity(Gravity.CENTER);
            mark(b, on);
            p = new LinearLayout.LayoutParams(px(84), px(32));
            p.leftMargin = px(10);
            r.addView(b, p);
            r.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) {
                if (!h.powers.remove(i.key)) h.powers.add(i.key);
                heroChanged();
            } });
            creator.addView(r);
        }
        note("Os poderes de botão disparam juntos no mesmo botão de habilidade. Muitos poderes ao mesmo tempo podem pesar no celular.");
    }

    /** Primeiro o programa, depois os desenhos: se ha versao nova, os desenhos dela so sao baixados quando ela estiver rodando. */
    void checkUpdate() {
        final File dir = new File(getContext().getFilesDir(), "modleve-update");
        final int game = gameVersion();
        new Thread(new Runnable() { @Override public void run() {
            String s = null;
            boolean failed = false;
            try { s = Updater.run(dir, build(), game); } catch (Exception e) { failed = true; }      // sem internet: tenta na proxima vez
            final String m = s;
            final boolean wait = m != null || failed;
            post(new Runnable() { @Override public void run() {
                if (m != null) updateCard(m);
                if (!wait || !downloaded(packDir())) download();
            } });
        } }).start();
    }

    void updateCard(String msg) {
        final LinearLayout c = column();
        c.setPadding(px(16), px(12), px(16), px(12));
        c.setBackground(box(BG, RED, 2));
        c.setClickable(true);
        TextView t = text(msg, 14, CREAM, true);
        c.addView(t);
        TextView n = text("Reiniciar encerra a partida atual.", 12, DIM, false);
        n.setPadding(0, px(4), 0, px(10));
        c.addView(n);
        LinearLayout r = row();
        TextView go = button("Reiniciar agora"), later = button("Depois");
        go.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { restart(); } });
        later.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { removeView(c); } });
        r.addView(go, new LinearLayout.LayoutParams(0, px(44), 1));
        LinearLayout.LayoutParams lp = new LinearLayout.LayoutParams(0, px(44), 1);
        lp.leftMargin = px(8);
        r.addView(later, lp);
        c.addView(r, new LinearLayout.LayoutParams(-1, -2));
        addView(c, new LayoutParams(px(340), -2, Gravity.CENTER));
    }

    /** Fecha o jogo por completo e abre de novo: a versao nova so entra num processo novo. */
    void restart() {
        try {
            android.content.Intent i = getContext().getPackageManager().getLaunchIntentForPackage(getContext().getPackageName());
            getContext().startActivity(android.content.Intent.makeRestartActivityTask(i.getComponent()));
        } catch (Exception e) { /* sem tela inicial: so fecha, e a pessoa abre de novo */ }
        android.os.Process.killProcess(android.os.Process.myPid());
    }

    @SuppressWarnings("deprecation")
    int gameVersion() {
        try { return getContext().getPackageManager().getPackageInfo(getContext().getPackageName(), 0).versionCode; }
        catch (Exception e) { return 0; }
    }

    // ------------------------------------------------------------ pacotes baixados do GitHub
    static final String SITE = "https://raw.githubusercontent.com/Gabrielbatman266/Mod-leve/main/packs/";
    String packMsg = "";
    boolean loading;

    File packDir() { return new File(getContext().getFilesDir(), "modleve-packs"); }

    void startPacks() {
        final File dir = packDir();
        new Thread(new Runnable() { @Override public void run() {
            try { addBundled(dir, null, bundle()); } catch (Exception e) { }                   // sem espaco: ficam os que ja estavam
            post(new Runnable() { @Override public void run() {
                if (new File(dir, "index.txt").exists()) packs(dir.getPath());
            } });
        } }).start();
    }

    /** ja veio algum heroi do servidor? */
    static boolean downloaded(File dir) {
        File list = new File(dir, "index.txt");
        if (!list.exists()) return false;
        try { for (String id : new String(read(list), "UTF-8").split("\n")) if (!id.isEmpty() && !new File(dir, id + "/embutido").exists()) return true; }
        catch (IOException e) { return false; }
        return false;
    }

    /** Herois que vem dentro do programa. Entram no fim da lista so enquanto o servidor nao os tem; index nulo = o que esta no aparelho. */
    static synchronized void addBundled(File dir, String index, byte[] zip) throws IOException {
        File list = new File(dir, "index.txt");
        String old = list.exists() ? new String(read(list), "UTF-8") : "", now = index != null ? index : old;
        java.util.List<String> have = java.util.Arrays.asList(now.split("\n"));
        java.util.LinkedHashSet<String> extra = new java.util.LinkedHashSet<>();
        try (java.util.zip.ZipInputStream z = new java.util.zip.ZipInputStream(new java.io.ByteArrayInputStream(zip))) {
            for (java.util.zip.ZipEntry e; (e = z.getNextEntry()) != null;) {
                String[] f = e.getName().split("/");
                if (f.length != 2 || !f[0].matches("[a-z0-9-]{1,40}") || !f[1].matches("[a-z0-9-]{1,40}\\.(png|txt)")) continue;
                if (index != null && have.contains(f[0])) continue;                    // o servidor ja tem: vale o dele
                if (index == null && have.contains(f[0]) && !new File(dir, f[0] + "/embutido").exists()) continue;
                ByteArrayOutputStream o = new ByteArrayOutputStream();
                byte[] b = new byte[8192];
                for (int k; (k = z.read(b)) > 0;) o.write(b, 0, k);
                File to = new File(dir, f[0] + "/" + f[1]);
                to.getParentFile().mkdirs();
                if (!to.exists() || !java.util.Arrays.equals(read(to), o.toByteArray())) save(to, o.toByteArray());
                if (extra.add(f[0])) save(new File(dir, f[0] + "/embutido"), new byte[0]);
            }
        }
        StringBuilder s = new StringBuilder(now);
        for (String id : extra) if (!have.contains(id)) s.append(id).append('\n');
        if (!s.toString().equals(old)) save(list, s.toString().getBytes("UTF-8"));
    }

    void download() {
        if (loading) return;
        loading = true;
        packMsg = "Baixando...";
        drawCreator();
        final File dir = packDir();
        new Thread(new Runnable() { @Override public void run() {
            String msg;
            try { msg = fetchAll(dir); }
            catch (Exception e) { msg = "Não consegui baixar. Confira a internet e tente de novo."; }
            final String m = msg;
            post(new Runnable() { @Override public void run() {
                loading = false;
                packMsg = m;
                if (new File(dir, "index.txt").exists()) packs(dir.getPath());
                drawCreator();
            } });
        } }).start();
    }

    /** lista.txt: "sha256 heroi/arquivo". Baixa so o que mudou e confere cada arquivo; se um heroi falhar, fica o que ja estava. */
    static String fetchAll(File dir) throws Exception {
        java.util.LinkedHashMap<String, ArrayList<String[]>> all = new java.util.LinkedHashMap<>();
        for (String s : new String(fetch(SITE + "lista.txt", 65536), "UTF-8").split("\n")) {
            String[] f = s.trim().split("[ /]+");
            if (f.length != 3 || !f[1].matches("[a-z0-9-]{1,40}") || !f[2].matches("[a-z0-9-]{1,40}\\.(png|txt)")) continue;
            if (!all.containsKey(f[1])) all.put(f[1], new ArrayList<String[]>());
            all.get(f[1]).add(f);
        }
        StringBuilder ok = new StringBuilder();
        int n = 0, bad = 0;
        for (String id : all.keySet()) {
            File d = new File(dir, id);
            d.mkdirs();
            try {
                java.util.LinkedHashMap<File, byte[]> fresh = new java.util.LinkedHashMap<>();
                for (String[] f : all.get(id)) {
                    File to = new File(d, f[2]);
                    if (to.exists() && Updater.sha(read(to)).equals(f[0])) continue;
                    byte[] b = fetch(SITE + id + "/" + f[2], 1 << 20);
                    if (!Updater.sha(b).equals(f[0])) throw new IOException("arquivo antigo no servidor");
                    fresh.put(to, b);
                }
                for (java.util.Map.Entry<File, byte[]> e : fresh.entrySet()) save(e.getKey(), e.getValue());
            } catch (IOException e) {
                bad++;
                if (!new File(d, "pack.txt").exists()) continue;
            }
            ok.append(id).append('\n');
            n++;
        }
        if (n == 0) throw new IOException("vazio");
        for (String id : all.keySet()) new File(dir, id + "/embutido").delete();
        addBundled(dir, ok.toString(), bundle());
        return n + " heróis prontos" + (bad > 0 ? ", " + bad + " não atualizou agora" : "");
    }

    static byte[] read(File f) throws IOException {
        java.io.FileInputStream in = new java.io.FileInputStream(f);
        try {
            ByteArrayOutputStream o = new ByteArrayOutputStream();
            byte[] b = new byte[8192];
            for (int k; (k = in.read(b)) > 0;) o.write(b, 0, k);
            return o.toByteArray();
        } finally { in.close(); }
    }

    static byte[] fetch(String url, int max) throws IOException {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection();
        c.setConnectTimeout(10000);
        c.setReadTimeout(15000);
        try {
            if (c.getResponseCode() != 200) throw new IOException("http " + c.getResponseCode());
            InputStream in = c.getInputStream();
            ByteArrayOutputStream o = new ByteArrayOutputStream();
            byte[] b = new byte[8192];
            for (int k; (k = in.read(b)) > 0;) {
                o.write(b, 0, k);
                if (o.size() > max) throw new IOException("grande demais");
            }
            return o.toByteArray();
        } finally { c.disconnect(); }
    }

    static void save(File f, byte[] b) throws IOException {
        File t = new File(f.getPath() + ".tmp");
        FileOutputStream o = new FileOutputStream(t);
        try { o.write(b); } finally { o.close(); }
        if (!t.renameTo(f)) throw new IOException("salvar");
    }

    void rename(final Hero h) {
        final EditText e = new EditText(getContext());
        e.setText(h.name);
        e.setMaxLines(1);
        new AlertDialog.Builder(getContext(), android.R.style.Theme_DeviceDefault_Dialog_Alert).setTitle("Nome do herói").setView(e)
            .setNegativeButton("Cancelar", null)
            .setPositiveButton("Salvar", new DialogInterface.OnClickListener() { @Override public void onClick(DialogInterface d, int w) {
                String n = e.getText().toString().replaceAll("\\s+", " ").trim();
                if (n.length() > 0) { h.name = n.length() > 14 ? n.substring(0, 14).trim() : n; heroChanged(); }
            } }).show();
    }

    void shuffle(Hero h, List<Item> all) {
        Random x = new Random();
        h.look = all.get(x.nextInt(all.size())).key;
        h.tint = TINTS[x.nextInt(TINTS.length)];
        h.powers.clear();
        List<Item> p = new ArrayList<>();
        for (Item i : all) if (i.cat == 1) p.add(i);
        for (int n = 2 + x.nextInt(3); n > 0 && !p.isEmpty(); n--) h.powers.add(p.remove(x.nextInt(p.size())).key);
        heroChanged();
    }

    void head(String s) {
        TextView t = text(s, 12, 0xFFFF6B80, true);
        t.setPadding(0, px(12), 0, px(4));
        creator.addView(t);
    }

    void note(String s) {
        TextView t = text(s, 12, DIM, false);
        t.setPadding(0, px(10), 0, px(4));
        creator.addView(t);
    }

    TextView chip(LinearLayout r, String s, boolean on, final Runnable go) {
        TextView t = text(s, 12, CREAM, true);
        t.setGravity(Gravity.CENTER);
        t.setMaxLines(1);
        t.setEllipsize(TextUtils.TruncateAt.END);
        mark(t, on);
        t.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { go.run(); } });
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, px(36), 1);
        p.rightMargin = px(5);
        p.topMargin = p.bottomMargin = px(3);
        r.addView(t, p);
        return t;
    }


    View runPage() {
        LinearLayout l = column();
        buttons(l, "Subir 1 nível", LEVEL, 1, "Subir 5 níveis", LEVEL, 5);
        buttons(l, "Avançar 1 min", FORWARD, 60, "Avançar 5 min", FORWARD, 300);
        buttons(l, "Matar todos na tela", KILL, 0);
        toggle(l, "Congelar o relógio", 3);
        marks = toggle(l, MARKS, MARK);
        slider(l, "XP recebido", 23, MUL, 1);
        slider(l, "Velocidade do jogo", 24, GAME, 1);
        LinearLayout r = row();
        TextView chaos = button("Modo caos"), zero = button("Zerar tudo");
        chaos.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { chaos(); } });
        zero.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { reset(); } });
        place(r, chaos, true);
        place(r, zero, false);
        l.addView(r);
        return scroll(l);
    }

    View mapPage() {
        LinearLayout l = column();
        TextView t = text("O mapa troca na hora, também no meio da partida. A seta amarela aponta o baú mais perto. Encoste nos baús para abrir, beba nos poços e fique parado nos santuários para ganhar uma bênção.", 12, DIM, false);
        t.setPadding(0, px(4), 0, px(6));
        l.addView(t);
        maps = new LinearLayout(getContext());
        maps.setOrientation(LinearLayout.VERTICAL);
        l.addView(maps);
        mapNote = text("", 10, DIM, false);
        mapNote.setPadding(0, px(14), 0, 0);
        l.addView(mapNote);
        map = prefs.getInt("mapa", 0);
        return scroll(l);
    }

    void drawMaps() {
        String note = list(8);
        mapNote.setText(note.length() == 0 ? "" : "Se algo no mapa aparecer errado, mande um print desta parte. " + note);
        maps.removeAllViews();
        for (final Item i : parse(6)) {
            LinearLayout r = row(), c = new LinearLayout(getContext());
            r.setPadding(0, px(8), 0, px(8));
            c.setOrientation(LinearLayout.VERTICAL);
            c.addView(text(i.name, 14, CREAM, true));
            c.addView(text(i.desc, 12, DIM, false));
            r.addView(c, new LinearLayout.LayoutParams(0, -2, 1));
            TextView b = button(i.id == map ? "Ativo" : "Usar");
            if (i.id == map) b.setBackground(box(RED, RED, 1));
            b.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) {
                useMap(i.id);
            } });
            LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(px(84), px(40));
            p.leftMargin = px(10);
            r.addView(b, p);
            maps.addView(r);
        }
    }

    void useMap(int id) {
        map = id;
        prefs.edit().putInt("mapa", map).apply();
        act(MAP, map);
        drawMaps();
    }

    // ------------------------------------------------------------ escolha de mapa na tela inicial
    /** Botao no alto da tela inicial. So aparece la; na partida, a troca continua na aba Mapas. */
    void drawMapPill() {
        boolean home = list(9).length() > 0 && panel.getVisibility() != VISIBLE;
        List<Item> all = home ? parse(6) : new ArrayList<Item>();
        home &= all.size() > 1;
        if (!home && chooser != null) closeChooser();
        mapPill.setVisibility(home && chooser == null ? VISIBLE : GONE);
        for (Item i : all) if (i.id == map) {
            String s = "Mapa: " + i.name + "  (trocar)";
            if (!s.contentEquals(mapPill.getText())) mapPill.setText(s);
        }
    }

    void closeChooser() {
        removeView(chooser);
        chooser = null;
    }

    void openChooser() {
        if (chooser != null) return;
        LinearLayout all = new LinearLayout(getContext());
        all.setOrientation(LinearLayout.VERTICAL);
        all.setGravity(Gravity.CENTER);
        all.setBackgroundColor(0xE60B080F);
        all.setPadding(px(20), px(12), px(20), px(12));
        all.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { closeChooser(); drawMapPill(); } });
        TextView t = text("Onde você quer jogar?", 18, CREAM, true);
        t.setGravity(Gravity.CENTER);
        t.setPadding(0, 0, 0, px(12));
        all.addView(t);
        LinearLayout r = row();
        r.setGravity(Gravity.CENTER);
        int wide = Math.min(px(230), (getWidth() - px(40)) / 3 - px(12));
        for (final Item i : parse(6)) {
            LinearLayout c = new LinearLayout(getContext());
            c.setOrientation(LinearLayout.VERTICAL);
            c.setPadding(px(6), px(6), px(6), px(8));
            c.setBackground(box(BG, i.id == map ? RED : LINE, i.id == map ? 3 : 1));
            android.graphics.Bitmap b = i.id == 0 ? null : android.graphics.BitmapFactory.decodeFile(new File(packDir(), "mapa-" + i.key + "/capa.png").getPath());
            LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(-1, (wide - px(12)) * 9 / 20);
            if (b != null) {
                android.widget.ImageView v = new android.widget.ImageView(getContext());
                v.setScaleType(android.widget.ImageView.ScaleType.CENTER_CROP);
                v.setImageBitmap(b);
                c.addView(v, p);
            } else {
                TextView v = text(i.id == 0 ? "20 Minutes Till Dawn" : i.name, 13, DIM, true);
                v.setGravity(Gravity.CENTER);
                v.setBackgroundColor(RAIL);
                c.addView(v, p);
            }
            TextView n = text(i.name, 14, CREAM, true), d = text(i.desc, 11, DIM, false);
            n.setPadding(px(4), px(8), px(4), px(2));
            d.setPadding(px(4), 0, px(4), 0);
            d.setMaxLines(4);
            d.setEllipsize(TextUtils.TruncateAt.END);
            c.addView(n);
            c.addView(d);
            c.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { useMap(i.id); closeChooser(); drawMapPill(); } });
            LinearLayout.LayoutParams q = new LinearLayout.LayoutParams(wide, -1);
            q.leftMargin = q.rightMargin = px(6);
            r.addView(c, q);
        }
        all.addView(r, new LinearLayout.LayoutParams(-2, -2));
        chooser = all;
        mapPill.setVisibility(GONE);
        addView(all, new LayoutParams(-1, -1));
    }

    void chaos() {
        reset();
        pick(0, 4); pick(3, 3); pick(6, 8); pick(14, 5); pick(13, 3); pick(8, 1.5f); pick(17, 5); pick(23, 3);
        for (Switch s : switches) if (s.id == 1) flip(s, true);
    }

    void reset() {
        for (Slider s : sliders) s.bar.setProgress(s.normal);
        for (Switch s : switches) flip(s, s.id == MARK);
    }

    void pick(int id, float v) {
        for (Slider s : sliders) if (s.id == id)
            for (int i = 0; i < s.vals.length; i++) if (s.vals[i] == v) s.bar.setProgress(i);
    }

    // ------------------------------------------------------------ navegacao e atualizacao
    void show(int n) {
        for (int i = 0; i < pages.length; i++) {
            pages[i].setVisibility(i == n ? VISIBLE : GONE);
            tabs[i].setTextColor(i == n ? CREAM : DIM);
            tabs[i].setBackgroundColor(i == n ? RED : 0);
        }
    }

    void open(boolean on) {
        if (on) {
            LayoutParams p = (LayoutParams) panel.getLayoutParams();
            p.width = Math.min(px(620), getWidth() - px(24));
            p.height = Math.min(px(440), getHeight() - px(20));
            panel.setLayoutParams(p);
        }
        panel.setVisibility(on ? VISIBLE : GONE);
        bubble.setVisibility(on ? GONE : VISIBLE);
        removeCallbacks(poll);
        if (on) poll.run();
    }

    final Runnable poll = new Runnable() {
        @Override public void run() {
            update();
            postDelayed(this, 400);
        }
    };

    void update() {
        String s = status();
        boolean was = inRun;
        inRun = s.length() > 0;
        if (inRun) {
            String[] f = s.split("\t", -1);
            int t = Integer.parseInt(f[3]);
            info.setText(String.format(Locale.US, "Nível %s   Vida %s/%s   %d:%02d   %s", f[0], f[1], f[2], t / 60, t % 60, f[4]));
            gunNowName = f[4];
            if (!gunNow.equals(f[5]) && gunCat == 1) seen = -1;       // trocou de arma: mostra os upgrades dela
            gunNow = f[5];
            marks.setText(MARKS + "\n" + f[6] + " inimigos e " + f[7] + " tiros marcados agora");
        } else { info.setText("Entre numa partida para usar"); marks.setText(MARKS); }
        int v = version();
        if (v != seen || was != inRun) { seen = v; refreshLists(); }
    }

    void refreshLists() {
        for (int i = 0; i < 4; i++) mark(chips[i], i == cat);
        for (int i = 0; i < 5; i++) mark(gunChips[i], i == gunCat);
        powerups.data.clear();
        guns.data.clear();
        if (inRun) {
            for (Item i : parse(0)) if (i.cat == cat) powerups.data.add(i);
            if (gunCat == 0) for (Item i : parse(2)) { i.cat = FUSION; i.repeat = true; guns.data.add(i); }
            else if (gunCat == 1) for (Item i : parse(4)) {
                boolean up = i.cat == 1, evo = i.cat == 2;
                if ((up || evo) && !i.key.split("!")[0].equals(gunNow.split("!")[0])) continue;     // so da arma que esta na mao
                if (evo) {
                    boolean on = i.key.equals(gunNow);
                    i.name = "Evolução: " + i.name + (on ? "  (ativa)" : "");
                }
                if (up) i.name = "Upgrade: " + i.name + "  " + i.count + "/5";
                i.cat = PACK;
                i.repeat = !up;
                guns.data.add(i);
            }
            else for (Item i : parse(1)) {
                if (gunCat == 2) i.cat = FUSE;
                else if ((i.cat == 1) == (gunCat == 4)) i.cat = GUN;
                else continue;
                guns.data.add(i);
            }
            String h = list(3);
            if (h.length() > 0 && !h.equals(heroRaw)) { heroRaw = h; prefs.edit().putString("heroes", h).apply(); }
        }
        gunEmpty.setText(!inRun ? "Entre numa partida para ver as armas." : gunCat == 1 ? "Nenhuma arma nova ainda. Baixe em Criar herói." : "Nada aqui.");
        mixBar.setVisibility(gunCat == 2 ? VISIBLE : GONE);
        gunEmpty.setVisibility(guns.data.isEmpty() ? VISIBLE : GONE);
        drawCreator();
        drawMaps();
        String miss = missing();
        empty.setText(!inRun ? "Entre numa partida para ver os upgrades." : miss.length() > 0 ? "Versão do jogo diferente da 6.9. Não encontrei: " + miss : "Nada nesta categoria.");
        empty.setVisibility(powerups.data.isEmpty() ? VISIBLE : GONE);
        powerups.notifyDataSetChanged();
        guns.notifyDataSetChanged();
    }

    static List<Item> parse(int which) { return parse(list(which)); }

    static List<Item> parse(String raw) {
        List<Item> r = new ArrayList<>();
        for (String l : raw.split("\n")) {
            String[] f = l.split("\t", -1);
            if (f.length < 7) continue;
            Item i = new Item();
            i.id = Integer.parseInt(f[0]);
            i.cat = Integer.parseInt(f[1]);
            i.count = Integer.parseInt(f[2]);
            i.repeat = f[3].equals("1");
            i.name = f[4].replaceAll("<[^>]*>", "").trim();
            i.desc = f[5].replaceAll("<[^>]*>", " ").replaceAll("\\s+", " ").trim();
            i.key = f[6];
            r.add(i);
        }
        return r;
    }

    final class Items extends BaseAdapter {
        final List<Item> data = new ArrayList<>();
        final int action;
        Items(int action) { this.action = action; }
        @Override public int getCount() { return data.size(); }
        @Override public Item getItem(int i) { return data.get(i); }
        @Override public long getItemId(int i) { return i; }
        @Override public View getView(int pos, View old, ViewGroup parent) {
            final Item it = data.get(pos);
            LinearLayout r = (LinearLayout) old;
            if (r == null) {
                r = row();
                r.setPadding(px(14), px(8), px(10), px(8));
                LinearLayout c = new LinearLayout(getContext());
                c.setOrientation(LinearLayout.VERTICAL);
                c.addView(text("", 14, CREAM, true));
                TextView d = text("", 12, DIM, false);
                d.setMaxLines(3);
                d.setEllipsize(TextUtils.TruncateAt.END);
                c.addView(d);
                r.addView(c, new LinearLayout.LayoutParams(0, -2, 1));
                LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(px(84), px(40));
                p.leftMargin = px(10);
                r.addView(button(""), p);
            }
            LinearLayout c = (LinearLayout) r.getChildAt(0);
            ((TextView) c.getChildAt(0)).setText(it.count > 1 && it.cat != PACK ? it.name + "  x" + it.count : it.name);
            TextView d = (TextView) c.getChildAt(1);
            d.setText(it.desc);
            d.setVisibility(it.desc.length() > 0 ? VISIBLE : GONE);
            TextView b = (TextView) r.getChildAt(1);
            final int a = action > 0 ? action : it.cat;
            final boolean picked = a == FUSE && (same(mixA, it) || same(mixB, it));
            b.setText(a == PACK ? (it.repeat ? "Usar" : it.count >= 5 ? "Máximo" : "Pegar") : a == GUN || a == FUSION ? "Usar" : a == FUSE ? (picked ? "Tirar" : "Escolher") : it.count > 0 ? "Pegar +1" : "Pegar");
            b.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { if (a == FUSE) mix(it); else act(a, it.id); } });
            return r;
        }
    }

    /** Arrasta o botao; se quase nao mexeu, e um toque. */
    final class Drag implements OnTouchListener {
        float x, y;
        int l, t;
        boolean moved;
        @Override public boolean onTouch(View v, MotionEvent e) {
            LayoutParams p = (LayoutParams) v.getLayoutParams();
            switch (e.getActionMasked()) {
                case MotionEvent.ACTION_DOWN:
                    x = e.getRawX(); y = e.getRawY(); l = p.leftMargin; t = p.topMargin; moved = false;
                    break;
                case MotionEvent.ACTION_MOVE:
                    float dx = e.getRawX() - x, dy = e.getRawY() - y;
                    if (Math.abs(dx) + Math.abs(dy) > px(10)) moved = true;
                    if (moved) {
                        p.leftMargin = Math.max(0, Math.min(getWidth() - v.getWidth(), l + (int) dx));
                        p.topMargin = Math.max(0, Math.min(getHeight() - v.getHeight(), t + (int) dy));
                        v.setLayoutParams(p);
                    }
                    break;
                case MotionEvent.ACTION_UP:
                    if (!moved) open(true);
                    break;
            }
            return true;
        }
    }

    // ------------------------------------------------------------ pecas
    void slider(LinearLayout to, String name, int id, final float[] vals, final float normal) {
        final Slider s = new Slider();
        s.id = id;
        s.vals = vals;
        for (int i = 0; i < vals.length; i++) if (vals[i] == normal) s.normal = i;
        LinearLayout r = row();
        r.setMinimumHeight(px(44));
        TextView t = text(name, 13, CREAM, false);
        r.addView(t, new LinearLayout.LayoutParams(0, -2, 10));
        s.bar = new SeekBar(getContext());
        s.bar.setMax(vals.length - 1);
        s.bar.setProgressDrawable(track());
        s.bar.setMinimumHeight(px(22));
        if (android.os.Build.VERSION.SDK_INT >= 29) { s.bar.setMinHeight(px(22)); s.bar.setMaxHeight(px(22)); }
        GradientDrawable th = new GradientDrawable();
        th.setColor(CREAM);
        th.setSize(px(12), px(22));
        s.bar.setThumb(th);
        s.bar.setThumbOffset(0);
        s.bar.setPadding(px(4), 0, px(4), 0);
        s.bar.setFocusable(false);
        s.bar.setContentDescription(name);
        r.addView(s.bar, new LinearLayout.LayoutParams(0, px(40), 11));
        final TextView v = text(label(normal, normal), 13, DIM, true);
        v.setGravity(Gravity.CENTER_VERTICAL | Gravity.RIGHT);
        r.addView(v, new LinearLayout.LayoutParams(px(54), px(40)));
        s.bar.setOnSeekBarChangeListener(new SeekBar.OnSeekBarChangeListener() {
            @Override public void onProgressChanged(SeekBar b, int p, boolean user) {
                set(s.id, vals[p]);
                if (ready) prefs.edit().putFloat("v" + s.id, vals[p]).apply();
                v.setText(label(vals[p], normal));
                v.setTextColor(p == s.normal ? DIM : RED);
            }
            @Override public void onStartTrackingTouch(SeekBar b) {}
            @Override public void onStopTrackingTouch(SeekBar b) {}
        });
        v.setOnClickListener(new OnClickListener() { @Override public void onClick(View x) { s.bar.setProgress(s.normal); } });
        s.bar.setProgress(s.normal);
        float old = prefs.getFloat("v" + id, normal);
        for (int i = 0; i < vals.length; i++) if (vals[i] == old) s.bar.setProgress(i);
        sliders.add(s);
        to.addView(r);
    }

    static String label(float v, float normal) {
        String n = v == (int) v ? String.valueOf((int) v) : String.valueOf(v).replace('.', ',');
        return (normal == 0 ? "+" : "x") + n;
    }

    TextView toggle(LinearLayout to, String name, int id) {
        final Switch s = new Switch();
        s.id = id;
        LinearLayout r = row();
        r.setMinimumHeight(px(44));
        TextView label = text(name, 13, CREAM, false);
        r.addView(label, new LinearLayout.LayoutParams(0, -2, 1));
        s.box = text("", 12, CREAM, true);
        s.box.setGravity(Gravity.CENTER);
        r.addView(s.box, new LinearLayout.LayoutParams(px(84), px(32)));
        r.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { flip(s, !s.on); } });
        switches.add(s);
        flip(s, id != FREEZE && prefs.getBoolean("t" + id, id == MARK));
        to.addView(r);
        return label;
    }

    void flip(Switch s, boolean on) {
        s.on = on;
        toggle(s.id, on);
        if (ready && s.id != FREEZE) prefs.edit().putBoolean("t" + s.id, on).apply();
        paint(s);
    }

    void paint(Switch s) {
        s.box.setText(s.on ? "Ligado" : "Desligado");
        s.box.setTextColor(s.on ? CREAM : DIM);
        s.box.setBackground(s.on ? box(RED, RED, 1) : box(0, LINE, 1));
    }

    /** nome, acao, argumento, repetido */
    void buttons(LinearLayout to, Object... d) {
        LinearLayout r = row();
        for (int i = 0; i < d.length; i += 3) {
            final int a = (Integer) d[i + 1], b = (Integer) d[i + 2];
            TextView t = button((String) d[i]);
            t.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { act(a, b); } });
            place(r, t, i + 3 < d.length);
        }
        to.addView(r);
    }

    void place(LinearLayout r, View v, boolean gap) {
        LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, px(40), 1);
        p.topMargin = p.bottomMargin = px(4);
        if (gap) p.rightMargin = px(8);
        r.addView(v, p);
    }

    TextView button(String s) {
        TextView t = text(s, 13, CREAM, true);
        t.setGravity(Gravity.CENTER);
        t.setPadding(px(10), 0, px(10), 0);
        t.setMaxLines(1);
        StateListDrawable d = new StateListDrawable();
        d.addState(new int[]{android.R.attr.state_pressed}, box(RED, RED, 1));
        d.addState(new int[0], box(0xFF2A2236, 0xFF5A4C6B, 1));
        t.setBackground(d);
        return t;
    }

    ListView listView(BaseAdapter a) {
        ListView v = new ListView(getContext());
        v.setAdapter(a);
        v.setDivider(new android.graphics.drawable.ColorDrawable(LINE));
        v.setDividerHeight(1);
        v.setSelector(new android.graphics.drawable.ColorDrawable(0));
        v.setCacheColorHint(0);
        v.setFocusable(false);
        return v;
    }

    LinearLayout column() {
        LinearLayout l = new LinearLayout(getContext());
        l.setOrientation(LinearLayout.VERTICAL);
        l.setPadding(px(14), px(6), px(14), px(10));
        return l;
    }

    LinearLayout row() {
        LinearLayout l = new LinearLayout(getContext());
        l.setGravity(Gravity.CENTER_VERTICAL);
        return l;
    }

    ScrollView scroll(View v) {
        ScrollView s = new ScrollView(getContext());
        s.addView(v);
        s.setFocusable(false);
        return s;
    }

    View line() { View v = new View(getContext()); v.setBackgroundColor(LINE); return v; }

    TextView text(String s, int sp, int color, boolean bold) {
        TextView t = new TextView(getContext());
        t.setText(s);
        t.setTextSize(sp);
        t.setTextColor(color);
        if (bold) t.setTypeface(Typeface.DEFAULT, Typeface.BOLD);
        return t;
    }

    Drawable track() {
        GradientDrawable a = new GradientDrawable(), b = new GradientDrawable();
        a.setColor(LINE);
        b.setColor(RED);
        LayerDrawable d = new LayerDrawable(new Drawable[]{a, new ClipDrawable(b, Gravity.LEFT, ClipDrawable.HORIZONTAL)});
        d.setId(0, android.R.id.background);
        d.setId(1, android.R.id.progress);
        for (int i = 0; i < 2; i++) {
            d.setLayerHeight(i, px(4));
            d.setLayerGravity(i, Gravity.CENTER_VERTICAL | Gravity.FILL_HORIZONTAL);
        }
        return d;
    }

    Drawable box(int fill, int stroke, int w) {
        GradientDrawable d = new GradientDrawable();
        d.setColor(fill);
        d.setStroke(px(w), stroke);
        d.setCornerRadius(px(3));
        return d;
    }

    int px(float v) { return Math.round(v * dp); }
}
