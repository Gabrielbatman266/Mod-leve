package com.modleve;

import android.app.Activity;
import android.content.Context;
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
import android.widget.FrameLayout;
import android.widget.LinearLayout;
import android.widget.ListView;
import android.widget.ScrollView;
import android.widget.SeekBar;
import android.widget.TextView;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

/** Menu flutuante do Mod Leve. Os numeros aqui sao os mesmos do main.cpp. */
public final class Menu extends FrameLayout {
    static native void set(int id, float v);
    static native void toggle(int id, boolean on);
    static native void act(int id, int arg);
    static native int version();
    static native String list(int which);
    static native String status();
    static native String missing();

    static final int HEAL = 1, KILL = 2, LEVEL = 3, FORWARD = 4, POWERUP = 5, ALL = 6, GUN = 7, EVO = 8;
    static final int BG = 0xF2131019, RAIL = 0xFF1C1724, LINE = 0xFF3A3146, RED = 0xFFE5304B, CREAM = 0xFFF4E8D3, DIM = 0xFFA79DB3;

    static final float[] MUL = {.25f, .5f, .75f, 1, 1.25f, 1.5f, 2, 2.5f, 3, 4, 5, 7, 10, 15, 20};
    static final float[] SMALL = {.5f, .75f, 1, 1.25f, 1.5f, 1.75f, 2, 2.5f, 3, 4, 5};
    static final float[] DMG = {.5f, 1, 1.5f, 2, 3, 5, 10, 20, 50, 100};
    static final float[] SPREAD = {0, .25f, .5f, .75f, 1, 1.5f, 2, 3, 5};
    static final float[] GAME = {.25f, .5f, .75f, 1, 1.25f, 1.5f, 2, 3};
    static final float[] PLUS = {0, 1, 2, 3, 4, 5, 6, 8, 10, 15, 20};
    static final float[] AMMO = {0, 5, 10, 20, 30, 50, 100, 200};
    static final float[] HP = {0, 1, 2, 3, 4, 5, 6, 8, 10, 15, 20};

    static final class Item { int id, cat, count; boolean repeat; String name, desc; }
    static final class Slider { int id, normal; float[] vals; SeekBar bar; }
    static final class Switch { int id; boolean on; TextView box; }

    final float dp;
    final LinearLayout panel;
    final TextView bubble, info;
    final FrameLayout page;
    final View[] pages = new View[5];
    final TextView[] tabs = new TextView[5];
    final List<Slider> sliders = new ArrayList<>();
    final List<Switch> switches = new ArrayList<>();
    final TextView[] chips = new TextView[4];
    final Items powerups = new Items(POWERUP), guns = new Items(-1);
    TextView empty;
    int cat = 0, seen = -1;
    boolean inRun;

    public static void start(final Activity a) {
        a.runOnUiThread(new Runnable() {
            @Override public void run() {
                a.addContentView(new Menu(a), new ViewGroup.LayoutParams(-1, -1));
            }
        });
    }

