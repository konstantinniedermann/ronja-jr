"""Der Albtraum (docs/spec.md §15), ab 18: blutige Fassungen der Geräte, Menschen, Hunde und Dinge, Körperteile und Zierde.

grafik/blender.sh grafik/albtraum.py [geraete dinge menschen hunde teile deko] [--probe]
Die Welten selbst rendert heimweg.py, die Kapitelbilder heimweg_bilder.py. --probe: nur ein Bild je Folge, nichts packen.
"""
import math
import random
import sys

from formen import (
    TAU, bild, durchsichtig, gewaehlt, gruppe, kiste, klumpen, kugel, platte, rohr, stimmung, stoff, szene, zylinder,
)

BLUT, DUNKELBLUT, FLEISCH, KNOCHEN = "#c4101c", "#7c0812", "#d8505a", "#efe3c4"
NEIGUNG = 8


# --- Blut und Knochen -------------------------------------------------------------------------


def lache(x, y, b, start=0, z=0.012, t=0.2):
    """Blutlache am Boden."""
    r = random.Random(start)
    n = 26
    u = [(x + b * math.cos(TAU * i / n) * r.uniform(0.78, 1.08), y + t * math.sin(TAU * i / n) * r.uniform(0.8, 1.1)) for i in range(n)]
    platte(u, 0.014, stoff(BLUT, schatten=0.7), (0, 0, z), (90, 0, 0), linie=0.01)
    platte([(x + (px - x) * 0.55 - 0.05 * b, y + (py - y) * 0.4) for px, py in u], 0.004, stoff("#ee4a50", matt=True), (0, 0, z + 0.012), (90, 0, 0), linie=0)


def laeufe(x0, x1, z, y, start=0, n=5, lang=0.2):
    """Blut, das von einer Kante über eine Fläche rinnt."""
    r = random.Random(start)
    m = stoff(BLUT, matt=True)
    rohr([(x0 + (x1 - x0) * i / 8, y, z + r.uniform(-0.008, 0.008)) for i in range(9)], 0.02, m, linie=0, je=2)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + r.uniform(0.2, 0.8)) / n
        l = lang * r.uniform(0.4, 1.0)
        rohr([(x, y, z), (x, y, z - l)], [0.017, 0.012], m, linie=0, je=2)
        kugel((x, y, z - l), (0.018, 0.01, 0.025), m, linie=0, fein=1)


def spritzer(x, z, y, g, start=0, n=9):
    r = random.Random(start)
    m = stoff(BLUT, matt=True)
    kugel((x, y, z), (g * 0.5, 0.006, g * 0.45), m, linie=0, fein=1)
    for _ in range(n):
        w, q = r.uniform(0, TAU), g * r.uniform(0.5, 1.25)
        k = g * r.uniform(0.08, 0.2)
        kugel((x + q * math.cos(w), y, z + q * math.sin(w)), (k, 0.006, k), m, linie=0, fein=1)


def schaedel(ort, g=0.12, dreh=0.0, blutig=True):
    x, y, z = ort
    with gruppe(ort, (0, dreh, 0)):
        m = stoff(KNOCHEN, schatten=0.7)
        klumpen([(0, 0, 0.1 * g, (g, g * 0.85, g * 0.92)), (0, -g * 0.1, -g * 0.75, (g * 0.62, g * 0.6, g * 0.42))], m, koernung=g * 0.12, linie=0.012)
        for s in (-1, 1):
            kugel((s * g * 0.4, -g * 0.8, 0), (g * 0.27, g * 0.12, g * 0.3), stoff("#1a0508", matt=True), linie=0, fein=1)
        kugel((0, -g * 0.88, -g * 0.38), (g * 0.1, g * 0.06, g * 0.16), stoff("#1a0508", matt=True), linie=0, fein=1)
        for i in range(4):
            kiste(((i - 1.5) * g * 0.24, -g * 0.72, -g * 0.85), (g * 0.03, 0.01, g * 0.3), stoff("#4a2a22", matt=True), rund=0, linie=0)
        if blutig:
            rohr([(g * 0.4, -g * 0.94, -g * 0.1), (g * 0.42, -g * 0.8, -g * 0.8)], g * 0.09, stoff(BLUT, matt=True), linie=0, je=2)


def knochenstab(a, b, r=0.03):
    """Röhrenknochen von a nach b."""
    m = stoff(KNOCHEN, schatten=0.72)
    d = [q - p for p, q in zip(a, b)]
    l = math.dist(a, b)
    quer = (-d[2] / l, 0, d[0] / l)
    kn = [(*[p + q * i / 9 for p, q in zip(a, d)], r) for i in range(10)]
    for ende in (a, b):
        for s in (-1, 1):
            kn.append((ende[0] + quer[0] * s * r * 0.9, ende[1], ende[2] + quer[2] * s * r * 0.9, r * 1.35))
    klumpen(kn, m, koernung=r * 0.35, linie=0.012)


def gedaerm(punkte, r=0.035):
    rohr(punkte, r, stoff("#e0707c", schatten=0.72), linie=0.012, je=8)


def rippen(ort, g=0.2):
    with gruppe(ort):
        knochenstab((-g, 0, 0), (g, 0, 0), g * 0.1)
        for i in range(5):
            x = -g * 0.75 + i * g * 0.38
            rohr([(x, 0, 0), (x + g * 0.05, -g * 0.35, g * 0.55), (x + g * 0.1, -g * 0.5, g * 0.95)], [g * 0.075, g * 0.065, g * 0.04], stoff(KNOCHEN, schatten=0.72), linie=0.01, je=4)


def fleischhaken(x, z0, z1, y=0.0):
    m = stoff("#8a8f98")
    rohr([(x, y, z1), (x, y, z0 + 0.1)], 0.016, m, linie=0.01, je=1)
    rohr([(x, y, z0 + 0.1), (x + 0.07, y, z0), (x, y, z0 - 0.06), (x - 0.06, y, z0 + 0.01)], 0.018, m, linie=0.01)


