#!/usr/bin/env python3
"""Reel 015 -- WHODUNIT #04: "Granite on limestone: who moved this boulder?" (Faktenbasis: Post #037, Erratiker),
Ablauf "quiz".

Fassung 1 vom 29.11.2026 nach PRODUKTION.md (Stand 16.11.2026, Kennzahlen-Regeln 5a), Vorlage r003 Fassung 6 (Musik,
Abspann, Lesezeit), Quiz-Chips wie r013 (ohne Zeile "YOUR GUESS?"), Zeiten wie r014 (Hook 1 kurz, Frage ab 1,05 s).
Hook 1 0-0,75 s: GEOCRIMPS + CLIMBING ab Frame 0, ein Kletterer greift eine Leiste an einem grossen Block (Kreidewolke),
"x GEOLOGY" schlaegt ein und das Gestein klappt auf: der Block in Granit (Kreuze), der Boden darunter in Kalk (Ziegel).
Das zeigt die Spur (falsches Gestein), nicht den Taeter.
Hook 2 ab 1,05 s: Formatlabel WHODUNIT, Kontextzeile "GRANITE ON LIMESTONE:" (Granitfarbe) ueber "WHO MOVED THIS
BOULDER?"; ab 3,65 s drei Chips A RIVER / B ICE / C LANDSLIDE, dann Rate-Pause (pulsende Chips, Countdown 1,45 s).
Raetsel ohne Vorwissen: jeder sieht, dass Block und Boden verschieden aussehen, und kann den Taeter raten.
Zug 1 (Kamerafahrt zurueck, 0,9 s): weite Kalkebene, kein Hang darueber, ganz hinten ein Granitgebirge:
"NO GRANITE NEARBY."
Zug 2 (Zeitreise rueckwaerts): "REWIND…", der Kletterer verblasst, ein Gletscher waechst vom Gebirge ueber die Ebene,
wird dicker und hebt den Block an, der Block faehrt auf dem Eis zurueck bis an den Fuss des Granitgebirges.
Payoff: Chip B leuchtet unter "ICE DID IT." (Akkordschlag), Block und Gebirge zeigen dieselbe Signatur.
Fazit (Lichtstreifen zurueck ins Heute): der Kletterer steigt oben auf den Block aus: "ICE MELTED. BOULDER STAYED."
Kein Stempel. Abspann LIKE & FOLLOW.
Fakten (v2/faktenbasis/037/sources.md): Erratiker = vom Gletscher transportierter Block aus anderem Gestein als der
Untergrund; Aufnahme durch Sturz von den Talflanken auf das Eis (supraglazial) oder vom Bett; Transport oft Zehner,
teils Hunderte Kilometer; wenn das Eis schmilzt, bleibt der Block liegen. Beispiel Granit auf Kalk: Pierre-a-Bot
(Neuchatel), Mont-Blanc-Granit auf jurassischem Kalk, rund 100 km (Worsley 2024, Zeile vom 29.11.2026). Kein Ortsname
und keine Zahl im Bild.
Bildmittel (Abwechslungsregel, voriges Reel r014): Uebergang Kamerafahrt zurueck (Zoom heraus) und Lichtstreifen (r014:
Lupenkreis-Sprung) | Enthuellung Zeitreise rueckwaerts, Gletscher waechst und traegt den Block zur Quelle (r014:
Massstabssprung, Schnitt durch ein Korn) | Payoff Chip B leuchtet, Antwort gross mit Push-in, gleiche Signatur an
Block und Quelle (r014: kein Chip, Saum leuchtet) | Musik Des-Dur mit B-Moll-Flaechen, 87 BPM (r014: H-Moll 77 BPM).
Aufruf:  python3 r015_whodunit_037.py --out ../../../reels --qc <Ordner>   (--stills 0,4.8 | --reach)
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
T_CHIPS = T_Q + 2.6                                           # drei Chips, je 0,3 s versetzt
T_GUESS = T_CHIPS + 1.05                                      # Rate-Pause: Chips pulsen, Countdown
T_HOOK = T_GUESS + 1.45                                       # Ende der Rate-Pause, alles blendet aus
T_S2 = T_HOOK + 0.40                                          # Zug 1: Kamerafahrt zurueck
Z_OUT = (T_S2, 0.9)
T1_IN = T_S2 + 0.95                                           # "NO GRANITE NEARBY." erst nach der Fahrt
T1_OFF = T1_IN + 2.15
T_S3 = T1_OFF + 0.40                                          # Zug 2: "REWIND…"
T2_OFF = T_S3 + 1.95
RW_ICE = (T_S3 + 0.30, 1.10)                                  # Gletscher waechst von rechts ueber die Ebene
RW_THICK = (T_S3 + 1.20, 0.80)                                # Eis wird dicker, hebt den Block an
RW_RIDE = (T_S3 + 1.95, 1.40)                                 # Block faehrt auf dem Eis zurueck zur Quelle
T_RISE = T_S3 + 2.45                                          # Akkord schwillt an, 0,15 s Stille
T_P = T_S3 + 3.50                                             # Payoff: Chip B, "ICE DID IT."
T_ANS_OFF = T_P + 2.80
T_S5 = T_ANS_OFF + 0.10                                       # Lichtstreifen zurueck ins Heute
SWEEP = 0.85
T_FAZ = T_S5 + 0.50                                           # Fazit
T_TOP = (T_FAZ + 0.75, 1.1)                                   # Kletterer steigt oben aus
T_END = T_FAZ + 3.25                                          # Abspann
DUR = T_END + rk.Outro.DUR

# ------------------------------------------------------------------ Welt (Koordinaten = Nahansicht)
GROUND = 1400
BC = (685, 1180)                                              # Blockmitte
BRX, BRY = 330, 226
GRAN, GRAN_D, GRAN_L = "#B7A69E", "#6C5F59", "#D9C2B8"        # Granit (Zusatzfarbe: das Thema ist der Gesteinsunterschied)
FELD, BIOT, QTZ = "#D29E8E", "#2F2A29", "#E6E2DC"             # Feldspat, Biotit, Quarz (Sprenkel, neutral gezeichnet)
LIME, LIME_D, LIME_L = "#7C8790", "#56616A", "#A3ADB4"        # Kalk (blaugrau)
ICE_C = C["ice"]


def boulder_poly(n=64):
    rnd = random.Random(37)
    harm = [(k, rnd.uniform(0.015, 0.04), rnd.uniform(0, 6.28)) for k in (2, 3, 5, 7)]
    pts = []
    for j in range(n):
        a = 2 * math.pi * j / n
        r = 1 + sum(am * math.cos(k * a + ph) for k, am, ph in harm)
        c, s = math.cos(a), math.sin(a)
        x = BC[0] + BRX * r * math.copysign(abs(c) ** 0.8, c)
        y = BC[1] + BRY * r * math.copysign(abs(s) ** 0.8, s)
        pts.append((x, min(y, GROUND + 4)))
    return pts


BOULDER = boulder_poly()


def top_y(x):
    """Oberkante des Blocks bei x (Weltkoordinaten)."""
    ys = []
    for (x0, y0), (x1, y1) in zip(BOULDER, BOULDER[1:] + BOULDER[:1]):
        if (x0 - x) * (x1 - x) <= 0 and x0 != x1:
            ys.append(y0 + (y1 - y0) * (x - x0) / (x1 - x0))
    return min(ys)


def ground_y(x):
    return GROUND + 5 * math.sin(x / 210.0) + 3 * math.sin(x / 77.0 + 1.0)


MOUNT = [(1300, 1420), (1490, 1120), (1610, 1170), (1830, 640), (1970, 760), (2180, 200), (2370, 420), (2550, 300),
         (2750, 1420)]

# Griffe und Posen (Rueckenansicht)
H_L, H_R = (572, 1108), (702, 1086)
F_L, F_R = (586, 1338), (676, 1326)
T_L, T_R = (598, top_y(598) + 6), (742, top_y(742) + 6)
F_L2, F_R2 = (612, 1196), (708, 1170)
BACK = dict(sw=22, hw=13, eb=(-1, 1), kb=(1, -1))
POSE_START = dict(BACK, hip=(628, 1268), lean=-2, lh=H_L, rh=(664, 1190), lf=(580, 1356), rf=(668, 1350))
POSE_HANG = dict(BACK, hip=(636, 1236), lean=3, lh=H_L, rh=H_R, lf=F_L, rf=F_R)
POSE_SWING = dict(POSE_HANG, hip=(642, 1228), lean=6)
POSE_TOP = dict(BACK, hip=(668, 1094), lean=2, lh=T_L, rh=T_R, lf=F_L2, rf=F_R2)

# Kamera: Weltpunkt BC erscheint in der Weite bei WC, Massstab SW
SW, WC = 0.40, (400, 1250)
Y_PAY_CHIPS = 560

# Tonart Des-Dur mit B-Moll-Flaechen (MIDI), Bass eine Oktave tiefer
DB, DBADD9, BBM7, GBMAJ7, EBM7, AB, ABSUS4, FM7 = (
    [49, 53, 56, 61], [49, 53, 56, 63], [53, 56, 58, 61], [54, 58, 61, 65], [51, 54, 58, 61], [51, 56, 60, 63],
    [51, 56, 61, 63], [53, 56, 60, 63])
PENTA = [61, 63, 65, 68, 70, 73, 75]                          # Des-Dur-Pentatonik ab Des4


def ease(u):
    return 0.5 - 0.5 * math.cos(math.pi * max(0.0, min(1.0, u)))


def climber_pose(t):
    if t < T_GRAB:
        return kl.lerp_pose(POSE_START, POSE_SWING, seilzug(seg(t, 0.0, T_GRAB)))
    if t < T_TOP[0]:
        u = seg(t, T_GRAB, 0.3)
        p = kl.lerp_pose(POSE_SWING, POSE_HANG, ease(u))
        if u >= 1:                                              # haengt, atmet, pendelt leicht
            w = math.sin(2 * math.pi * (t - T_GRAB - 0.3) / 2.6)
            p = dict(p, hip=(p["hip"][0] + 3.5 * w, p["hip"][1] + 1.5 * abs(w)), lean=p["lean"] + 1.3 * w)
        return p
    u = seg(t, *T_TOP)
    p = kl.lerp_pose(POSE_HANG, POSE_TOP, ease(u))
    if u >= 1:
        w = math.sin(2 * math.pi * (t - T_TOP[0] - T_TOP[1]) / 2.8)
        p = dict(p, hip=(p["hip"][0] + 2 * w, p["hip"][1] + 1.5 * abs(w)), lean=p["lean"] + 0.8 * w)
    return p


def reach_check():
    c = kl.Climber(scale=1.0, width=18.0, torso_w=36.0)
    out = {}
    for name, p in (("start", POSE_START), ("hang", POSE_HANG), ("swing", POSE_SWING), ("top", POSE_TOP)):
        j = c.joints(p)
        out[name] = round(max(math.hypot(j[k][0] - p[k][0], j[k][1] - p[k][1]) for k in ("lh", "rh", "lf", "rf")), 2)
    return out


def ice_surface(x):
    return 880 - (x - BC[0]) * 0.12


def ride_pos(t):
    """Blockmitte (Welt) in Zug 2: hebt sich mit dem Eis, faehrt dann auf dem Eis zur Quelle."""
    h = ease(seg(t, *RW_THICK))
    r = ease(seg(t, *RW_RIDE))
    x = lerp(BC[0], 1300, r)
    bottom0 = GROUND + 4
    bottom = lerp(bottom0, ice_surface(x) + 22, h)
    return x, bottom - (bottom0 - BC[1])


# ------------------------------------------------------------------ Zeichnen mit Kamera
def cam(s, c):
    return lambda x, y: P((x - BC[0]) * s + c[0], (y - BC[1]) * s + c[1])


def draw_ground(im, s, c, signature=False):
    T = cam(s, c); d = ImageDraw.Draw(im)
    xs = list(range(-1800, 3201, 20))
    surf = [(x, ground_y(x)) for x in xs]
    d.polygon([T(x, y) for x, y in surf] + [T(3200, 4000), T(-1800, 4000)], fill=o.rgb(LIME))
    for k in range(1, 22):                                     # flache Kalkbaenke
        yb = GROUND + k * 52
        d.line([T(x, yb + 4 * math.sin(x / 260 + k)) for x in xs], fill=o.rgb(LIME_D, 170), width=max(2, int(3 * s * o.S)))
    rnd = random.Random(8)
    for _ in range(int(160)):                                 # senkrechte Kluefte, kurz
        x = rnd.uniform(-1800, 3200); k = rnd.randrange(0, 20); yb = GROUND + k * 52 + 4
        d.line([T(x, yb), T(x + rnd.uniform(-6, 6), yb + 52)], fill=o.rgb(LIME_D, 120), width=max(2, int(2 * s * o.S)))
    if signature:                                              # Weite: Kalk-Signatur (Ziegel) im Boden, schwach
        mask = Image.new("L", im.size, 0)
        ImageDraw.Draw(mask).polygon([T(x, y + 10) for x, y in surf] + [T(3200, 4000), T(-1800, 4000)], fill=255)
        pat = o._pattern_layer(im.size, "limestone", LIME_L, seed=3, scale=0.6)
        a = np.asarray(pat.getchannel("A"), np.float32) * 0.35 * (np.asarray(mask, np.float32) / 255)
        pat.putalpha(Image.fromarray(a.astype(np.uint8))); im.alpha_composite(pat)
    d.line([T(x, y) for x, y in surf], fill=o.rgb(LIME_L), width=max(2, int(4 * s * o.S)), joint="curve")


def draw_mountains(im, s, c, sig_alpha=0.30):
    T = cam(s, c); d = ImageDraw.Draw(im)
    d.polygon([T(x, y) for x, y in MOUNT], fill=o.rgb("#7E716C"))
    mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).polygon([T(x, y) for x, y in MOUNT], fill=255)
    pat = o._pattern_layer(im.size, "granite", GRAN_L, seed=6, scale=0.55)
    a = np.asarray(pat.getchannel("A"), np.float32) * sig_alpha * (np.asarray(mask, np.float32) / 255)
    pat.putalpha(Image.fromarray(a.astype(np.uint8))); im.alpha_composite(pat)
    d.line([T(x, y) for x, y in MOUNT[1:-1]], fill=o.rgb(GRAN_L, 200), width=int(3 * o.S), joint="curve")
    for (x0, y0), (x1, y1) in ((MOUNT[3], (1880, 900)), (MOUNT[5], (2250, 620))):   # Schneefelder an den Gipfeln
        d.polygon([T(x0, y0), T(x0 + (x1 - x0) * 0.5 - 40, y0 + 130), T(x0 + 30, y0 + 90)], fill=o.rgb(C["magnesia"], 150))


def draw_boulder(im, s, c, cx=None, cy=None, sig=0.0, glow=0.0):
    """Granitblock (Sprenkel: Feldspat, Biotit, Quarz); cx/cy verschieben ihn in der Welt (Zug 2)."""
    dx = (cx - BC[0]) if cx is not None else 0.0
    dy = (cy - BC[1]) if cy is not None else 0.0
    T = cam(s, (c[0] + dx * s, c[1] + dy * s)); d = ImageDraw.Draw(im)
    pts = [T(x, y) for x, y in BOULDER]
    d.polygon([T(x + 10, y + 12) for x, y in BOULDER], fill=o.rgb(C["obsidian"], 140))
    d.polygon(pts, fill=o.rgb(GRAN))
    rnd = random.Random(21)
    for _ in range(int(900)):
        a = rnd.uniform(0, 2 * math.pi); rr = math.sqrt(rnd.uniform(0, 1)) * 0.93
        x = BC[0] + BRX * rr * math.cos(a); y = BC[1] + BRY * rr * math.sin(a)
        if y > GROUND - 6:
            continue
        kind = rnd.random(); r = rnd.uniform(2.5, 6.0)
        col = FELD if kind < 0.45 else (BIOT if kind < 0.72 else QTZ)
        if col == BIOT:
            r *= 0.6
        q = T(x, y); rs = r * s * o.S
        d.ellipse([q[0] - rs, q[1] - rs, q[0] + rs, q[1] + rs], fill=o.rgb(col, 230))
    d.line(pts[40:] + pts[:26], fill=o.rgb("#FFFFFF", 50), width=max(2, int(5 * s * o.S)), joint="curve")   # Licht oben
    if sig > 0:
        mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).polygon(pts, fill=255)
        pat = o._pattern_layer(im.size, "granite", C["magnesia"], seed=9, scale=max(0.5, s))
        a = np.asarray(pat.getchannel("A"), np.float32) * sig * (np.asarray(mask, np.float32) / 255)
        pat.putalpha(Image.fromarray(a.astype(np.uint8))); im.alpha_composite(pat)
    d.line(pts + [pts[0]], fill=o.rgb(C["bio"] if glow > 0 else GRAN_D, int(255 * max(glow, 1.0 if glow <= 0 else glow))),
           width=max(2, int((6 if glow > 0 else 4) * max(s, 0.6) * o.S)), joint="curve")
    if s >= 0.99:                                              # Griffe (Leisten) in der Nahansicht
        for (hx, hy), w_ in ((H_L, 40), (H_R, 54), (F_L, 32), (F_R, 32), (F_L2, 30), (F_R2, 30)):
            q0, q1 = T(hx - w_ / 2, hy + 4), T(hx + w_ / 2, hy + 11)
            d.rectangle([q0, q1], fill=o.rgb(GRAN_D))
            d.line([T(hx - w_ / 2, hy + 3), T(hx + w_ / 2, hy + 3)], fill=o.rgb(GRAN_L), width=int(3 * o.S))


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
        self.label = m.text_sprite("WHODUNIT", X0, rk.FORMAT_Y, "stencil", 40, C["slate"], tracking=0.12)
        self.hook_kick = m.text_sprite("GRANITE ON LIMESTONE:", X0, rk.HOOK_Y, "display", 96, GRAN_L)
        self.hook, y_q = m.lines_sprite(["WHO MOVED", "THIS BOULDER?"], rk.HOOK_Y + 112, size=136)
        self.y_chips = int(y_q) + 26
        labels = ["A  RIVER", "B  ICE", "C  LANDSLIDE"]
        self.chips, self.chips_hell, self.chips_matt, x = [], [], [], X0
        for lab in labels:
            wch = o.text_width(lab, "stencil", 52) + 52
            self.chips.append(self._chip(x, self.y_chips, lab, C["magnesia"]))
            self.chips_hell.append(self._chip(x, Y_PAY_CHIPS, lab, C["bio"]))
            pay = self._chip(x, Y_PAY_CHIPS, lab, C["magnesia"])
            self.chips_matt.append(m.Sprite(pay.img, pay.x, pay.y))       # abgeblendet: nicht als Info gemessen
            x += wch + 24
        self.chips_right = x
        self.text1, _ = m.lines_sprite(["NO GRANITE", "NEARBY."], 352, role="display_xb", size=118)
        self.text2, _ = m.lines_sprite(["REWIND…"], 352, role="display_xb", size=118)
        self.answer, _ = m.lines_sprite(["ICE DID IT."], 352, size=170)
        self.fazit, _ = m.lines_sprite(["ICE MELTED.", "BOULDER STAYED."], 352, size=136)
        # ---- Nahansicht (heute): Himmel, Kalkboden, Granitblock, Crashpad
        def near(im):
            o.contour_field(im, 840, 600, n=9, r0=130, step=62, alpha=70)
            draw_ground(im, 1.0, BC)
            draw_boulder(im, 1.0, BC)
            kl.crash_pad(im, 470, 880, GROUND + 6, h=40)
        self.bg_near = m.background(near)
        ground_poly = [(x, ground_y(x)) for x in range(-40, 1121, 20)] + [(1120, 1930), (-40, 1930)]
        self.geo_rock = kl.GeoReveal(BOULDER, "granite", H_R[0], H_R[1], color=C["magnesia"], pat_alpha=150, seed=9)
        self.geo_ground = kl.GeoReveal(ground_poly, "limestone", H_R[0], H_R[1], color=LIME_L, pat_alpha=140, seed=3)
        # ---- Weite (heute): Ebene bis zum Horizont, hinten Granitgebirge; der Block ist ein eigenes Sprite
        def wide(im):
            o.contour_field(im, 760, 640, n=8, r0=110, step=58, alpha=60)
            draw_mountains(im, SW, WC)
            draw_ground(im, SW, WC, signature=True)
        self.bg_wide = m.background(wide)
        self.pad_wide = m.sprite(lambda im: kl.crash_pad(im, (470 - BC[0]) * SW + WC[0], (880 - BC[0]) * SW + WC[0],
                                                           (GROUND + 6 - BC[1]) * SW + WC[1], h=40 * SW))
        self.boulder_wide = m.sprite(lambda im: draw_boulder(im, SW, WC))
        self.boulder_pay = m.sprite(lambda im: draw_boulder(im, SW, WC, sig=0.55, glow=1.0))
        self.mount_pay = m.sprite(lambda im: self._mount_glow(im))
        rnd = random.Random(5)
        self.clouds = [(rnd.uniform(0, 1), rnd.uniform(640, 860), rnd.uniform(90, 170), rnd.uniform(0.010, 0.018))
                       for _ in range(4)]

    @staticmethod
    def _chip(x, y, label, fill):
        spr = m.sprite(lambda im: o.hold_label(im, x, y, label, fill, size=52, role="stencil", pad=(26, 13)))
        spr.text = " ".join(label.split())
        return spr

    @staticmethod
    def _mount_glow(im):
        T = cam(SW, WC); d = ImageDraw.Draw(im)
        mask = Image.new("L", im.size, 0); ImageDraw.Draw(mask).polygon([T(x, y) for x, y in MOUNT], fill=255)
        pat = o._pattern_layer(im.size, "granite", C["magnesia"], seed=6, scale=0.55)
        a = np.asarray(pat.getchannel("A"), np.float32) * 0.55 * (np.asarray(mask, np.float32) / 255)
        pat.putalpha(Image.fromarray(a.astype(np.uint8))); im.alpha_composite(pat)
        d.line([T(x, y) for x, y in MOUNT[1:-1]], fill=o.rgb(C["bio"]), width=int(5 * o.S), joint="curve")

    # -------------------------------------------------------------- Welten
    def near_world(self, t, climber_op=1.0):
        f = self.bg_near.copy()
        u = seilzug(seg(t, T_GEO, 0.5))
        if u > 0 and t < T_OUT + 0.45:
            fade = 1 - seg(t, T_OUT, 0.45)
            self.geo_ground.put(f, u, fade=fade)
            self.geo_rock.put(f, u, fade=fade)
        if t >= T_OUT:                                          # Staub im Licht (Bewegung ohne Info)
            dr = ImageDraw.Draw(f); rnd = random.Random(31)
            for _ in range(22):
                x0 = rnd.uniform(60, 1020); y0 = rnd.uniform(700, 1380); sp = rnd.uniform(10, 24)
                y = 700 + ((y0 - 700 - sp * (t - T_OUT)) % 700)
                x = x0 + 10 * math.sin(t * 0.8 + x0)
                dr.ellipse([x - 1.5, y - 1.5, x + 1.5, y + 1.5], fill=o.rgb(C["magnesia"], 90))
        put(f, self.climber.sprite(climber_pose(t)), op=climber_op)
        kl.chalk_puff(f, t, T_GRAB, H_R[0], H_R[1] - 4, seed=11)
        kl.chalk_puff(f, t, T_TOP[0] + T_TOP[1] - 0.1, T_R[0], T_R[1] - 4, seed=15, size=0.8)
        return f

    def wide_world(self, t, ice=0.0, rewind=False, pay=0.0):
        f = self.bg_wide.copy()
        dr = ImageDraw.Draw(f)
        for ph, y, r, sp in self.clouds:                        # Wolken ziehen langsam (rueckwaerts in der Zeitreise)
            dirn = -2.5 if rewind else 1.0
            x = (ph + dirn * sp * t) % 1.0 * 1500 - 210
            for k, (ox, oy, rr) in enumerate(((0, 0, 1.0), (r * 0.7, 12, 0.75), (-r * 0.65, 16, 0.7))):
                rad = r * 0.5 * rr
                dr.ellipse([x + ox - rad * 1.6, y + oy - rad * 0.55, x + ox + rad * 1.6, y + oy + rad * 0.55],
                           fill=o.rgb(C["line"], 150))
        if pay > 0:
            put(f, self.mount_pay, op=pay)
        T = cam(SW, WC)
        if ice > 0:                                             # Gletscher: Front laeuft nach links, dann wird er dicker
            front = lerp(2950, -1900, ease(seg(t, *RW_ICE)))
            h = 0.12 + 0.88 * ease(seg(t, *RW_THICK))
            xs = [x for x in range(-1900, 2951, 25) if x >= front]
            if len(xs) > 1:
                top = [(x, lerp(ground_y(x), ice_surface(x), h) - 40 * max(0, 1 - (x - front) / 160) ** 2 * h) for x in xs]
                poly = [T(x, y) for x, y in top] + [T(xs[-1], ground_y(xs[-1]) + 8), T(xs[0], ground_y(xs[0]) + 8)]
                lay = Image.new("RGBA", (W * o.S, H * o.S), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
                dl.polygon(poly, fill=o.rgb(ICE_C, int(150 * ice)))
                for k in range(6):                              # Fliesslinien (in der Zeitreise rueckwaerts: nach rechts)
                    yy = k / 6.0
                    ph = (t * (0.35 if rewind else -0.2) + k * 0.17) % 1.0
                    x0 = lerp(-1900, 2900, ph)
                    seg_pts = [T(x, lerp(ground_y(x), lerp(ground_y(x), ice_surface(x), h), 0.2 + 0.7 * yy))
                               for x in range(int(max(front + 60, x0)), int(min(2900, x0 + 700)), 40)]
                    if len(seg_pts) > 1:
                        dl.line(seg_pts, fill=o.rgb("#FFFFFF", int(120 * ice)), width=int(3 * o.S))
                dl.line([T(x, y) for x, y in top], fill=o.rgb("#FFFFFF", int(230 * ice)), width=int(4 * o.S), joint="curve")
                f.alpha_composite(lay.resize((W, H), Image.LANCZOS))
        return f

    def wide_scene(self, t, climber_op=1.0):
        """Weite heute (Ende Zug 1): Block, Crashpad und kleiner Kletterer."""
        f = self.wide_world(t)
        put(f, self.pad_wide)
        put(f, self.boulder_wide)
        if climber_op > 0:
            put(f, self.climber.sprite(climber_pose(t)), op=climber_op, scale=SW, anchor=BC,
                dx=WC[0] - BC[0], dy=WC[1] - BC[1])
        return f

    # -------------------------------------------------------------- Frames
    def frame(self, t):
        if t >= T_END:
            return self.outro.frame(t, T_END), 45
        if t < T_S2:                                             # Szene 1: Hook 1, Hook 2, Quiz
            f = m.zoomed(self.near_world(t), 1 + 0.03 * ease(seg(t, 0, T_S2)), BC[0], 1100)
            put(f, self.rails[0])
            self.hook1.draw(f, t, hook_bis=T_HOOK)
            u = seilzug(seg(t, T_Q, EIN))
            fade = 1 - seg(t, T_HOOK, 0.2)
            if u > 0:
                put(f, self.label, dx=lerp(-30, 0, u), op=u * fade)
                put(f, self.hook_kick, dx=lerp(-40, 0, u), op=u * fade)
                put(f, self.hook, dx=lerp(-40, 0, u), op=u * fade)
            for k, spr in enumerate(self.chips):
                v = seg(t, T_CHIPS + 0.3 * k, 0.45)
                if v > 0:
                    pul = 1 + 0.035 * math.sin(2 * math.pi * (t - T_GUESS - 0.15 * k) / 0.8) if t >= T_GUESS else 1.0
                    put(f, spr, op=min(1.0, v * 2) * fade, scale=lerp(0.7, 1.0, griff(v)) if v < 1 else pul)
            return f, 51
        if t < T_S3:                                             # Szene 2: Zug 1, Kamerafahrt zurueck
            u = ease(seg(t, *Z_OUT))
            s = lerp(1.03, SW, u)
            far = self.wide_scene(t)
            if u < 1:
                f = m.zoomed(far, s / SW, *WC)
                near = self.near_world(t)
                spr = m.Sprite(near, 0, 0)
                put(f, spr, scale=s, anchor=BC, dx=WC[0] - BC[0], dy=WC[1] - BC[1], op=1 - seg(u, 0.55, 0.45))
            else:
                f = m.zoomed(far, 1 + 0.03 * ease(seg(t, Z_OUT[0] + Z_OUT[1], T_S3 - Z_OUT[0] - Z_OUT[1])), *WC)
            put(f, self.rails[1]); self.rail.pop(f, t, 0, T_S2)
            v = seilzug(seg(t, T1_IN, EIN))
            put(f, self.text1, dx=lerp(-40, 0, v), op=v * (1 - seg(t, T1_OFF, 0.25)))
            return f, 52
        if t < T_S5 + SWEEP * 0.5:                              # Szene 3: Zug 2 Zeitreise rueckwaerts, Payoff
            push = 1.03 + 0.04 * ease(seg(t, T_P, T_S5 - T_P))
            glow = seg(t, T_P, 0.4)
            f = self.wide_world(t, ice=min(1.0, seg(t, RW_ICE[0] - 0.1, 0.3)), rewind=t < T_P, pay=glow)
            cop = 1 - seg(t, T_S3 + 0.1, 0.6)
            put(f, self.pad_wide, op=cop)
            bx, by = ride_pos(t)
            spr = self.boulder_pay if glow > 0 else self.boulder_wide
            if glow > 0:
                put(f, self.boulder_wide, dx=(bx - BC[0]) * SW, dy=(by - BC[1]) * SW, op=1 - glow)
            put(f, spr, dx=(bx - BC[0]) * SW, dy=(by - BC[1]) * SW, op=max(glow, 1.0 if glow <= 0 else glow))
            if cop > 0:
                put(f, self.climber.sprite(climber_pose(t)), op=cop, scale=SW, anchor=BC, dx=WC[0] - BC[0], dy=WC[1] - BC[1])
            if t < T_P:                                         # Zeitreise: helle Streifen ziehen nach rechts
                dr = ImageDraw.Draw(f); a = math.sin(math.pi * seg(t, T_S3, T_P - T_S3))
                for k in range(5):
                    yy = 700 + k * 230; xx = ((t - T_S3) * 900 + k * 310) % 1500 - 300
                    dr.line([(xx, yy), (xx + 220, yy)], fill=o.rgb(C["magnesia"], int(55 * a)), width=3)
            f = m.zoomed(f, push, 640, 1100)
            if t >= T_S5:                                       # Lichtstreifen zurueck ins Heute
                x = ease(seg(t, T_S5 + 0.15, SWEEP * 0.35))
                if x > 0:
                    f = Image.blend(f, m.zoomed(self.near_world(t), 1.0, BC[0], 1100), x)
                put(f, rk.light_sweep(seg(t, T_S5, SWEEP)))
            put(f, self.rails[3] if t >= T_P else self.rails[2]); self.rail.pop(f, t, 1, T_S3)
            v = seilzug(seg(t, T_S3, EIN))
            put(f, self.text2, dx=lerp(-40, 0, v), op=v * (1 - seg(t, T2_OFF, 0.25)))
            v = seg(t, T_P, 0.3)
            if v > 0 and t < T_ANS_OFF + 0.25:
                self.rail.logo_pop(f, t, T_P)
                out = 1 - seg(t, T_ANS_OFF, 0.2)
                put(f, self.answer, op=min(1, v * 2) * out, scale=lerp(1.18, 1.0, seilzug(v)), anchor=(X0, 352))
                for k, hell in enumerate(self.chips_hell):
                    if k == 1:
                        put(f, hell, op=min(1, v * 2) * out, scale=1 + 0.06 * math.sin(math.pi * seg(t, T_P + 0.1, 0.4)))
                    else:
                        put(f, self.chips_matt[k], op=0.32 * min(1, v * 2) * out)
            return f, 53
        f = m.zoomed(self.near_world(t), 1.0 + 0.035 * ease(seg(t, T_S5, T_END - T_S5)), BC[0], 1100)   # Szene 4: Fazit
        put(f, rk.light_sweep(seg(t, T_S5, SWEEP)))
        put(f, self.rails[3])
        v = seilzug(seg(t, T_FAZ, EIN))
        put(f, self.fazit, dx=lerp(-40, 0, v), op=v)
        return f, 54


# ------------------------------------------------------------------ Ton: Musik in Des-Dur / B-Moll, 87 BPM
def sound_events(b):
    """Frage offen auf B-Moll7 und Gesmaj7, Rate-Pause mit Countdown aus Toenen der Des-Pentatonik, Kamerafahrt als
    anschwellende Flaeche, Zeitreise mit Figur fallend, Eis waechst als steigende Toene, Block faehrt (bewegt),
    Steigerung auf As-sus4, Payoff als Akkordschlag in B-Moll, Fazit loest nach Des-Dur auf, Klanglogo in Des."""
    h1 = rk.Hook1(t_grab=T_GRAB, t_geo=T_GEO, t_out=T_OUT)
    b.hook1(h1, akkord=DBADD9, bassnote=37)
    b.musik([
        (T_Q - 0.1, T_CHIPS, BBM7, 46, "ruhig"),                  # Frage: offen
        (T_CHIPS, T_GUESS, GBMAJ7, 42, "ruhig"),
        (T_GUESS, T_HOOK, EBM7, 39, "flaeche"),                   # Rate-Pause
        (T_HOOK, T_S2, ABSUS4, 44, "flaeche"),
        (T_S2, T1_OFF, DB, 37, "bewegt"),                         # Zug 1: Weite
        (T1_OFF, T_S3, GBMAJ7, 42, "flaeche"),
        (T_S3, RW_THICK[0], BBM7, 46, "fallend"),                 # Zeitreise rueckwaerts
        (RW_THICK[0], T_RISE, EBM7, 39, "bewegt"),                # Eis hebt den Block, er faehrt zurueck
        (T_RISE, T_P - 0.15, AB, 44, "steigend"),                 # Steigerung, dann 0,15 s Stille
        (T_P, T_ANS_OFF, BBM7, 46, "flaeche"),                    # Aufloesung: verdauen
        (T_ANS_OFF, T_FAZ + 1.4, GBMAJ7, 42, "ruhig"),            # Fazit ...
        (T_FAZ + 1.4, T_END, DB, 37, "ruhig"),                    # ... nach Des-Dur aufgeloest
    ], bpm=87.0, gain=-12.0)
    b.musik([(T_END, DUR, DB, 37, "flaeche")], bpm=87.0, gain=-16.0)
    for k, note in enumerate((65, 68, 73)):                       # Chips
        b.ton("zupf", T_CHIPS + 0.3 * k, -15.0, "chips", m=note, dauer=0.8, pan=0.3 * (k - 1))
    b.countdown(T_GUESS + 0.05, T_HOOK - 0.05, step=0.34, gain=-11.0, tonleiter=PENTA[:5])
    b.ton("zupf", T_S2, -14.0, "bohrhaken", m=73, dauer=0.9)
    b.ton("schwelle", Z_OUT[0], -14.0, "kamerafahrt", akkord=DB, dauer=Z_OUT[1])
    b.synth("whoosh", Z_OUT[0] + 0.1, -22.0, "kamerafahrt", dur=0.8, seed=3)
    b.ton("zupf", T1_IN, -13.0, "text1", m=70, dauer=1.0)
    b.ton("zupf", T_S3, -14.0, "bohrhaken", m=75, dauer=0.9)
    b.synth("whoosh", T_S3 + 0.05, -21.0, "zeitreise", dur=0.7, seed=8)
    for k in range(5):                                            # Eis waechst: steigende Toene
        b.ton("zupf", RW_ICE[0] + 0.22 * k, -18.0, "eis", m=PENTA[k] + 12, dauer=0.7, pan=0.3 * ((k % 3) - 1))
    b.klang("crunch", RW_THICK[0] + 0.1, -26.0, "block-hebt-sich", seed=5)
    for k in range(4):                                            # Block faehrt: tiefe Zupftoene
        b.ton("zupf", RW_RIDE[0] + 0.3 * k, -18.0, "fahrt", m=PENTA[(k * 2) % 5], dauer=0.6, pan=0.3 * ((k % 3) - 1))
    b.ton("schwelle", T_RISE, -8.0, "steigerung", akkord=AB, dauer=T_P - 0.15 - T_RISE)
    b.klang("sub_hit", T_P - 0.01, -11.0, "payoff-einschlag", f0=78.0, f1=36.0)
    b.ton("akzent", T_P, -4.0, "payoff", akkord=BBM7, bassnote=46)
    b.ton("zupf", T_P + 0.12, -10.0, "chip", m=77, dauer=1.0)
    b.ton("schwelle", T_S5, -16.0, "lichtstreifen", akkord=GBMAJ7, dauer=SWEEP * 0.6)
    b.ton("zupf", T_FAZ, -14.0, "fazit", m=68, dauer=0.9)
    b.klang("chalk_slap", T_TOP[0] + T_TOP[1] - 0.1, -12.0, "griff", seed=2)
    b.klanglogo(T_END + 0.3, tonika=61, gain=-7.0)
    b.ton("zupf", T_END + 1.3, -12.0, "herz", m=68, dauer=1.2)


cover_t = round(T_Q + 0.85, 2)
META = dict(
    slug="2026-12-01_whodunit-04", dur_range=[18.0, 24.0], payoff_t=T_P, abspann_ab=T_END,
    title="GeoCrimps r015 WHODUNIT #04 (Quiz), Fassung 1", ablauf="quiz",
    hook1_bis=T_OUT, hook_ab=T_Q, hook_bis=T_HOOK, weitere_fragen=[], cover_t=cover_t,
    on_screen=["WHODUNIT", "GRANITE ON LIMESTONE:", "WHO MOVED THIS BOULDER?", "A RIVER", "B ICE", "C LANDSLIDE",
               "NO GRANITE NEARBY.", "REWIND…", "ICE DID IT.", "ICE MELTED. BOULDER STAYED.", rk.Outro.CTA],
    labels=[],
    verdauen=["ICE DID IT.", "ICE MELTED. BOULDER STAYED."],
    qc_times=[0.0, T_GRAB, T_GEO, 0.9, cover_t, round(T_CHIPS + 1.0, 2), round(T_HOOK - 0.2, 2),
              round(Z_OUT[0] + 0.45, 2), round(T1_OFF - 0.2, 2), round(RW_ICE[0] + 0.6, 2), round(RW_RIDE[0] + 0.5, 2),
              round(T_P - 0.3, 2), round(T_P + 1.5, 2), round(T_S5 + 0.4, 2), round(T_END - 0.2, 2), round(T_END + 2.0, 2)],
    marks=[(0, "Hook 1"), (T_GRAB, "Griff"), (T_GEO, "x GEOLOGY"), (T_Q, "Hook 2"), (T_CHIPS, "Chips"),
           (T_GUESS, "Rate-Pause"), (T_S2, "Zug 1 Weite"), (T_S3, "Zug 2 Rewind"), (T_P, "PAYOFF"),
           (T_S5, "zurueck"), (T_FAZ, "Fazit"), (T_END, "Abspann")])

if __name__ == "__main__":
    if "--reach" in sys.argv:
        print(reach_check()); sys.exit(0)
    rk.run(Reel, sound_events, META)