    Menu(Context c) {
        super(c);
        dp = getResources().getDisplayMetrics().density;

        bubble = text("MOD", 12, CREAM, true);
        bubble.setGravity(Gravity.CENTER);
        bubble.setBackground(box(0xE6131019, RED, 2));
        LayoutParams bp = new LayoutParams(px(46), px(46), Gravity.TOP | Gravity.LEFT);
        bp.leftMargin = px(12);
        bp.topMargin = px(96);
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
        TextView title = text("Mod Leve", 16, CREAM, true);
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
        String[] names = {"Tiro", "Herói", "Upgrades", "Armas", "Partida"};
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
        pages[2] = upgradePage();
        pages[3] = gunPage();
        pages[4] = runPage();
        for (View p : pages) page.addView(p, new LayoutParams(-1, -1));
        show(0);
    }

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
        LinearLayout r = row();
        r.setPadding(px(10), px(8), px(10), px(8));
        String[] n = {"Comuns", "Do herói", "Pactos", "Outros"};
        for (int i = 0; i < 4; i++) {
            final int k = i;
            TextView t = chips[i] = text(n[i], 12, CREAM, true);
            t.setGravity(Gravity.CENTER);
            t.setMaxLines(1);
            t.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { cat = k; refreshLists(); } });
            LinearLayout.LayoutParams p = new LinearLayout.LayoutParams(0, px(38), 1);
            p.rightMargin = px(6);
            r.addView(t, p);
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

    View gunPage() { return listView(guns); }

    View runPage() {
        LinearLayout l = column();
        buttons(l, "Subir 1 nível", LEVEL, 1, "Subir 5 níveis", LEVEL, 5);
        buttons(l, "Avançar 1 min", FORWARD, 60, "Avançar 5 min", FORWARD, 300);
        buttons(l, "Matar todos na tela", KILL, 0);
        toggle(l, "Congelar o relógio", 3);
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

    void chaos() {
        reset();
        pick(0, 4); pick(3, 3); pick(6, 8); pick(14, 5); pick(13, 3); pick(8, 1.5f); pick(17, 5); pick(23, 3);
        for (Switch s : switches) if (s.id == 1) flip(s, true);
    }

    void reset() {
        for (Slider s : sliders) s.bar.setProgress(s.normal);
        for (Switch s : switches) flip(s, false);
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
        } else info.setText("Entre numa partida para usar");
        int v = version();
        if (v != seen || was != inRun) { seen = v; refreshLists(); }
    }

    void refreshLists() {
        for (int i = 0; i < 4; i++) chips[i].setBackground(i == cat ? box(RED, RED, 1) : box(0, LINE, 1));
        powerups.data.clear();
        guns.data.clear();
        if (inRun) {
            for (Item i : parse(0)) if (i.cat == cat) powerups.data.add(i);
            List<Item> evo = parse(2), g = parse(1);
            if (!evo.isEmpty()) { guns.data.add(header("Evoluções da arma atual")); for (Item i : evo) { i.cat = EVO; guns.data.add(i); } }
            if (!g.isEmpty()) { guns.data.add(header("Trocar de arma")); for (Item i : g) { i.cat = GUN; guns.data.add(i); } }
        }
        String miss = missing();
        empty.setText(!inRun ? "Entre numa partida para ver os upgrades." : miss.length() > 0 ? "Versão do jogo diferente da 6.9. Não encontrei: " + miss : "Nada nesta categoria.");
        empty.setVisibility(powerups.data.isEmpty() ? VISIBLE : GONE);
        powerups.notifyDataSetChanged();
        guns.notifyDataSetChanged();
    }

    static Item header(String s) { Item i = new Item(); i.id = -1; i.name = s; return i; }

    static List<Item> parse(int which) {
        List<Item> r = new ArrayList<>();
        for (String l : list(which).split("\n")) {
            String[] f = l.split("\t", -1);
            if (f.length < 6) continue;
            Item i = new Item();
            i.id = Integer.parseInt(f[0]);
            i.cat = Integer.parseInt(f[1]);
            i.count = Integer.parseInt(f[2]);
            i.repeat = f[3].equals("1");
            i.name = f[4].replaceAll("<[^>]*>", "").trim();
            i.desc = f[5].replaceAll("<[^>]*>", " ").replaceAll("\\s+", " ").trim();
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
        @Override public int getViewTypeCount() { return 2; }
        @Override public int getItemViewType(int i) { return data.get(i).id < 0 ? 1 : 0; }
        @Override public View getView(int pos, View old, ViewGroup parent) {
            final Item it = data.get(pos);
            if (it.id < 0) {
                TextView t = old != null ? (TextView) old : text("", 12, RED, true);
                t.setPadding(px(14), px(14), px(14), px(4));
                t.setText(it.name);
                return t;
            }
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
            ((TextView) c.getChildAt(0)).setText(it.count > 1 ? it.name + "  x" + it.count : it.name);
            TextView d = (TextView) c.getChildAt(1);
            d.setText(it.desc);
            d.setVisibility(it.desc.length() > 0 ? VISIBLE : GONE);
            TextView b = (TextView) r.getChildAt(1);
            final int a = action > 0 ? action : it.cat;
            b.setText(a == GUN ? "Usar" : it.count > 0 ? "Pegar +1" : "Pegar");
            b.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { act(a, it.id); } });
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
                v.setText(label(vals[p], normal));
                v.setTextColor(p == s.normal ? DIM : RED);
            }
            @Override public void onStartTrackingTouch(SeekBar b) {}
            @Override public void onStopTrackingTouch(SeekBar b) {}
        });
        v.setOnClickListener(new OnClickListener() { @Override public void onClick(View x) { s.bar.setProgress(s.normal); } });
        s.bar.setProgress(s.normal);
        sliders.add(s);
        to.addView(r);
    }

    static String label(float v, float normal) {
        String n = v == (int) v ? String.valueOf((int) v) : String.valueOf(v).replace('.', ',');
        return (normal == 0 ? "+" : "x") + n;
    }

    void toggle(LinearLayout to, String name, int id) {
        final Switch s = new Switch();
        s.id = id;
        LinearLayout r = row();
        r.setMinimumHeight(px(44));
        r.addView(text(name, 13, CREAM, false), new LinearLayout.LayoutParams(0, -2, 1));
        s.box = text("", 12, CREAM, true);
        s.box.setGravity(Gravity.CENTER);
        r.addView(s.box, new LinearLayout.LayoutParams(px(84), px(32)));
        r.setOnClickListener(new OnClickListener() { @Override public void onClick(View v) { flip(s, !s.on); } });
        switches.add(s);
        paint(s);
        to.addView(r);
    }

    void flip(Switch s, boolean on) { s.on = on; toggle(s.id, on); paint(s); }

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