# --- Schauplätze in den Ebenen der Welt -------------------------------------------------------


def gehaengter(x, z, y, g, farbe="#0d0204", mit=True):
    """Umriss eines Gehängten."""
    m = stoff(farbe, matt=True)
    rohr([(x, y, z + 1.25 * g), (x, y, z + 0.55 * g)], 0.012 * g + 0.004, m, linie=0, je=1)
    kugel((x + 0.05 * g, y, z + 0.42 * g), (0.12 * g, 0.02, 0.14 * g), m, linie=0, fein=1)
    klumpen([(x, y, z + (0.2 - 0.1 * i) * g, (0.13 * g, 0.03, 0.12 * g)) for i in range(4)], m, koernung=0.03 * g + 0.004, linie=0)
    for s in (-1, 1):
        rohr([(x + s * 0.12 * g, y, z + 0.24 * g), (x + s * 0.17 * g, y, z - 0.12 * g)], 0.035 * g, m, linie=0, je=2)
        if mit or s > 0:
            rohr([(x + s * 0.06 * g, y, z - 0.15 * g), (x + s * 0.07 * g, y, z - 0.6 * g)], 0.045 * g, m, linie=0, je=2)


def pfahl(x, z, y, h, start=0):
    """Schädel auf einem Pfahl."""
    rohr([(x, y, z), (x + 0.02, y, z + h)], [0.035, 0.02], stoff("#1c0a08", matt=True), linie=0, je=2)
    schaedel((x + 0.02, y - 0.05, z + h), 0.11, random.Random(start).uniform(-14, 14))


def schauplatz(welt, i, r):
    """Was die drei Ebenen zusätzlich zeigen: hinten nichts, in der Mitte die Opfer, vorne Pfähle."""
    stimmung()  # Der Dunst der Ebene bleichte das Blut sonst aus.
    if i == 1:
        for k, x in enumerate((1.3, 3.9, 6.4, 8.9)):
            if welt == "wald_blut":
                gehaengter(x, r.uniform(2.3, 2.7), 0.5, 1.0, mit=k % 2 == 0)
                rohr([(x - 0.7, 0.55, 3.75), (x, 0.55, 3.62), (x + 0.8, 0.55, 3.9)], [0.07, 0.05, 0.03], stoff("#0d0204", matt=True), linie=0)
                rohr([(x, 0.5, 3.6), (x, 0.5, 3.9)], 0.015, stoff("#0d0204", matt=True), linie=0, je=1)
            elif welt == "dorf_blut":
                m = stoff("#0d0204", matt=True)
                kiste((x, 0.55, 0.9), (0.09, 0.03, 2.0), m, rund=0, unten=True, linie=0)
                kiste((x + 0.35, 0.55, 2.9), (0.8, 0.03, 0.08), m, rund=0, linie=0)
                gehaengter(x + 0.6, 1.72, 0.5, 0.9, mit=k % 2 == 1)
            else:
                spritzer(x, r.uniform(1.9, 3.1), 0.4, r.uniform(0.28, 0.5), k, 14)
                laeufe(x - 0.35, x + 0.3, 2.0 + 0.2 * (k % 3), 0.38, k, 5, 0.9)
                if k % 2:
                    fleischhaken(x + 0.9, 3.0, 4.2, 0.36)
                    gehaengter(x + 0.9, 2.2, 0.35, 0.95, "#3a0a0e")
    if i == 2 and welt != "haus_blut":
        for k, x in enumerate((0.8, 4.3, 7.7)):
            pfahl(x, 0.75, 0.1, r.uniform(0.35, 0.6), k)


# --- Geräte -----------------------------------------------------------------------------------


def boeses_auge(ort, r, farbe=None, dick=None, blick=(-0.35, -0.1), **_):
    """Statt der freundlichen Augen: glühend rot mit Schlitz."""
    x, y, z = ort
    kugel(ort, (r * 1.06, r * 0.5, r * 0.96), stoff("#ffd21f", matt=True), linie=r * 0.2)
    kugel((x + r * 0.1 * blick[0], y - r * 0.42, z), (r * 0.7, r * 0.12, r * 0.7), stoff("#e8160c", matt=True), linie=0, fein=1)
    kugel((x + r * 0.2 * blick[0], y - r * 0.55, z), (r * 0.15, r * 0.06, r * 0.62), stoff("#140203", matt=True), linie=0, fein=1)
    s = 1 if x > -0.02 else -1
    platte([(-r * 1.25, r * (0.55 + 0.5 * -s)), (r * 1.25, r * (0.55 + 0.5 * s)), (r * 1.25, r * (1.0 + 0.5 * s)), (-r * 1.25, r * (1.0 - 0.5 * s))],
           0.03, stoff("#2a070a"), (x, y - r * 0.6, z), linie=0.006)


MASSE = {"waschmaschine": (0.47, 0.55, 0.065, 0.2), "tumbler": (0.40, 0.50, 0.03, 0.235), "geschirrspueler": (0.47, 0.51, 0.065, 0.17), "backofen": (0.51, 0.53, 0.065, 0.175)}


