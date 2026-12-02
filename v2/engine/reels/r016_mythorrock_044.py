#!/usr/bin/env python3
"""Reel 016 -- MYTH OR ROCK #04: "Frosty crag: when does it crack most?" (Faktenbasis: Post #044, Frost-Cracking-
Fenster), Ablauf "offene_frage".

Fassung 1 vom 02.12.2026 nach PRODUKTION.md (Stand 16.11.2026, Kennzahlen-Regeln 5a), Vorlage r003 Fassung 6 (Musik,
Abspann, Lesezeit, Stempel MYTH), Zeiten wie r015 (Hook 1 kurz, Frage ab 1,05 s).
Hook 1 0-0,75 s: GEOCRIMPS + CLIMBING ab Frame 0, ein Kletterer greift an einer verschneiten Kalkwand die Schuppe
(Kreidewolke), "x GEOLOGY" schlaegt ein und die Wand klappt in ihren Kalk auf (Ziegel, Baenke). Links ein Thermometer
ohne Zahlen, die Saeule sinkt knapp unter den Gefrierpunkt. Das verraet die Antwort nicht.
Hook 2 ab 1,05 s: Formatlabel MYTH OR ROCK, Kontextzeile "FROSTY CRAG:" (Eisfarbe) ueber "WHEN DOES IT CRACK MOST?".
Raetsel ohne Vorwissen: jeder hat eine Meinung, welche Frostnacht den Fels mehr sprengt, und tippt auf die kaelteste.
Zug 1 (Zoom auf den Riss hinter der Schuppe, Isolinien-Welle, Ueberblendung in den Profilschnitt): Wassertropfen
wandern aus den Poren zum Riss und ins Eis, die Eislinse waechst, der Riss laeuft tiefer: "WATER FEEDS THE ICE."
Zug 2 (Wendung): das Thermometer faellt tief, Reif waechst, die Tropfen erstarren und bleiben stehen, das Eis waechst
nicht mehr: "BUT DEEP COLD STOPS IT."
Callback als naheliegende falsche Antwort: "THE COLDEST NIGHT?", Payoff: Stempel MYTH darauf (Akkordschlag);
Kamerafahrt zurueck an die Wand. Aufloesung: "MODERATE FROST.", der Bereich knapp unter null leuchtet am Thermometer,
die Saeule steigt dorthin zurueck, der Kletterer zieht einen Zug hoeher. Abspann LIKE & FOLLOW.
Fakten (v2/faktenbasis/044/sources.md): Eissegregation -- Wasser wandert zum Eis, das Eis waechst und sprengt
(Mayer et al. 2024); am wirksamsten in einem Temperaturfenster unter null, abhaengig vom Gestein (Mayer et al. 2024);
bei tieferer Kaelte sinkt die Durchlaessigkeit stark und die Wasserzufuhr versiegt, der Schaden faellt
(Rempel, Marshall & Roering 2016, Zeile vom 02.12.2026). Keine Zahl im Bild, kein Fenster als eine Zahl, keine Aussage,
wann Griffe ausbrechen.
Bildmittel (Abwechslungsregel, voriges Reel r015): Uebergang Zoom auf den Riss mit Isolinien-Welle und Ueberblendung
in den Profilschnitt, Kamerafahrt zurueck unter dem Stempel (r015: Kamerafahrt in die Weite, Lichtstreifen) |
Enthuellung Profilschnitt mit wachsender Eislinse und wandernden Tropfen, Thermometer faellt, Tropfen erstarren (r015:
Zeitreise rueckwaerts) | Payoff Stempel MYTH auf den Callback, Antwort gross mit Push-in, Bereich am Thermometer
leuchtet (r015: Chip B leuchtet, kein Stempel) | Musik G-Moll mit B-Dur-Aufloesung, 80 BPM (r015: Des-Dur 87 BPM).
Aufruf:  python3 r016_mythorrock_044.py --out ../../../reels --qc <Ordner>   (--stills 0,4.8 | --reach)
"""
import math, os, random, sys
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import outcrop as o
import motion as m
import reelkit as rk
import kletter as kl
from outcrop import C, P
from motion import X0, W, H, seg, seilzug, sturz, griff, lerp, put