def geraet(name, zustand, t):
    """Besessenes Gerät: Blut rinnt vom Deckel und aus dem Maul, in dem noch etwas steckt."""
    import geraete

    b, h, fuss, maul = MASSE[name]
    alt, geraete.auge = geraete.auge, boeses_auge
    try:
        geraete.BAU[name](zustand, t)
    finally:
        geraete.auge = alt
    y = -0.215 if name != "tumbler" else -0.2
    if name == "tumbler":
        laeufe(-0.13, 0.13, fuss + 0.445, y, 3, 4, 0.06)
    else:
        laeufe(-b / 2 + 0.05, b / 2 - 0.05, fuss + h - 0.012, y + 0.045, len(name), 6, 0.1)
    if zustand == "aktiv":
        return
    laeufe(-0.1, 0.1, fuss + maul - 0.03, y - 0.025, 7, 4, 0.13)
    # Was vom letzten Opfer übrig ist
    if name == "waschmaschine":
        rohr([(0.02, y - 0.02, fuss + maul), (0.07, y - 0.1, fuss + maul - 0.02), (0.075, y - 0.1, fuss + maul - 0.12)], [0.034, 0.03, 0.026], stoff("#f2bd96"), linie=0.011, je=3)
        for k in range(4):
            rohr([(0.052 + 0.016 * k, y - 0.105, fuss + maul - 0.13), (0.045 + 0.02 * k, y - 0.11, fuss + maul - 0.185)], 0.009, stoff("#f2bd96"), linie=0.006, je=1)
    elif name == "tumbler":
        gedaerm([(-0.08, y - 0.03, fuss + maul - 0.03), (-0.1, y - 0.08, fuss + maul - 0.12), (-0.02, y - 0.09, fuss + maul - 0.1), (0.02, y - 0.08, fuss + maul - 0.17), (0.08, y - 0.06, fuss + maul - 0.03)], 0.021)
    elif name == "geschirrspueler":
        for dx in (-0.09, 0.05):
            platte([(dx - 0.012, 0), (dx + 0.03, 0), (dx + 0.018, 0.12), (dx, 0.135)], 0.012, stoff("#dfe6ea"), (0, y - 0.05, fuss + 0.13), (0, 180, 0), linie=0.007)
    else:
        schaedel((0.0, y - 0.03, fuss + maul - 0.02), 0.075)


def geraet_ko(name, t):
    """In zwei Hälften geplatzt, Gedärm statt Kabel."""
    from geraete import BAU  # noqa: F401 Hälften sind neu gebaut, das ganze Gerät liess sich nicht schneiden

    farbe = {"waschmaschine": "#d6dbe2", "tumbler": "#d99a1f", "geschirrspueler": "#2f8f80", "backofen": "#8f1f2b"}[name]
    w = 0.02 * math.sin(TAU * t)
    lache(0, -0.12, 0.27, len(name))
    for s in (-1, 1):
        with gruppe((s * 0.135, 0.02, 0.02), (0, s * (17 + 40 * w), 0)):
            if name == "tumbler":
                platte([(0.2 * s * math.sin(math.pi * i / 12), 0.21 - 0.21 * math.cos(math.pi * i / 12)) for i in range(13)][::s], 0.22, stoff(farbe), (-s * 0.06, 0, 0.0), linie=0.014, rund=0.02)
            else:
                kiste((0, 0, 0), (0.21, 0.22, 0.42), stoff(farbe), rund=0.03, unten=True)
            for i in range(4):
                platte([(0, 0), (-s * 0.075, 0.035), (0, 0.075)][::s], 0.18, stoff(BLUT), (-s * (0.1 if name != "tumbler" else 0.06), 0, 0.04 + 0.085 * i), linie=0.007)
        boeses = (s * 0.14, -0.15, 0.31 + w * s)
        kugel(boeses, 0.052, stoff("#ffffff"), linie=0.011)
        for d in (45, -45):
            c, q = 0.032 * math.cos(math.radians(d)), 0.032 * math.sin(math.radians(d))
            rohr([(boeses[0] - c, -0.205, boeses[2] - q), (boeses[0] + c, -0.205, boeses[2] + q)], 0.008, stoff("#140203", matt=True), linie=0, je=1)
    gedaerm([(-0.13, -0.1, 0.17), (-0.05, -0.16, 0.1), (0.0, -0.17, 0.2 + w), (0.06, -0.16, 0.09), (0.14, -0.1, 0.16)], 0.028)
    gedaerm([(-0.1, -0.18, 0.06), (0.0, -0.21, 0.04), (0.1, -0.18, 0.07)], 0.024)
    for i in range(5):
        p = (t + i / 5) % 1
        kugel(((i - 2) * 0.09, -0.18, 0.2 + 0.32 * math.sin(math.pi * p)), 0.022 * (1.1 - p), stoff(BLUT), linie=0.007, fein=1)


def geraete_bilder(probe):
    from geraete import BAU, BILD, BREIT, DREHUNG, hitze, klappe_links

    aus = {}
    for name in BAU:
        folgen = {"ruhe": (4, 8), "ko": (3, 8)}
        if name == "backofen":
            folgen |= {"warnung": (3, 12), "aktiv": (4, 14)}
        if name == "geschirrspueler":
            folgen["aktiv"] = (4, 12)
        for zustand, (n, fps) in folgen.items():
            sprite = f"{name}_blut" if zustand == "ruhe" else f"{name}_{zustand}_blut"
            for i in range(1 if probe else n):
                szene(24)
                if zustand == "ko":
                    geraet_ko(name, i / n)
                else:
                    with gruppe((0, 0, 0), (0, 0, DREHUNG)):
                        geraet(name, zustand, i / n)
                        if zustand == "aktiv":
                            (hitze if name == "backofen" else klappe_links)(i / n)
                yield sprite, n, fps, i, bild(f"blut/{sprite}_{i}", BREIT if zustand == "aktiv" else BILD, neigung=6)
    return aus


# --- Dinge ------------------------------------------------------------------------------------


def verfolger(t, ko=False):
    """Der Riesentumbler mit Reisszähnen; zerplatzt bleibt nur Brei."""
    if ko:
        klumpen([(x, 0, q, r) for x, q, r in ((-0.32, 0.09, 0.12), (-0.14, 0.17, 0.19), (0.06, 0.22, 0.21), (0.22, 0.13, 0.16), (0.36, 0.07, 0.1))], stoff("#a50f1a"), koernung=0.02, linie=0.016)
        gedaerm([(-0.35, -0.2, 0.1), (-0.15, -0.26, 0.24), (0.05, -0.27, 0.12), (0.2, -0.24, 0.27), (0.36, -0.18, 0.1)], 0.04)
        schaedel((0.02, -0.25, 0.42 + 0.02 * math.sin(TAU * t)), 0.11, 12)
        for i in range(4):
            p = (t + i / 4) % 1
            kugel(((i - 1.5) * 0.17, -0.2, 0.35 + 0.42 * math.sin(math.pi * p)), 0.04 * (1.1 - p), stoff(BLUT), linie=0.009, fein=1)
        return
    import geraete
    from heimweg import riesentumbler

    alt, geraete.auge = geraete.auge, boeses_auge
    try:
        riesentumbler(t)
    finally:
        geraete.auge = alt
    with gruppe((0.03, -0.33, 0.33), (0, 5 * math.sin(TAU * t), 0)):
        platte([(0.21 * math.cos(TAU * i / 20), 0.12 * math.sin(TAU * i / 20)) for i in range(20)], 0.02, stoff("#4a060c", matt=True), linie=0.014)
        for i in range(6):
            x = -0.15 + 0.06 * i
            hoch = 0.1 * math.sqrt(max(0.05, 1 - (x / 0.2) ** 2))
            for s in (-1, 1):
                platte([(x - 0.028, s * hoch), (x + 0.028, s * hoch), (x, s * (hoch - 0.085))][::-s], 0.012, stoff("#fff2dc", matt=True), (0, -0.02, 0), linie=0.006, spitz=True)
        laeufe(-0.14, 0.14, -0.08, -0.03, 4, 4, 0.09)


def darmleine(tief):
    """Wie die Wäscheleine in heimweg.py, 1.92 breit auf 0.72: ein Darm, daran hängen Körperteile."""
    for s in (-1, 1):
        kiste((s * 0.92, 0, 0), (0.075, 0.075, 0.86), stoff("#5a2a24"), rund=0.015, unten=True)
        schaedel((s * 0.92, -0.03, 0.8), 0.075, s * 10)

    def z(x):
        return 0.72 - tief * (1 - (x / 0.92) ** 2)
    n = 18
    gedaerm([(-0.92 + 1.84 * i / n, -0.05 + 0.02 * math.sin(i * 2.1), z(-0.92 + 1.84 * i / n) - 0.012) for i in range(n + 1)], 0.03)
    for k, x in enumerate((-0.6, -0.2, 0.22, 0.6)):
        lang = max(0.14, min(0.36, z(x) - 0.08))
        haut = stoff(("#f2bd96", "#b98a5a", "#d99a6c", "#e8e2d8")[k])
        kugel((x, -0.07, z(x) - 0.03), (0.05, 0.05, 0.035), stoff(BLUT), linie=0.01)
        rohr([(x, -0.07, z(x) - 0.04), (x + 0.03, -0.09, z(x) - lang * 0.55), (x, -0.08, z(x) - lang)], [0.045, 0.038, 0.032], haut, linie=0.012, je=4)
        if k % 2 == 0:
            for f in range(4):
                rohr([(x - 0.024 + 0.016 * f, -0.08, z(x) - lang), (x - 0.034 + 0.022 * f, -0.09, z(x) - lang - 0.05)], 0.009, haut, linie=0.006, je=1)
        else:
            klumpen([(x, -0.09, z(x) - lang, 0.045), (x - 0.035, -0.1, z(x) - lang - 0.012, 0.035)], haut, koernung=0.012, linie=0.011)


def augenrose():
    """Seerose aus Fleisch, 1.92 × 0.24, in der Blüte sitzt ein Auge."""
    n = 48
    u = [(0.95 * math.cos(TAU * i / n) * (0.97 + 0.03 * math.cos(7 * TAU * i / n)), 0.27 * math.sin(TAU * i / n)) for i in range(n)]
    platte(u, 0.075, stoff("#8a2430", schatten=0.7), (0, 0, 0.185), (90, 0, 0), rund=0.03)
    platte([(x * 0.87, y * 0.78) for x, y in u], 0.01, stoff("#c8525c", matt=True), (0, 0, 0.226), (90, 0, 0), linie=0)
    for i in range(9):
        w = TAU * (i + 0.5) / 9
        rohr([(0.1 * math.cos(w), 0.03 * math.sin(w), 0.234), (0.76 * math.cos(w), 0.19 * math.sin(w), 0.234)], [0.014, 0.004], stoff(DUNKELBLUT, matt=True), linie=0, je=1)
    for i in range(8):
        x = -0.8 + 0.2 * i
        platte([(-0.03, 0), (0.03, 0), (0, -0.09)][::-1], 0.015, stoff(KNOCHEN), (x, -0.2 * math.sqrt(1 - (x / 0.96) ** 2) - 0.06, 0.16), linie=0.007, spitz=True)
    kugel((0.74, -0.12, 0.27), 0.085, stoff("#fff4ee"), linie=0.012)
    kugel((0.715, -0.19, 0.28), (0.042, 0.02, 0.042), stoff("#c9a30c", matt=True), linie=0, fein=1)
    kugel((0.71, -0.21, 0.28), (0.014, 0.01, 0.034), stoff("#140203", matt=True), linie=0, fein=1)


def irrlichter(t):
    """Kleine brennende Schädel kreisen umeinander."""
    r = random.Random(5)
    for i in range(6):
        w0, q, h, tempo = r.uniform(0, TAU), r.uniform(0.14, 0.38), r.uniform(0.2, 0.8), r.choice((-1, 1))
        x, z = q * math.cos(w0 + tempo * TAU * t), h + 0.05 * math.sin(TAU * t + w0)
        for k, f in enumerate(("#ff3a12", "#ff8a1c", "#ffe06a")):
            g = 0.11 - 0.028 * k
            platte([(-g, 0), (-g * 0.7, g * 1.1), (-g * 0.2, g * 0.8), (g * 0.1, g * (2.1 + 0.3 * math.sin(TAU * t * 2 + i))), (g * 0.5, g), (g, 0), (0, -g)][::-1], 0.006, stoff(f, matt=True), (x, 0.06 - 0.01 * k, z), linie=0)
        schaedel((x, -0.01, z), 0.066, 10 * math.sin(TAU * t + i), False)