# ------------------------------------------------------------------ Zeitplan (Kennzahlen-Regeln seit 17.11.2026)
EIN = 0.45
T_GRAB, T_GEO, T_OUT = 0.25, 0.45, 0.75                       # Hook 1 (kurz)
T_Q = 1.05                                                    # Hook 2: Formatlabel, Kontextzeile, Frage
T_HOOK = T_Q + 3.65                                           # Frage steht 3,65 s, dann Atempause
T_S2 = T_HOOK + 0.40                                          # Zug 1: Zoom auf den Riss, Welle, Profilschnitt
Z_IN = (T_S2, 0.80)
XF_IN = (T_S2 + 0.40, 0.45)                                   # Ueberblendung in den Profilschnitt
T1_IN = T_S2 + 0.80                                           # "WATER FEEDS THE ICE." erst nach der Fahrt
T1_OFF = T1_IN + 2.50
GROW = (T_S2 + 0.55, 3.10)                                    # Eislinse waechst, Riss laeuft tiefer
T_S3 = T1_OFF + 0.40                                          # Zug 2: "BUT DEEP COLD STOPS IT."
T2_OFF = T_S3 + 2.80
DROP = (T_S3 + 0.35, 1.00)                                    # Thermometer faellt tief
FREEZE = (T_S3 + 0.75, 0.70)                                  # Tropfen erstarren, Reif waechst
T_CALL = T2_OFF + 0.40                                        # Callback "THE COLDEST NIGHT?"
T_P = T_CALL + 2.05                                           # Payoff: Stempel MYTH (Callback hatte seine Lesezeit)
T_RISE = T_P - 0.90                                           # Akkord schwillt an, 0,15 s Stille
Z_OUT = (T_P + 0.75, 0.90)                                    # Kamerafahrt zurueck an die Wand (unter dem Stempel)
T_OFF2 = T_P + 2.10                                           # Callback und Stempel blenden aus
T_ANS = T_OFF2 + 0.35                                         # Aufloesung "MODERATE FROST."
BAND_IN = (T_ANS, 0.90)                                       # Saeule steigt in den Bereich knapp unter null
T_UP = (T_ANS + 0.60, 1.00)                                   # Kletterer zieht einen Zug hoeher
T_END = T_ANS + 2.45                                          # Abspann
DUR = T_END + rk.Outro.DUR

# ------------------------------------------------------------------ Farben und Wand (Nahansicht)
LIME, LIME_D, LIME_L = "#7C8790", "#56616A", "#A3ADB4"        # Kalk (blaugrau)
SNOW = "#E9F3F8"
ICE_C, WATER = C["ice"], C["water"]
GROUND = 1500
WALL = [(330, 870), (420, 846), (520, 858), (610, 834), (720, 842), (830, 822), (930, 836), (1010, 818), (1080, 826),
        (1080, GROUND), (330, GROUND), (318, 1300), (326, 1080)]
FLAKE = [(690, 1036), (770, 1028), (838, 1040), (850, 1120), (842, 1236), (760, 1244), (700, 1232), (694, 1130)]
CRACK = [(686, 1032), (770, 1023), (842, 1036), (855, 1120), (847, 1240)]   # Spalt hinter der Schuppe (oben, rechts)
CRK = (852, 1110)                                             # Zoom-Ziel: der Riss

# Griffe und Posen (Rueckenansicht)
H_L, H_R, H_L2 = (575, 1118), (760, 1030), (640, 975)
F_L, F_R, F_L2, F_R2 = (590, 1350), (700, 1340), (600, 1250), (660, 1262)
BACK = dict(sw=22, hw=13, eb=(-1, 1), kb=(1, -1))
POSE_START = dict(BACK, hip=(650, 1290), lean=-3, lh=H_L, rh=(700, 1180), lf=(585, 1372), rf=(690, 1366))
POSE_HANG = dict(BACK, hip=(665, 1222), lean=4, lh=H_L, rh=H_R, lf=F_L, rf=F_R)
POSE_SWING = dict(POSE_HANG, hip=(670, 1214), lean=6)
POSE_UP = dict(BACK, hip=(680, 1130), lean=2, lh=H_L2, rh=H_R, lf=F_L2, rf=F_R2)

# Thermometer (ohne Zahlen): Bildschirmposition, fest in allen Szenen
TX, T_TOP, T_BOT, BULB_R = 172, 900, 1340, 34
Y_ZERO = 975                                                  # Gefrierpunkt (Strich mit Schneeflocke)
Y_START, Y_MILD, Y_COLD = 925, 1040, 1300                     # Saeule: Hook-Beginn, maessiger Frost, tiefe Kaelte
BAND = (995, 1120)                                            # Bereich knapp unter null (leuchtet in der Aufloesung)

# Profilschnitt (Zug 1, Zug 2)
SURF = 830                                                    # Felsoberflaeche im Schnitt
CR_L0, CR_R0, TIP0 = 548, 740, (644, 1290)                    # Rissoeffnung oben, Rissspitze
EXT = [(644, 1290), (654, 1318), (642, 1346), (656, 1376), (645, 1406), (658, 1436), (649, 1470)]   # Riss laeuft tiefer
ICE_TOP, ICE_B0, ICE_B1 = 880, 960, 1175                      # Eislinse: oben, unten (Start / Ende von Zug 1)

# Tonart G-Moll mit B-Dur-Aufloesung (MIDI)
GM, GM9, EBMAJ7, CM7, BB, F_, D7, BBMAJ7 = (
    [55, 58, 62, 67], [55, 58, 62, 65, 69], [51, 55, 58, 62], [51, 55, 58, 60], [53, 58, 62, 65], [53, 57, 60, 65],
    [54, 57, 60, 62], [53, 57, 58, 62])
PENTA = [67, 70, 72, 74, 77, 79, 82]                          # G-Moll-Pentatonik ab G4


def ease(u):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, u)))