def knochenast(hell):
    """1.44 × 0.24: hell ein tragender Knochensteg, dunkel nur ein Schatten."""
    if hell:
        for k in range(3):
            kiste((0, 0.3 + 0.01 * k, 0.15), (1.42 + 0.06 * k, 0.01, 0.16 + 0.07 * k), durchsichtig("#ff5a2a", 0.2), rund=0.08, linie=0)
        for a, b in (((-0.66, 0, 0.185), (-0.02, 0, 0.185)), ((0.05, 0, 0.185), (0.66, 0, 0.185))):
            knochenstab(a, b, 0.045)
        for x in (-0.5, -0.17, 0.2, 0.5):
            rohr([(x, -0.03, 0.15), (x + 0.03, -0.05, 0.05)], [0.02, 0.008], stoff(BLUT), linie=0.007, je=2)
        return
    m = stoff("#5a2026", matt=True)
    rohr([(-0.68, 0, 0.18), (0.68, 0, 0.18)], 0.04, m, linie=0.008, je=2)
    for s in (-1, 1):
        for dz in (-0.03, 0.03):
            kugel((s * 0.68, 0, 0.18 + dz), 0.045, m, linie=0.008, fein=1)


def folterbank():
    """Sofa voller Blut, mit Messern in den Lehnen."""
    from geraete import sofa

    sofa(decke=False)
    laeufe(-0.42, 0.42, 0.37, -0.215, 2, 9, 0.28)
    spritzer(-0.2, 0.42, 0.1, 0.09, 1)
    for s in (-1, 1):
        platte([(-0.018, 0), (0.018, 0), (0.0, 0.12)], 0.01, stoff("#e6ecf0"), (s * 0.5, -0.05, 0.4), linie=0.007, spitz=True)
    lache(0, -0.2, 0.5, 4, t=0.08)


def fleischknochen(t):
    from geraete import knochen

    with gruppe((0, 0, 0.14), (0, -35 + 6 * math.sin(TAU * t), 28 * math.sin(TAU * t))):
        knochen(stoff("#f6e6c8", schatten=0.74))
        klumpen([(0.05, 0, 0, 0.05), (0.085, 0, 0.03, 0.05), (0.09, 0, -0.03, 0.045)], stoff(BLUT), koernung=0.012, linie=0.01)
        for s in (-1, 1):
            kugel((0.11, -0.045, s * 0.03), 0.013, stoff(FLEISCH, matt=True), linie=0, fein=1)


def blutkissen(t):
    from geraete import kuschelkissen

    with gruppe((0, 0, 0.165), (0, 5 * math.sin(TAU * t), 14 * math.cos(TAU * t))):
        kuschelkissen("#f4d9dc", "#c4101c")
        spritzer(0.09, 0.07, -0.095, 0.045, 3, 6)
        spritzer(-0.11, -0.07, -0.095, 0.035, 5, 5)


def dinge_bilder(probe):
    satz = {
        "schneeball_blut": (6, 10, (256, 256), verfolger), "schneeball_ko_blut": (3, 8, (256, 256), lambda t: verfolger(t, True)),
        "leine_blut": (4, 1, (512, 224), lambda t: darmleine(0.36 * t * 4 / 3)), "seerose_blut": (1, 1, (480, 160), lambda t: augenrose()),
        "schwarm_blut": (6, 10, (256, 256), irrlichter), "ast_blut": (1, 1, (384, 128), lambda t: knochenast(True)),
        "ast_dunkel_blut": (1, 1, (384, 128), lambda t: knochenast(False)), "sofa_blut": (1, 1, (320, 192), lambda t: folterbank()),
        "knochen_blut": (6, 8, (128, 128), fleischknochen), "kissen_blut": (6, 8, (128, 128), blutkissen),
    }
    for name, (n, fps, groesse, bau) in satz.items():
        for i in range(1 if probe else n):
            szene(24)
            bau(i / n)
            yield name, n, fps, i, bild(f"blut/{name}_{i}", groesse, neigung=12 if name == "sofa_blut" else NEIGUNG)


# --- Menschen ---------------------------------------------------------------------------------


def besudelt(figur, umarmt):
    if figur == "ziel":
        laeufe(-0.5, 0.5, 0.33, -0.36, 5, 8, 0.2)
        lache(0.0, -0.3, 0.6, 6, t=0.1)
        spritzer(0.13, 0.52, -0.42, 0.05, 2)
    else:
        spritzer(-0.02, 0.47, -0.2, 0.055, 1)
        spritzer(0.05, 0.36, -0.2, 0.04, 4)
        laeufe(-0.07, 0.08, 0.345, -0.2, 3, 4, 0.12)
        lache(0, -0.05, 0.22, 2, t=0.09)


def zerrissen(figur):
    """Nach der Umarmung: Rumpf, Kopf und Glieder liegen verstreut in der Lache."""
    from geraete import auge_ko

    frau = figur == "checkpoint"
    haut, haar = ("#f2bd96", "#7a3f24") if frau else ("#d99a6c", "#4b4a52")
    hemd, hose = (stoff("#ffc93c", schatten=0.72), stoff("#3e5f9e", schatten=0.68)) if frau else (stoff("#c8453f", schatten=0.7), stoff("#5b6b52", schatten=0.68))
    if not frau:
        from menschen import bank
        bank()
    b = 0.23 if frau else 0.5
    lache(0, -0.2, b * 1.12, 9, t=0.13)
    # Unterleib steht noch, der Rücken ragt heraus
    sitz = 0.0 if frau else 0.3
    with gruppe((-0.03 if frau else 0.12, 0, sitz), (0, -4, 0)):
        for s in (-1, 1):
            if frau:
                rohr([(s * 0.05, 0, 0.32), (s * 0.068, -0.005, 0.2), (s * 0.075, 0, 0.05)], [0.066, 0.052, 0.047], hose, linie=0.014)
                klumpen([(s * 0.082 - 0.012, -0.03, 0.035, (0.06, 0.085, 0.036))], stoff("#ef5b4c"), koernung=0.011, linie=0.013)
            else:
                rohr([(s * 0.075, 0.0, 0.065), (s * 0.095, -0.17, 0.06), (s * 0.1, -0.2, -0.03), (s * 0.105, -0.19, -0.22)], [0.072, 0.066, 0.056, 0.047], hose, linie=0.014)
        oben = 0.36 if frau else 0.1
        klumpen([(0, 0, oben, (0.12, 0.09, 0.055)), (0, 0, oben - 0.05, (0.12, 0.09, 0.05))], hose, koernung=0.014, linie=0.015)
        klumpen([(-0.07 + 0.035 * i, -0.01, oben + 0.05 + 0.015 * (i % 2), 0.035) for i in range(5)], stoff(BLUT), koernung=0.012, linie=0.01)
        for i in range(4):
            kiste((0.0, 0.0, oben + 0.09 + 0.045 * i), (0.05, 0.05, 0.034), stoff(KNOCHEN), rund=0.012, linie=0.009)
        gedaerm([(0.05, -0.08, oben + 0.05), (0.12, -0.12, oben - 0.05), (0.06, -0.15, oben - 0.15), (0.14, -0.16, oben - 0.25), (0.05, -0.2, oben - 0.33)], 0.025)
        laeufe(-0.1, 0.1, oben + 0.02, -0.1, 3, 5, 0.2)
        for i in range(3):
            rohr([(-0.03 + 0.03 * i, -0.02, oben + 0.24), (-0.09 + 0.09 * i, -0.02, oben + 0.36 + 0.03 * (i % 2)), (-0.13 + 0.13 * i, -0.02, oben + 0.3)], [0.014, 0.012, 0.006], stoff(BLUT), linie=0.006, je=3)
    # Kopf liegt daneben
    with gruppe((-0.13 if frau else -0.42, -0.24, 0.115), (0, -62, 0), 0.72):
        klumpen([(0, 0.05, 0.03, 0.155), *[(0.14 * math.cos(a), 0.03, 0.14 * math.sin(a), 0.06) for a in (0.2, 0.9, 1.6, 2.3, 3.0)]], stoff(haar, licht=0.18), koernung=0.013, linie=0.015)
        kugel((0, -0.02, -0.01), (0.142, 0.135, 0.145), stoff(haut), linie=0.013)
        for s in (-1, 1):
            auge_ko((s * 0.055, -0.15, 0.02), 0.036, "kreuz")
        kugel((0, -0.15, -0.065), (0.035, 0.012, 0.045), stoff("#4a060c", matt=True), linie=0.006, fein=1)
        klumpen([(-0.03 + 0.03 * i, 0, -0.145, 0.034) for i in range(3)], stoff(BLUT), koernung=0.01, linie=0.009)
    # Arm
    x = 0.14 if frau else 0.42
    rohr([(x, -0.24, 0.05), (x + 0.06, -0.26, 0.06)], 0.04, stoff(BLUT), linie=0.011, je=1)
    rohr([(x - 0.13, -0.25, 0.045), (x - 0.02, -0.24, 0.055)], 0.03, stoff(haut), linie=0.011, je=2)
    rohr([(x - 0.03, -0.24, 0.055), (x + 0.05, -0.255, 0.06)], 0.044, hemd, linie=0.012, je=2)


def menschen_bilder(probe):
    import stil
    from functools import partial
    from menschen import bank, frau, ziel

    figuren = {"checkpoint": (frau, (256, 256)), "ziel": (lambda t, u: ziel(t, u, bank), (384, 256))}
    for figur, (bau, groesse) in figuren.items():
        for art, n in (("", 4), ("_umarmt", 4), ("_tot", 1)):
            name = f"{figur}{art}_blut"
            for i in range(1 if probe else n):
                szene(24)
                stil.kamera(groesse, neigung=7)
                if art == "_tot":
                    zerrissen(figur)
                else:
                    bau(i / n, art == "_umarmt")
                    besudelt(figur, art == "_umarmt")
                yield name, n, 7, i, bild(f"blut/{name}_{i}", groesse)


# --- Hunde und Körperteile --------------------------------------------------------------------


def toter_hund(name):
    """Liegt mit gebrochenem Blick in seiner Lache, der Bauch ist offen."""
    from hund_einsatz import hund_einsetzen

    lache(0, -0.1, 0.42, len(name), t=0.16)
    hund_einsetzen(name, "arm", (0.02, 0, 0.0), -16, 0.86, kopf=(-34, -14, 16), hals=4, augen="zugekniffen", maul=0.55)
    gedaerm([(0.02, -0.2, 0.13), (0.1, -0.27, 0.05), (0.02, -0.3, 0.04), (-0.08, -0.29, 0.05), (-0.12, -0.3, 0.035), (-0.22, -0.28, 0.04)], 0.024)
    spritzer(-0.05, 0.17, -0.24, 0.05, 3)
    rippen((0.03, -0.19, 0.12), 0.09)


def hunde_bilder(probe):
    import stil

    for name in ("gaius", "tschiggi", "hera"):
        szene(32)
        stil.kamera((256, 256), neigung=7)
        toter_hund(name)
        yield f"hund_{name}_blut", 1, 1, 0, bild(f"blut/hund_{name}_0", (256, 256))


FELL, WEISS = "#e9e0d0", "#ffffff"