def climber_pose(t):
    if t < T_GRAB:
        return kl.lerp_pose(POSE_START, POSE_SWING, seilzug(seg(t, 0.0, T_GRAB)))
    if t < T_UP[0]:
        u = seg(t, T_GRAB, 0.3)
        p = kl.lerp_pose(POSE_SWING, POSE_HANG, ease(u))
        if u >= 1:                                              # haengt, atmet, pendelt leicht
            w = math.sin(2 * math.pi * (t - T_GRAB - 0.3) / 2.6)
            p = dict(p, hip=(p["hip"][0] + 3.5 * w, p["hip"][1] + 1.5 * abs(w)), lean=p["lean"] + 1.3 * w)
        return p
    u = seg(t, *T_UP)
    p = kl.lerp_pose(POSE_HANG, POSE_UP, ease(u))
    if u >= 1:
        w = math.sin(2 * math.pi * (t - T_UP[0] - T_UP[1]) / 2.8)
        p = dict(p, hip=(p["hip"][0] + 2 * w, p["hip"][1] + 1.5 * abs(w)), lean=p["lean"] + 0.8 * w)
    return p


def reach_check():
    c = kl.Climber(scale=1.0, width=18.0, torso_w=36.0)
    out = {}
    for name, p in (("start", POSE_START), ("hang", POSE_HANG), ("swing", POSE_SWING), ("up", POSE_UP)):
        j = c.joints(p)
        out[name] = round(max(math.hypot(j[k][0] - p[k][0], j[k][1] - p[k][1]) for k in ("lh", "rh", "lf", "rf")), 2)
    return out


def level(t):
    """Hoehe der Thermometersaeule (y; kleiner = waermer)."""
    y = lerp(Y_START, Y_MILD, ease(seg(t, 0.0, 1.0)))
    y = lerp(y, Y_COLD, ease(seg(t, *DROP)))
    y = lerp(y, Y_MILD, ease(seg(t, *BAND_IN)))
    if t >= T_ANS + 0.9:                                        # leichtes Atmen in der Haltezeit
        y += 4 * math.sin(2 * math.pi * (t - T_ANS - 0.9) / 1.8)
    return y


def snow(f, t, y0=790, y1=1480, n=34, seed=44, speed=1.0, alpha=170):
    dr = ImageDraw.Draw(f); rnd = random.Random(seed)
    for _ in range(n):
        x0 = rnd.uniform(260, 1060); ph = rnd.uniform(0, 1); sp = rnd.uniform(45, 85) * speed; r = rnd.uniform(1.6, 3.2)
        y = y0 + ((ph * (y1 - y0) + sp * t) % (y1 - y0))
        x = x0 + 14 * math.sin(t * 0.9 + x0)
        dr.ellipse([x - r, y - r, x + r, y + r], fill=o.rgb(SNOW, alpha))