def teil(art):
    """Fliegende Stücke, um die Mitte gebaut: Bein, Rippen, Darm, Pfote, Hirn, Auge."""
    with gruppe((0, 0, 0.2)):
        if art == "bein":
            rohr([(-0.13, 0, 0.09), (0.0, 0, 0.02), (0.05, 0, -0.1)], [0.055, 0.045, 0.034], stoff(FELL), linie=0.013)
            klumpen([(0.06, -0.01, -0.12, 0.045), (0.1, -0.02, -0.13, 0.035)], stoff(WEISS), koernung=0.011, linie=0.012)
            klumpen([(-0.15, 0, 0.1, 0.05), (-0.13, 0, 0.13, 0.035)], stoff(BLUT), koernung=0.011, linie=0.01)
            knochenstab((-0.15, 0, 0.1), (-0.2, 0, 0.13), 0.016)
        elif art == "rippen":
            klumpen([(-0.1, 0.03, -0.02, 0.08), (0, 0.03, -0.03, 0.09), (0.1, 0.03, -0.02, 0.07)], stoff(BLUT), koernung=0.02, linie=0.012)
            rippen((0, -0.03, -0.05), 0.15)
        elif art == "darm":
            gedaerm([(-0.17, 0, 0.0), (-0.1, 0, 0.1), (-0.03, 0, -0.05), (0.04, 0, 0.09), (0.1, 0, -0.07), (0.17, 0, 0.04)], 0.032)
        elif art == "ohr":
            klumpen([(0, 0, 0.05 - 0.035 * i, (0.07 - 0.006 * i, 0.03, 0.045)) for i in range(5)], stoff("#45413f"), koernung=0.012, linie=0.013)
            klumpen([(-0.03 + 0.03 * i, 0, 0.1, 0.03) for i in range(3)], stoff(BLUT), koernung=0.01, linie=0.009)
        elif art == "brocken":
            klumpen([(-0.05, 0, 0, 0.07), (0.05, 0, 0.02, 0.065), (0, 0, -0.05, 0.06)], stoff("#a50f1a"), koernung=0.016, linie=0.013)
            kugel((0.02, -0.06, 0.03), 0.02, stoff(FLEISCH, matt=True), linie=0, fein=1)
        else:
            kugel((0, 0, 0), 0.075, stoff("#fff4ee"), linie=0.013)
            kugel((0.01, -0.06, 0.01), (0.036, 0.02, 0.036), stoff("#6a3a1a", matt=True), linie=0, fein=1)
            kugel((0.01, -0.078, 0.01), (0.018, 0.01, 0.018), stoff("#140203", matt=True), linie=0, fein=1)
            rohr([(-0.06, 0.01, -0.02), (-0.13, 0.01, -0.06), (-0.17, 0.01, -0.03)], [0.02, 0.014, 0.008], stoff(BLUT), linie=0.008)


TEILE = ("bein", "rippen", "darm", "ohr", "brocken", "auge")


def teile_bilder(probe):
    for art in TEILE:
        szene(24)
        teil(art)
        yield f"stueck_{art}", 1, 1, 0, bild(f"blut/stueck_{art}", (128, 128), neigung=4)
    szene(24)
    lache(0, -0.2, 0.42, 3, t=0.24)
    for w, q, g in ((0.4, 0.62, 0.05), (2.7, 0.6, 0.06), (3.6, 0.63, 0.035), (5.7, 0.6, 0.05)):
        lache(0.8 * q * math.cos(w), -0.2 + q * 0.32 * math.sin(w), g * 0.8, 2, t=g * 0.6)
    yield "stueck_lache", 1, 1, 0, bild("blut/stueck_lache", (320, 96), neigung=24)


# --- Zierde -----------------------------------------------------------------------------------


def berg():
    for x, y, z, g, d in ((-0.24, 0, 0.1, 0.13, -12), (0.03, -0.05, 0.11, 0.14, 6), (0.29, 0, 0.1, 0.12, 14), (-0.1, 0.04, 0.3, 0.125, 9), (0.16, 0.03, 0.29, 0.12, -9), (0.03, 0.02, 0.47, 0.12, 3)):
        schaedel((x, y, z), g, d)
    lache(0, -0.12, 0.42, 1, t=0.12)


def galgen():
    m = stoff("#6a3a2a", muster=("holz", "#54291c", 7, 2))
    kiste((-0.35, 0.05, 0), (0.1, 0.1, 1.9), m, rund=0.015, unten=True)
    kiste((0.05, 0.05, 1.82), (0.95, 0.09, 0.09), m, rund=0.015)
    rohr([(-0.32, 0.05, 1.45), (0.0, 0.05, 1.8)], 0.035, m, linie=0.012, je=1)
    rohr([(0.25, 0, 1.8), (0.25, 0, 1.3)], 0.016, stoff("#d9c08a"), linie=0.009, je=1)
    klumpen([(0.25, 0, 0.98 - 0.09 * i, (0.11, 0.08, 0.08)) for i in range(4)], stoff("#5a6b7a"), koernung=0.02, linie=0.014)
    kugel((0.28, -0.01, 1.2), (0.105, 0.1, 0.12), stoff("#c9b39a"), linie=0.012)
    for s in (-1, 1):
        rohr([(0.25 + s * 0.11, 0, 1.03), (0.25 + s * 0.15, 0, 0.72)], 0.032, stoff("#c9b39a"), linie=0.011, je=2)
        from geraete import auge_ko
        auge_ko((0.28 + s * 0.04, -0.11, 1.21), 0.026, "kreuz")
    klumpen([(0.18 + 0.05 * i, 0, 0.62, 0.04) for i in range(4)], stoff(BLUT), koernung=0.012, linie=0.01)
    gedaerm([(0.2, -0.05, 0.6), (0.27, -0.06, 0.45), (0.2, -0.06, 0.32), (0.29, -0.06, 0.2)], 0.024)
    lache(0.25, -0.05, 0.26, 7, t=0.1)


def pfaehle():
    for x, h, k in ((-0.25, 0.75, 1), (0.05, 1.0, 2), (0.32, 0.62, 3)):
        rohr([(x, 0, 0), (x + 0.02, 0, h)], [0.035, 0.022], stoff("#6a3a2a"), linie=0.012, je=2)
        schaedel((x + 0.02, -0.03, h), 0.115, (k - 2) * 9)
        laeufe(x - 0.02, x + 0.03, h - 0.12, -0.05, k, 2, 0.2)


def hand():
    """Eine Hand greift aus dem Boden."""
    haut = stoff("#9fae8a", schatten=0.7)
    klumpen([(0.13 * math.cos(w), 0.05 * math.sin(w), 0.02, 0.055) for w in [TAU * i / 8 for i in range(8)]], stoff("#5a3a30"), koernung=0.02, linie=0.012)
    rohr([(0, 0, 0), (0.02, 0, 0.2), (-0.01, 0, 0.34)], [0.05, 0.043, 0.05], haut, linie=0.013)
    for i, (dx, l) in enumerate(((-0.1, 0.1), (-0.055, 0.17), (-0.01, 0.19), (0.035, 0.17), (0.075, 0.12))):
        rohr([(dx * 0.5, -0.01, 0.35), (dx, -0.03, 0.36 + l * 0.6), (dx * 1.1 - 0.02, -0.07, 0.35 + l)], [0.02, 0.018, 0.012], haut, linie=0.01, je=4)
    laeufe(-0.03, 0.04, 0.3, -0.05, 2, 3, 0.16)


def gerippe():
    rippen((0, 0, 0.12), 0.32)
    schaedel((-0.42, -0.05, 0.13), 0.13, -24)
    knochenstab((0.38, -0.08, 0.05), (0.62, -0.1, 0.08), 0.026)
    lache(0, -0.14, 0.45, 8, t=0.09)


def hackstock():
    zylinder((0, 0, 0), 0.24, 0.32, stoff("#7a4a34", muster=("holz", "#633824", 7, 2)), rund=0.02)
    zylinder((0, 0, 0.32), 0.215, 0.012, stoff(BLUT), linie=0)
    laeufe(-0.17, 0.17, 0.32, -0.19, 5, 6, 0.24)
    rohr([(0.1, 0, 0.42), (0.5, 0, 0.78)], 0.026, stoff("#a5703f"), linie=0.012, je=1)
    platte([(-0.02, 0.3), (0.17, 0.42), (0.1, 0.56), (-0.1, 0.44)], 0.03, stoff("#cfd6dc"), (0, 0, 0), linie=0.011)
    platte([(-0.1, 0.44), (-0.02, 0.3), (0.02, 0.325), (-0.055, 0.465)], 0.034, stoff(BLUT, matt=True), (0, -0.002, 0), linie=0)
    lache(-0.05, -0.12, 0.36, 5, t=0.12)


def fleisch():
    """Fleischerhaken an einem Gestell, daran ein Rumpf."""
    m = stoff("#7c828c")
    for s in (-1, 1):
        rohr([(s * 0.42, 0.05, 0), (s * 0.42, 0.05, 1.5)], 0.028, m, linie=0.012, je=1)
    rohr([(-0.46, 0.05, 1.48), (0.46, 0.05, 1.48)], 0.028, m, linie=0.012, je=1)
    for x in (-0.18, 0.2):
        fleischhaken(x, 1.2, 1.48, 0)
        klumpen([(x, 0, 1.08 - 0.1 * i, (0.13 - 0.012 * abs(i - 2), 0.1, 0.09)) for i in range(5)], stoff("#b8313c" if x < 0 else "#d8848a"), koernung=0.022, linie=0.014)
        for i in range(3):
            rohr([(x - 0.09, -0.08, 0.98 - 0.1 * i), (x, -0.12, 0.96 - 0.1 * i), (x + 0.09, -0.08, 0.99 - 0.1 * i)], 0.017, stoff(KNOCHEN), linie=0.007, je=3)
        laeufe(x - 0.06, x + 0.06, 0.62, -0.04, int(x * 10) + 5, 3, 0.3)
    lache(0, -0.05, 0.4, 3, t=0.1)


DEKO = {
    "berg": (berg, (256, 192)), "galgen": (galgen, (288, 448)), "pfaehle": (pfaehle, (224, 288)), "hand": (hand, (160, 176)),
    "gerippe": (gerippe, (320, 144)), "hackstock": (hackstock, (256, 224)), "fleisch": (fleisch, (256, 352)),
}


def deko_bilder(probe):
    from welten import _aufstellen

    for name, (bau, g) in DEKO.items():
        szene(24)
        bau()
        yield f"deko_blut_{name}", 1, 1, 0, _aufstellen(bild(f"deko/blut_{name}", (g[0] + 128, g[1] + 128), neigung=8, standlinie=80))


# --- Ablauf -----------------------------------------------------------------------------------

BLAETTER = {"geraete": geraete_bilder, "dinge": dinge_bilder, "menschen": menschen_bilder, "hunde": hunde_bilder, "teile": teile_bilder, "deko": deko_bilder}


if __name__ == "__main__":
    from packen import atlas, teil_schreiben
    from heimweg import WELTEN
    from welten import _alt

    probe = "--probe" in sys.argv
    for blatt in gewaehlt(BLAETTER):
        bilder, sprites = {}, {}
        for name, n, fps, i, pfad in BLAETTER[blatt](probe):
            bilder[f"{name}_{i}"] = pfad
            sprites[name] = (n, fps)
        if probe:
            continue
        seiten = atlas(f"blut_{blatt}", bilder, 80)
        if len(seiten) != 1:
            raise SystemExit(f"blut_{blatt}: mehr als eine Atlasseite")
        teil_schreiben("welt", {"sprites": {n: {"atlas": seiten[0], "frames": [f"{n}_{i}" for i in range(z)], "fps": fps} for n, (z, fps) in sprites.items()}})
        if blatt == "deko":
            teil_schreiben("welt", {"worlds": {w: {**_alt(w), "deko": list(sprites)} for w in WELTEN if w.endswith("_blut")}})