# ------------------------------------------------------------------ Zeichnen
def draw_wall(im):
    d = ImageDraw.Draw(im)
    o.contour_field(im, 860, 640, n=8, r0=120, step=60, alpha=60)
    d.rectangle([P(0, GROUND - 4), P(W, H)], fill=o.rgb("#2A3238"))
    d.polygon([P(x, y) for x, y in WALL], fill=o.rgb(LIME))
    rnd = random.Random(12)
    for k, yb in enumerate(range(930, GROUND, 74)):            # Baenke
        d.line([P(x, yb + 5 * math.sin(x / 140 + k)) for x in range(334, 1080, 16)], fill=o.rgb(LIME_D, 170), width=int(3 * o.S))
    for _ in range(70):                                          # kurze Kluefte
        x = rnd.uniform(350, 1060); y = rnd.uniform(900, GROUND - 60)
        d.line([P(x, y), P(x + rnd.uniform(-5, 5), y + 60)], fill=o.rgb(LIME_D, 110), width=int(2 * o.S))
    for _ in range(500):                                         # Poren
        x = rnd.uniform(340, 1070); y = rnd.uniform(880, GROUND - 10); r = rnd.uniform(1.0, 2.2)
        d.ellipse([P(x - r, y - r), P(x + r, y + r)], fill=o.rgb(LIME_D, 160))
    d.line([P(x, y) for x, y in WALL[:9]], fill=o.rgb(SNOW), width=int(10 * o.S), joint="curve")   # Schnee auf der Kante
    d.polygon([P(*q) for q in FLAKE], fill=o.rgb("#87929B"))     # Schuppe
    d.line([P(*q) for q in CRACK], fill=o.rgb(C["obsidian"]), width=int(8 * o.S), joint="curve")
    d.line([P(x - 2, y + 2) for x, y in CRACK], fill=o.rgb(C["slate"], 150), width=int(2 * o.S), joint="curve")
    for k in range(14):                                          # Reif im Spalt
        q = CRACK[min(4, k // 3)]; x = q[0] + rnd.uniform(-6, 6); y = q[1] + rnd.uniform(-6, 6) + (k % 3) * 20
        d.ellipse([P(x - 1.8, y - 1.8), P(x + 1.8, y + 1.8)], fill=o.rgb(SNOW, 200))
    for (hx, hy), w_ in ((H_L, 40), (H_L2, 40), (F_L, 32), (F_R, 32), (F_L2, 30), (F_R2, 30)):
        d.rectangle([P(hx - w_ / 2, hy + 4), P(hx + w_ / 2, hy + 11)], fill=o.rgb(LIME_D))
        d.line([P(hx - w_ / 2, hy + 3), P(hx + w_ / 2, hy + 3)], fill=o.rgb(LIME_L), width=int(3 * o.S))
    d.rectangle([P(0, GROUND - 4), P(W, GROUND + 18)], fill=o.rgb(SNOW, 235))   # Schnee am Boden
    kl.crash_pad(im, 470, 820, GROUND + 6, h=40)


def crack_x(y):
    """Rissflanken im Profilschnitt (links, rechts) bei y."""
    u = max(0.0, min(1.0, (y - SURF) / (TIP0[1] - SURF)))
    return lerp(CR_L0, TIP0[0], u), lerp(CR_R0, TIP0[0], u)


def draw_profile(im):
    d = ImageDraw.Draw(im)
    o.contour_field(im, 820, 560, n=7, r0=110, step=56, alpha=55)
    xs = list(range(-20, 1101, 20))
    surf = lambda x: SURF + 6 * math.sin(x / 90.0)
    left = [(x, surf(x)) for x in xs if x <= CR_L0] + [(CR_L0, SURF)]
    right = [(CR_R0, SURF)] + [(x, surf(x)) for x in xs if x >= CR_R0]
    ys = list(range(SURF, TIP0[1] + 1, 10))
    poly_l = left + [crack_x(y)[0:1] + (y,) for y in ys] + [(TIP0[0], 1500), (-20, 1500)]
    poly_r = right + [(1100, 1500), (TIP0[0], 1500)] + [(crack_x(y)[1], y) for y in ys[::-1]]
    for poly in (poly_l, poly_r):
        d.polygon([P(x, y) for x, y in poly], fill=o.rgb(LIME))
    mask = Image.new("L", im.size, 0); dm = ImageDraw.Draw(mask)
    for poly in (poly_l, poly_r):
        dm.polygon([P(x, y) for x, y in poly], fill=255)
    pat = o._pattern_layer(im.size, "limestone", LIME_L, seed=5, scale=1.2)
    a = np.asarray(pat.getchannel("A"), np.float32) * 0.30 * (np.asarray(mask, np.float32) / 255)
    pat.putalpha(Image.fromarray(a.astype(np.uint8))); im.alpha_composite(pat)
    rnd = random.Random(7)
    for _ in range(420):                                         # Poren
        x = rnd.uniform(0, 1080); y = rnd.uniform(SURF + 20, 1490)
        l, r = crack_x(y)
        if l - 8 < x < r + 8:
            continue
        rr = rnd.uniform(1.4, 3.0)
        d.ellipse([P(x - rr, y - rr), P(x + rr, y + rr)], fill=o.rgb(LIME_D, 200))
    d.rectangle([P(-20, SURF - 14), P(CR_L0 - 2, SURF + 2)], fill=o.rgb(SNOW, 235))   # Schnee oben
    d.rectangle([P(CR_R0 + 2, SURF - 14), P(1100, SURF + 2)], fill=o.rgb(SNOW, 235))
    d.line([P(CR_L0, SURF)] + [P(crack_x(y)[0], y) for y in ys], fill=o.rgb(LIME_D), width=int(4 * o.S))
    d.line([P(CR_R0, SURF)] + [P(crack_x(y)[1], y) for y in ys], fill=o.rgb(LIME_D), width=int(4 * o.S))
    d.rectangle([P(0, 1500), P(W, H)], fill=o.rgb(C["obsidian"]))


class Reel(rk.ReelBase):
    DUR = DUR

    def __init__(self):
        super().__init__()
        self.rail = rk.Rail(2)
        self.outro = rk.Outro()
        self.rails = [rk.rail_sprite(k, 2) for k in range(3)] + [rk.rail_sprite(2, 2, logo_on=True)]
        self.hook1 = rk.Hook1(t_grab=T_GRAB, t_geo=T_GEO, t_out=T_OUT)
        self.climber = kl.Climber(scale=1.0, width=18.0, torso_w=36.0)
        # ---- Texte
        self.label = m.text_sprite("MYTH OR ROCK", X0, rk.FORMAT_Y, "stencil", 40, C["slate"], tracking=0.12)
        self.hook_kick = m.text_sprite("FROSTY CRAG:", X0, rk.HOOK_Y, "display", 96, ICE_C)
        self.hook, _ = m.lines_sprite(["WHEN DOES IT", "CRACK MOST?"], rk.HOOK_Y + 112, size=136)
        self.text1, _ = m.lines_sprite(["WATER FEEDS", "THE ICE."], 352, role="display_xb", size=118)
        self.text2, _ = m.lines_sprite(["BUT DEEP COLD", "STOPS IT."], 352, role="display_xb", size=118)
        self.call, _ = m.lines_sprite(["THE COLDEST", "NIGHT?"], 352, role="display_xb", size=118)
        self.answer, _ = m.lines_sprite(["MODERATE", "FROST."], 352, size=170)
        self.stamp = self.make_stamp(735, 565, -7)
        self.stamp.text = "MYTH"                                  # fuer die Lesezeit-Pruefung
        # ---- Szenen
        self.bg_wall = m.background(draw_wall)
        self.bg_prof = m.background(draw_profile)
        self.geo = kl.GeoReveal(WALL, "limestone", H_R[0], H_R[1], color=LIME_L, pat_alpha=150,
                                beds=[[(x, yb) for x in range(330, 1081, 30)] for yb in range(930, GROUND, 74)], seed=3)
        rnd = random.Random(16)
        self.dots = []                                           # Wasser: aus den Poren zum Riss und hinauf ins Eis
        for k in range(12):
            side = -1 if k % 2 == 0 else 1
            y0 = rnd.uniform(1060, 1300)
            dist = rnd.uniform(90, 300)
            self.dots.append((side, y0, dist, rnd.uniform(0, 1), rnd.uniform(1.7, 2.3)))
        self.frost = [(rnd.uniform(40, 1060), rnd.uniform(SURF + 30, 1480), rnd.uniform(0, 1), rnd.uniform(5, 9))
                      for _ in range(70)]

    @staticmethod
    def make_stamp(cx, cy, angle):
        s = o.S; f1 = o.font("stencil", 96); t1 = "MYTH"
        w1 = f1.getlength(t1); bw = int(w1 + 2 * 34 * s); bh = int((96 + 2 * 26) * s)
        im = Image.new("RGBA", (bw + 40 * s, bh + 40 * s), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
        ox, oy = 20 * s, 20 * s; col = o.rgb(C["magnesia"])
        d.rounded_rectangle([ox, oy, ox + bw, oy + bh], radius=14 * s, outline=col, width=6 * s)
        d.text((ox + bw / 2, oy + bh / 2 + 4 * s), t1, font=f1, fill=col, anchor="mm")
        rng = np.random.default_rng(6)
        a = np.asarray(im.getchannel("A"), np.float32)
        noise = np.asarray(Image.fromarray((rng.random(a.shape) * 255).astype(np.uint8)).resize(im.size), np.float32) / 255
        a *= np.clip(1.4 - noise * 1.05, 0.3, 1.0)
        im.putalpha(Image.fromarray(a.astype(np.uint8)))
        im = im.rotate(angle, resample=Image.BICUBIC, expand=True)
        small = im.resize((im.width // s, im.height // s), Image.LANCZOS)
        return m.Sprite(small, int(cx - small.width / 2), int(cy - small.height / 2))

    # -------------------------------------------------------------- Thermometer (Bildschirm-Overlay)
    def thermo(self, f, t):
        y_lvl = level(t)
        band = seg(t, *BAND_IN)
        cold = ease(seg(t, *DROP)) * (1 - ease(seg(t, *BAND_IN)))

        def draw(d, X, Y):
            S = o.S
            d.rounded_rectangle([X(TX - 62), Y(T_TOP - 46), X(TX + 76), Y(T_BOT + BULB_R + 30)], radius=int(26 * S),
                                fill=o.rgb(C["obsidian"], 205), outline=o.rgb(C["line"]), width=int(2 * S))
            if band > 0:                                         # Bereich knapp unter null leuchtet
                g = int(70 + 60 * math.sin(math.pi * min(1.0, band * 1.2)))
                d.rounded_rectangle([X(TX - 34), Y(BAND[0]), X(TX + 34), Y(BAND[1])], radius=int(12 * S),
                                    fill=o.rgb(C["bio"], int(g * band)), outline=o.rgb(C["bio"], int(255 * band)),
                                    width=int(4 * S))
            d.rounded_rectangle([X(TX - 16), Y(T_TOP - 16), X(TX + 16), Y(T_BOT + 10)], radius=int(16 * S),
                                fill=o.rgb(C["graphite"]), outline=o.rgb(C["slate"]), width=int(3 * S))
            for k, yy in enumerate(range(T_TOP + 20, T_BOT, 40)):      # Teilstriche ohne Zahlen
                d.line([X(TX - 28), Y(yy), X(TX - 18 + (0 if k % 2 else 4)), Y(yy)], fill=o.rgb(C["slate"]), width=int(2 * S))
            d.line([X(TX - 40), Y(Y_ZERO), X(TX + 22), Y(Y_ZERO)], fill=o.rgb(C["magnesia"]), width=int(3 * S))
            sx, sy, r = TX + 46, Y_ZERO, 13                          # Schneeflocke am Gefrierpunkt
            for a in range(3):
                ang = math.pi * a / 3
                d.line([X(sx - r * math.cos(ang)), Y(sy - r * math.sin(ang)), X(sx + r * math.cos(ang)), Y(sy + r * math.sin(ang))],
                       fill=o.rgb(ICE_C), width=int(3 * S))
            col = o.rgb(WATER) if cold < 0.5 else o.rgb(ICE_C)
            d.rounded_rectangle([X(TX - 8), Y(y_lvl), X(TX + 8), Y(T_BOT + 12)], radius=int(8 * S), fill=col)
            d.ellipse([X(TX - BULB_R), Y(T_BOT + 12 - BULB_R + 20), X(TX + BULB_R), Y(T_BOT + 12 + BULB_R + 20)],
                      fill=col, outline=o.rgb(C["slate"]), width=int(3 * S))
        put(f, rk.region(TX - 64, T_TOP - 48, TX + 78, T_BOT + BULB_R + 34, draw))

    # -------------------------------------------------------------- Welten
    def wall_world(self, t):
        f = self.bg_wall.copy()
        u = seilzug(seg(t, T_GEO, 0.5))
        if u > 0 and t < T_OUT + 0.45:
            self.geo.put(f, u, fade=1 - seg(t, T_OUT, 0.45))
        snow(f, t)
        put(f, self.climber.sprite(climber_pose(t)))
        kl.chalk_puff(f, t, T_GRAB, H_R[0], H_R[1] - 4, seed=11)
        kl.chalk_puff(f, t, T_UP[0] + T_UP[1] - 0.15, H_L2[0], H_L2[1] - 4, seed=15, size=0.8)
        return f

    def prof_world(self, t):
        f = self.bg_prof.copy()
        dr = ImageDraw.Draw(f)
        g = ease(seg(t, *GROW))
        fr = ease(seg(t, *FREEZE))
        n = 1 + int(round(g * (len(EXT) - 1)))                  # Riss laeuft tiefer
        if n >= 2:
            dr.line(EXT[:n], fill=o.rgb(C["obsidian"]), width=7, joint="curve")
            dr.line([(x - 1, y) for x, y in EXT[:n]], fill=o.rgb(C["slate"], 160), width=2)
        ice_b = lerp(ICE_B0, ICE_B1, g)
        # Wasserfilm an den Rissflanken unter dem Eis
        film = [crack_x(y) for y in range(int(ice_b), TIP0[1] + 1, 8)]
        if len(film) > 1:
            col = o.rgb(WATER, int(220 * (1 - fr))) if fr < 1 else None
            if col:
                ys = list(range(int(ice_b), TIP0[1] + 1, 8))
                dr.line([(l + 2, y) for (l, _), y in zip(film, ys)], fill=col, width=5)
                dr.line([(r - 2, y) for (_, r), y in zip(film, ys)], fill=col, width=5)
        # Eislinse
        ys = list(range(ICE_TOP, int(ice_b) + 1, 6))
        poly = [(crack_x(y)[0] + 1, y) for y in ys] + [(crack_x(y)[1] - 1, y) for y in ys[::-1]]
        if len(poly) > 2:
            dr.polygon(poly, fill=o.rgb(ICE_C, 235))
            for k in range(1, 5):                                # Anwachslinien im Eis
                yy = ICE_TOP + (ice_b - ICE_TOP) * k / 5
                l, r = crack_x(yy)
                dr.line([(l + 3, yy), (r - 3, yy)], fill=o.rgb("#FFFFFF", 160), width=2)
            dr.line([(crack_x(ice_b)[0], ice_b), (crack_x(ice_b)[1], ice_b)], fill=o.rgb("#FFFFFF"), width=3)
        # Wassertropfen: aus den Poren zur Rissflanke, dann am Film hinauf ins Eis; erstarren in Zug 2
        tf = min(t, FREEZE[0] + 0.25)
        for side, y0, dist, ph, per in self.dots:
            p = ((tf - GROW[0]) / per + ph) % 1.0 if tf >= GROW[0] - per else None
            if p is None:
                continue
            y_in = max(ice_b + 20, y0)
            xw = crack_x(y_in)[0 if side < 0 else 1]
            if p < 0.6:
                q = ease(p / 0.6)
                x = lerp(xw + side * dist, xw - side * 3, q); y = lerp(y0, y_in, q * 0.3) if y0 > y_in else y_in
            else:
                q = ease((p - 0.6) / 0.4)
                y = lerp(y_in, ice_b, q); x = crack_x(y)[0 if side < 0 else 1] - side * 3
            a = 1.0 if p < 0.9 else (1 - p) / 0.1
            rr = 9.0 - 2.0 * fr
            colw = tuple(int(lerp(c1, c2, fr)) for c1, c2 in zip(o.rgb(WATER)[:3], o.rgb("#FFFFFF")[:3]))
            dr.ellipse([x - rr, y - rr * 1.15, x + rr, y + rr], fill=colw + (int(240 * a),))
            if fr > 0.5:                                        # Reifkristall am erstarrten Tropfen
                for k in range(3):
                    ang = math.pi * k / 3
                    dr.line([(x - 9 * math.cos(ang), y - 9 * math.sin(ang)), (x + 9 * math.cos(ang), y + 9 * math.sin(ang))],
                            fill=o.rgb("#FFFFFF", int(200 * (fr - 0.5) * 2 * a)), width=2)
        if fr > 0:                                              # Reif breitet sich aus
            for x, y, ph, r in self.frost:
                v = max(0.0, min(1.0, (fr * 1.3 - ph * 0.3)))
                if v <= 0:
                    continue
                for k in range(3):
                    ang = math.pi * k / 3 + ph
                    dr.line([(x - r * v * math.cos(ang), y - r * v * math.sin(ang)), (x + r * v * math.cos(ang), y + r * v * math.sin(ang))],
                            fill=o.rgb(ICE_C, int(150 * v)), width=2)
        snow(f, t, y0=600, y1=SURF - 10, n=22, seed=45, speed=1.0 + 0.8 * ease(seg(t, *DROP)))
        return f

    # -------------------------------------------------------------- Frames
    def frame(self, t):
        if t >= T_END:
            return self.outro.frame(t, T_END), 45
        if t < T_S2:                                             # Szene 1: Hook 1, Hook 2
            f = m.zoomed(self.wall_world(t), 1 + 0.03 * ease(seg(t, 0, T_S2)), 700, 1150)
            self.thermo(f, t)
            put(f, self.rails[0])
            self.hook1.draw(f, t, hook_bis=T_HOOK)
            u = seilzug(seg(t, T_Q, EIN))
            fade = 1 - seg(t, T_HOOK, 0.2)
            if u > 0:
                put(f, self.label, dx=lerp(-30, 0, u), op=u * fade)
                put(f, self.hook_kick, dx=lerp(-40, 0, u), op=u * fade)
                put(f, self.hook, dx=lerp(-40, 0, u), op=u * fade)
            return f, 51
        if t < Z_OUT[0] + Z_OUT[1]:                             # Szene 2: Profilschnitt (Zug 1, Zug 2, Callback, Stempel)
            zi = ease(seg(t, *Z_IN)); xf = ease(seg(t, *XF_IN))
            zo = ease(seg(t, *Z_OUT))
            push = 1.0 + 0.04 * ease(seg(t, XF_IN[0] + XF_IN[1], Z_OUT[0] - XF_IN[0] - XF_IN[1]))
            prof = m.zoomed(self.prof_world(t), push, 644, 1050)
            if xf < 1 or zo > 0:
                s = lerp(1.03, 2.2, zi) if zo <= 0 else lerp(2.2, 1.0, zo)
                wall = m.zoomed(self.wall_world(t), s, *CRK)
                mix = xf if zo <= 0 else 1 - min(1.0, zo / 0.45)
                f = Image.blend(wall, prof, max(0.0, min(1.0, mix)))
            else:
                f = prof
            if 0 < seg(t, T_S2 + 0.3, 0.6) < 1:
                put(f, rk.wave(seg(t, T_S2 + 0.3, 0.6), cx=644, cy=1050))
            self.thermo(f, t)
            put(f, self.rails[3] if t >= T_P else (self.rails[1] if t < T_S3 else self.rails[2]))
            self.rail.pop(f, t, 0, T_S2); self.rail.pop(f, t, 1, T_S3)
            v = seilzug(seg(t, T1_IN, EIN))
            put(f, self.text1, dx=lerp(-40, 0, v), op=v * (1 - seg(t, T1_OFF, 0.25)))
            v = seilzug(seg(t, T_S3, EIN))
            put(f, self.text2, dx=lerp(-40, 0, v), op=v * (1 - seg(t, T2_OFF, 0.25)))
            self._call_stamp(f, t)
            return f, 52
        f = m.zoomed(self.wall_world(t), 1.0 + 0.04 * ease(seg(t, Z_OUT[0] + Z_OUT[1], T_END - Z_OUT[0] - Z_OUT[1])),
                     700, 1150)                                  # Szene 3: zurueck an der Wand, Aufloesung
        self.thermo(f, t)
        put(f, self.rails[3])
        self._call_stamp(f, t)
        v = seg(t, T_ANS, 0.3)
        if v > 0:
            put(f, self.answer, op=min(1, v * 2), scale=lerp(1.18, 1.0, seilzug(v)), anchor=(X0, 352))
        return f, 53

    def _call_stamp(self, f, t):
        out = 1 - seg(t, T_OFF2, 0.25)
        v = seilzug(seg(t, T_CALL, EIN))
        if v > 0 and out > 0:
            put(f, self.call, dx=lerp(-30, 0, v), op=v * out)
        u = seg(t, T_P, 0.3)
        if u > 0 and out > 0:
            self.rail.logo_pop(f, t, T_P)
            put(f, self.stamp, op=min(1, u * 3) * out, scale=lerp(1.65, 1.0, griff(u)) if u < 1 else 1.0)
            rk.dust(f, t, T_P + 0.18, (self.stamp.x + 30, self.stamp.y + 30, self.stamp.x + self.stamp.w - 30,
                                       self.stamp.y + self.stamp.h - 30), seed=78)


# ------------------------------------------------------------------ Ton: Musik in G-Moll / B-Dur, 80 BPM
def sound_events(b):
    """Frage offen auf Gm9 und Esmaj7, Zug 1 bewegt in B-Dur (Tropfen als steigende Toene der G-Moll-Pentatonik, wenn
    sie das Eis erreichen), Zug 2 fallend in G-Moll (Thermometer faellt), Erstarren als Flaeche auf Cm7, Callback ruhig,
    Steigerung auf D7, Stempel als Akkordschlag in G-Moll, Aufloesung nach B-Dur, Klanglogo in B."""
    h1 = rk.Hook1(t_grab=T_GRAB, t_geo=T_GEO, t_out=T_OUT)
    b.hook1(h1, akkord=GM9, bassnote=43)
    b.musik([
        (T_Q - 0.1, T_Q + 1.9, GM9, 43, "ruhig"),                 # Frage: offen
        (T_Q + 1.9, T_HOOK, EBMAJ7, 39, "ruhig"),
        (T_HOOK, T_S2, CM7, 36, "flaeche"),                       # Atempause, Zoom
        (T_S2, T1_OFF, BB, 46, "bewegt"),                         # Zug 1: Wasser naehrt das Eis
        (T1_OFF, T_S3, F_, 41, "flaeche"),
        (T_S3, FREEZE[0] + FREEZE[1], GM, 43, "fallend"),         # Zug 2: Thermometer faellt
        (FREEZE[0] + FREEZE[1], T_CALL, CM7, 36, "flaeche"),      # erstarrt: still
        (T_CALL, T_RISE, EBMAJ7, 39, "ruhig"),                    # "THE COLDEST NIGHT?"
        (T_RISE, T_P - 0.15, D7, 38, "steigend"),                 # Steigerung, dann 0,15 s Stille
        (T_P, T_ANS, GM, 43, "flaeche"),                          # Stempel: verdauen, Kamerafahrt zurueck
        (T_ANS, T_ANS + 1.2, EBMAJ7, 39, "ruhig"),                # Aufloesung ...
        (T_ANS + 1.2, T_END, BB, 46, "ruhig"),                    # ... nach B-Dur aufgeloest
    ], bpm=80.0, gain=-12.0)
    b.musik([(T_END, DUR, BB, 46, "flaeche")], bpm=80.0, gain=-16.0)
    b.ton("schwelle", Z_IN[0], -14.0, "zoom", akkord=CM7, dauer=Z_IN[1])
    b.ton("zupf", T_S2, -14.0, "bohrhaken", m=79, dauer=0.9)
    b.ton("zupf", T1_IN, -13.0, "text1", m=74, dauer=1.0)
    for k in range(6):                                            # Tropfen erreichen das Eis: steigende Toene
        b.ton("zupf", GROW[0] + 0.4 + 0.45 * k, -18.0, "tropfen", m=PENTA[k % 6], dauer=0.7, pan=0.3 * ((k % 3) - 1))
    b.klang("crunch", GROW[0] + GROW[1] * 0.55, -27.0, "riss-waechst", seed=5)
    b.ton("zupf", T_S3, -14.0, "bohrhaken", m=82, dauer=0.9)
    for k in range(4):                                            # Thermometer faellt: fallende Toene
        b.ton("zupf", DROP[0] + 0.22 * k, -17.0, "kaelte", m=PENTA[5 - k], dauer=0.8, pan=0.25 * ((k % 3) - 1))
    b.synth("whoosh", DROP[0], -24.0, "kaelte", dur=0.9, seed=8)
    b.ton("zupf", T_CALL, -10.0, "frage", m=70, dauer=0.9)       # Frage: steigende Quarte
    b.ton("zupf", T_CALL + 0.2, -10.0, "frage", m=75, dauer=1.2)
    b.ton("schwelle", T_RISE, -8.0, "steigerung", akkord=D7, dauer=T_P - 0.15 - T_RISE)
    b.klang("sub_hit", T_P - 0.01, -11.0, "payoff-einschlag", f0=78.0, f1=36.0)
    b.ton("akzent", T_P, -4.0, "payoff", akkord=GM, bassnote=43)
    b.klang("thud", T_P + 0.16, -10.0, "stempel", seed=8)
    b.ton("schwelle", Z_OUT[0], -16.0, "kamerafahrt", akkord=EBMAJ7, dauer=Z_OUT[1])
    for k, note in enumerate((70, 74, 77)):                       # Bereich am Thermometer leuchtet
        b.ton("zupf", T_ANS + 0.1 + 0.18 * k, -12.0, "aufloesung", m=note, dauer=1.0, pan=0.25 * (k - 1))
    b.klang("chalk_slap", T_UP[0] + T_UP[1] - 0.15, -12.0, "griff", seed=2)
    b.klanglogo(T_END + 0.3, tonika=58, gain=-7.0)
    b.ton("zupf", T_END + 1.3, -12.0, "herz", m=74, dauer=1.2)


cover_t = round(T_Q + 0.85, 2)
META = dict(
    slug="2026-12-04_mythorrock-04", dur_range=[16.0, 22.0], payoff_t=T_P, abspann_ab=T_END,
    title="GeoCrimps r016 MYTH OR ROCK #04 (Offene Frage), Fassung 1", ablauf="offene_frage",
    hook1_bis=T_OUT, hook_ab=T_Q, hook_bis=T_HOOK, weitere_fragen=[[T_CALL, T_OFF2]], cover_t=cover_t,
    on_screen=["MYTH OR ROCK", "FROSTY CRAG:", "WHEN DOES IT CRACK MOST?", "WATER FEEDS THE ICE.",
               "BUT DEEP COLD STOPS IT.", "THE COLDEST NIGHT?", "MYTH", "MODERATE FROST.", rk.Outro.CTA],
    labels=[],
    verdauen=["MYTH", "MODERATE FROST."],
    qc_times=[0.0, T_GRAB, T_GEO, 0.9, cover_t, round(T_HOOK - 0.2, 2), round(Z_IN[0] + 0.5, 2),
              round(T1_IN + 1.0, 2), round(T1_OFF - 0.2, 2), round(DROP[0] + 0.6, 2), round(T2_OFF - 0.2, 2),
              round(T_P - 0.3, 2), round(T_P + 0.6, 2), round(Z_OUT[0] + 0.5, 2), round(T_ANS + 1.2, 2),
              round(T_END - 0.1, 2), round(T_END + 2.0, 2)],
    marks=[(0, "Hook 1"), (T_GRAB, "Griff"), (T_GEO, "x GEOLOGY"), (T_Q, "Hook 2"), (T_S2, "Zug 1 Riss"),
           (T_S3, "Zug 2 Kaelte"), (T_CALL, "Callback"), (T_P, "PAYOFF"), (Z_OUT[0], "zurueck"),
           (T_ANS, "Aufloesung"), (T_END, "Abspann")])

if __name__ == "__main__":
    if "--reach" in sys.argv:
        print(reach_check()); sys.exit(0)
    rk.run(Reel, sound_events, META)
