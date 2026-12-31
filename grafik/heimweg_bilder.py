"""Kapitelbilder 6 bis 14, Schlussbild des Heimwegs (1600 × 900) und die Nachtfassung der Karte.

grafik/blender.sh grafik/heimweg_bilder.py [6 … 14 schluss karte] [--probe]
Auf breiten Handys zeigt das Spiel nur die mittleren 60 Prozent der Höhe, dort liegt alles Wichtige.
"""
import math
import random
import sys

from PIL import Image

import albtraum as grauen
import haus as hausteile
import karte as tagkarte
from formen import (
    TAU, beleuchte, bild, blatt_umriss, durchsichtig, gewaehlt, grasbueschel, gruppe, kiste, klumpen, kugel, leuchtend, misch,
    perspektive, platte, polster, rohr, stimmung, stoff, szene, tuch, verlauf,
)
from geraete import geraet_stellen, schlitten, sofa
from geschichte import GROESSE, boden, staub, strich, teppich, vordergras
from haus import dorfhaus, haus
from heimweg import seerose, sprenger, waescheleine
from hund_einsatz import hund_einsetzen
from packen import teil_schreiben, webp
from welten import blume, busch, gipfel, laubbaum, schilf, tanne, wolke, zaun

GERAETE = ("backofen", "geschirrspueler", "waschmaschine", "tumbler")


def himmel(stufen):
    with leuchtend():
        kiste((0, 60, 10), (160, 0.1, 60), verlauf(stufen), rund=0, linie=0)


def scheibe(x, z, r, farbe, hof, y=58.0):
    """Mond oder Sonne mit weichem Hof."""
    with leuchtend():
        for k in range(5):
            kugel((x, y + 0.2 * (k + 1), z), (r * (1.3 + 0.4 * k), 0.02, r * (1.3 + 0.4 * k)), durchsichtig(hof, 0.1), linie=0, fein=3)
        kugel((x, y, z), (r, 0.05, r), stoff(farbe, matt=True), linie=0, fein=3)


def sterne(n, start, unten=5.0):
    r = random.Random(start)
    with leuchtend():
        for _ in range(n):
            g = r.uniform(0.05, 0.13)
            kugel((r.uniform(-26, 26), 58.5, r.uniform(unten, 17)), (g, 0.02, g), stoff(r.choice(("#ffffff", "#ffeec2")), matt=True), linie=0, fein=0.5)


def gluehen(x, y, z, g=0.05):
    with leuchtend():
        for k in range(3):
            kugel((x, y + 0.02 * (k + 1), z), (g * (1.7 + k * 0.9),) * 3, durchsichtig("#dfff6a", 0.16), linie=0, fein=1)
        kugel((x, y, z), g, stoff("#f6ffa0", matt=True), linie=0.006)


def berge():
    """Ivy schiebt Ronja auf dem Schlitten an, hinter der Kuppe lugen die Geräte hervor."""
    himmel([(-2, "#ffe0a4"), (5, "#ffb183"), (11, "#d97f95"), (22, "#6f5aa6")])
    perspektive((0.0, -9.2, 1.75), (0.0, 0, 1.15), 46)
    scheibe(7.5, 7.0, 2.0, "#fff0b8", "#ffe2a0")
    beleuchte((0.95, 0.62, 0.70, 1.0))
    stimmung("#dfecf8", 0.35, "#8ea6c4", 1.0)
    for i, (x, b, h) in enumerate(((-11, 15, 11), (0, 13, 8), (15, 15, 10))):
        gipfel(x, -1, b, h, 50 - i, i + 3)
    beleuchte((0.98, 0.74, 0.80, 1.0))
    stimmung("#dfecf8", 0.12, "#5f6b85", 1.2)
    for i, n in enumerate(GERAETE):
        geraet_stellen(n, (-4.3 + 0.95 * i, 5.4, 0.72 + 0.08 * (i % 2)), 24, 1.2, beine=0.0)
    klumpen([(-5.5 + 0.8 * i, 4.4, 0.1 + 0.12 * math.sin(i * 1.7), (0.75, 0.8, 0.42)) for i in range(8)], stoff("#eef5fc", schatten=0.86), koernung=0.05, linie=0.014)
    for i, (x, h) in enumerate(((-6.4, 2.6), (4.9, 2.9), (6.1, 2.1))):
        tanne((x, 7.0, -0.1), h, "#5f8f8a", i, schnee=1)
    stimmung()

    def hang(x):
        return 1.0 / (1 + math.exp((x + 0.3) * 1.2))
    tuch(lambda u, v: (-7 + 14 * u, -7 + 11 * v, hang(-7 + 14 * u) + 0.03 * math.sin(u * 40 + v * 9)), stoff("#f4f9fe", schatten=0.86), 0.05, nu=120, nv=40)
    x = 0.75
    with gruppe((x, 0.0, hang(x) + 0.05), (0, 17, 0), 1.95):
        schlitten()
    hund_einsetzen("ronja", "sitz", (x + 0.02, -0.05, hang(x) + 0.62), -28, 1.7, kopf=(-20, 10, 0), ohr=(0.8, 0.8), maul=0.95)
    hund_einsetzen("ivy", "lauf", (-1.35, 0.1, hang(-1.35) + 0.04), -10, 1.7, kopf=(-46, 4, 0), maul=1.0)
    staub((-0.45, -0.1, hang(-0.45)), 3, 0.1, 3, "#ffffff")
    for z in (0.75, 1.05, 1.5):
        strich(-3.7, -2.75 + 0.2 * z, -0.4, z + 0.6)
    for i, xg in enumerate((-2.2, 2.6)):
        grasbueschel((xg, -2.6, hang(xg) - 0.02), 0.32, stoff("#cfe2f1"), i, halme=8, breite=0.04, faecher=0.7, linie=0.01)


def dorf():
    """Tschiggi federt auf der Wäscheleine zwischen zwei Häusern, Ronja schaut hinauf, die Geräte schleichen hinterher."""
    himmel([(-2, "#4a5c96"), (6, "#27346a"), (22, "#121a40")])
    perspektive((0.0, -10.5, 1.8), (0.0, 0, 1.3), 46)
    scheibe(-1.5, 12.0, 1.3, "#fff6d8", "#cfdcff")
    sterne(50, 4)
    beleuchte((0.17, 0.21, 0.42, 0.8))
    hausteile.FENSTERLICHT = "#ffd36a"
    stimmung("#f3ead9", 0.25, "#8a7466", 1.2)
    farben = ("#f0d9b5", "#e8c4a5", "#d8dcc8", "#f3e4c4")
    for i in range(7):
        dorfhaus((-7.5 + i * 2.5, 13 + i % 2, 0), 2.3, 1.7 + 0.4 * (i % 3), farben[i % 4], ("#a85a42", "#b5684c")[i % 2], giebel=i % 2 == 0, tuer=False, start=i)
    stimmung()
    beleuchte((0.34, 0.38, 0.62, 0.85))
    boden("#cfc2ad")
    for i in range(13):
        y = -5.6 + i * 0.5
        for k in range(16):
            x = -5.8 + k * 0.78 + (0.39 if i % 2 else 0)
            kiste((x, y, 0.005), (0.75, 0.47, 0.03), stoff(misch("#d3cabb", "#bdb3a3", ((i * 7 + k * 5) % 6) / 6), matt=True), rund=0.012, linie=0.007)
    for x, f, d, s in ((-4.2, "#f3cf9a", "#b5583c", 1), (4.35, "#cfe0cf", "#a84f38", 2)):
        dorfhaus((x, 2.6, 0), 2.9, 1.9, f, d, start=s)
    beleuchte((0.58, 0.60, 0.84, 0.92))
    for i, n in enumerate(GERAETE):
        geraet_stellen(n, (-3.45 + 0.72 * i, 1.1 + 0.1 * (i % 2), 0), 26, 1.0, beine=(0.1, 0.4, 0.7, 0.9)[i], neigen=6)
    # Die Leine hängt unter Tschiggi durch
    with gruppe((1.35, 0.1, 0.0), groesse=1.75):
        waescheleine(0.22)
    beleuchte((0.82, 0.80, 0.98, 0.95))
    hund_einsetzen("tschiggi", "sprung", (1.35, -0.05, 1.42), -14, 1.4)
    for dx in (-0.55, 0.0, 0.55):
        strich(1.3 + dx, 1.31 + dx, -0.3, 1.1)
    hund_einsetzen("ronja", "sitz", (-0.65, -1.2, 0.02), -30, 1.7, kopf=(-14, 24, 0), maul=0.9)
    # Laterne vorn rechts
    with leuchtend():
        rohr([(3.35, -0.6, 0), (3.35, -0.6, 2.05)], 0.05, stoff("#1c2138"), linie=0.012)
        kiste((3.35, -0.62, 2.05), (0.3, 0.2, 0.42), stoff("#ffe08a", matt=True), rund=0.04, unten=True, linie=0.016)
        platte([(-0.24, 0), (0.24, 0), (0, 0.2)], 0.24, stoff("#1c2138"), (3.35, -0.62, 2.47), linie=0.012)
        for k in range(5):
            kugel((3.35, -0.4 + 0.02 * k, 2.26), (0.42 + 0.22 * k, 0.01, 0.42 + 0.22 * k), durchsichtig("#ffd36a", 0.09), linie=0, fein=2)


def bach():
    """Yuki hüpft von Seerose zu Seerose voraus, Ronja in der Weste hinterher, am Ufer zögern die Geräte im Regen."""
    himmel([(-2, "#9fb2bc"), (6, "#64788a"), (22, "#36455a")])
    perspektive((0.0, -9.0, 1.95), (0.0, 0, 1.1), 46)
    with leuchtend():
        for i in range(9):
            wolke(-20 + i * 5, 12.5 + (i % 3), 4.2, ("#46566a", "#526278", "#3c4b5e")[i % 3], y=52, start=i)
        q = random.Random(5)
        p = [(9.5, 11.5)]
        while p[-1][1] > 2.5:
            p.append((p[-1][0] + q.uniform(-1.3, 1.0), p[-1][1] - q.uniform(0.9, 1.6)))
        rohr([(a, 50, b) for a, b in p], [0.2 * (1 - 0.7 * k / len(p)) for k in range(len(p))], stoff("#fbf8ff", matt=True), linie=0, je=1)
    beleuchte((0.34, 0.46, 0.55, 0.7))
    kiste((0, 10, -0.5), (60, 60, 1.0), verlauf([(-0.1, "#4fb4e6"), (0.0, "#6cc4ec")]), rund=0, linie=0)
    stimmung("#dceef4", 0.2, "#5c6a50", 1.2)
    with gruppe((0, 22, 0), groesse=2.0):
        for i in range(14):
            busch((-9 + i * 1.4, 0, -0.05), 1.7, 0.75 + 0.25 * (i % 3), ("#79ad5e", "#8dbb66", "#6da35a")[i % 3], i + 40)
    stimmung()
    r = random.Random(4)
    for _ in range(40):
        kugel((r.uniform(-9, 9), r.uniform(-2, 15), 0.01), (r.uniform(0.2, 0.5), 0.05, 0.004), stoff("#e8f7fc", matt=True), linie=0, fein=0.5)
    # Ufer links mit den Geräten
    beleuchte((0.55, 0.64, 0.72, 0.8))
    klumpen([(-6.8 + 0.55 * i, 4.6 + 0.2 * math.sin(i * 2), -0.15, (0.8, 1.3, 0.4)) for i in range(9)], stoff("#8fbf62", schatten=0.8), koernung=0.07)
    for i, n in enumerate(GERAETE):
        geraet_stellen(n, (-4.75 + 0.74 * i, 4.4, 0.22), 24, 1.05, beine=0.0)
    beleuchte((0.72, 0.82, 0.86, 0.9))
    for x, y, g in ((-1.2, 0.0, 1.5), (1.65, 0.35, 1.5), (3.6, 1.1, 1.3), (0.2, -2.2, 1.2)):
        with gruppe((x, y, -0.12), groesse=g):
            seerose()
    beleuchte((0.86, 0.92, 0.95, 0.95))
    hund_einsetzen("ronja", "sprung", (-0.65, -0.05, 0.55), -14, 1.7, zubehoer=("weste",), maul=0.9)
    hund_einsetzen("yuki", "steh", (1.75, 0.2, 0.25), -160, 1.7, kopf=(40, 10, 0), maul=0.8)
    for x, h, i in ((-3.5, 1.4, 1), (3.75, 1.5, 2)):
        schilf((x, -0.9, -0.05), h, i)
    with leuchtend():
        for _ in range(90):
            x, z = r.uniform(-3.8, 3.8), r.uniform(0.0, 3.2)
            rohr([(x, -2.4, z), (x - 0.035, -2.4, z - 0.17)], 0.007, durchsichtig("#e3f1fa", 0.55), linie=0, je=1)


def wald():
    """Gaius zeigt Ronja die Glühwürmchen: Wo sie schweben, leuchten Äste auf. Zwischen den Stämmen blinzeln Augen."""
    himmel([(-2, "#2f5f6a"), (6, "#1a3550"), (22, "#0d1a34")])
    perspektive((0.0, -9.0, 1.6), (0.0, 0, 1.16), 46)
    scheibe(2.5, 12.0, 1.5, "#fff6d8", "#cfdcff")
    sterne(30, 8, 9)
    beleuchte((0.10, 0.20, 0.28, 0.7))
    stimmung("#faeac6", 0.2, "#b59a74", 1.0)
    r = random.Random(3)
    for i in range(13):
        x = -13 + i * 2.2 + r.uniform(-0.5, 0.5)
        rohr([(x, 20, 0), (x + 0.1, 20, 5), (x, 20, 12)], [0.42, 0.34, 0.28], stoff("#8a6a52"), linie=0)
    stimmung()
    boden("#6d7a56", ("flecken", "#5f6d4a", 1.6, 0.55))
    beleuchte((0.20, 0.32, 0.42, 0.75))
    tanne((-4.9, 6, 0), 4.2, "#5f8f4a", 3)
    tanne((5.3, 7, 0), 4.6, "#5f8f4a", 5)
    rohr([(3.75, 0.8, -0.1), (3.65, 0.8, 1.6), (3.8, 0.8, 4.4)], [0.46, 0.34, 0.32], stoff("#7d5a43", schatten=0.7, muster=("holz", "#6d4c38", 6, 0, 0.3)))
    with leuchtend():
        for x, z in ((-2.9, 1.7), (-0.9, 2.2), (-4.0, 1.15), (4.6, 1.3)):
            for s in (-1, 1):
                kugel((x + s * 0.13, 6.5, z), (0.085, 0.02, 0.1), stoff("#ffe27a", matt=True), linie=0, fein=1)
                kugel((x + s * 0.13 + 0.02, 6.4, z), (0.03, 0.02, 0.07), stoff("#101820", matt=True), linie=0, fein=1)
        # Leuchtende Äste führen nach rechts hinauf
        for i, (x, z) in enumerate(((0.95, 0.62), (2.05, 1.12), (3.1, 1.62))):
            for k in range(3):
                kugel((x, 0.9 + 0.02 * k, z), (0.58 + 0.1 * k, 0.02, 0.14 + 0.08 * k), durchsichtig("#d8ff7a", 0.15), linie=0, fein=2)
            rohr([(x - 0.48, 0.8, z), (x, 0.8, z + 0.02), (x + 0.48, 0.8, z)], [0.07, 0.08, 0.06], stoff("#c8f56a"), linie=0.016)
            for s in (-1, 1):
                platte(blatt_umriss(0.2, 0.11), 0.015, stoff("#f0ffa8", matt=True), (x + 0.22 * s, 0.7, z - 0.1), (0, 120 * s, 0), linie=0.011)
    for i in range(26):
        t = i / 25
        gluehen(-0.55 + 3.9 * t + 0.25 * math.sin(i * 2.4), -0.1 + 0.5 * math.sin(i * 1.3), 1.15 + 1.3 * t + 0.34 * math.sin(i * 1.7), 0.028 + 0.012 * (i % 3))
    beleuchte((0.72, 0.84, 0.80, 0.9))
    hund_einsetzen("gaius", "sitz", (-2.35, 0.2, 0), -34, 1.72, kopf=(-18, 18, 0), maul=0.6)
    hund_einsetzen("ronja", "steh", (-0.75, -0.35, 0), -22, 1.8, kopf=(-26, 22, 0), ohr=(0.9, 0.9), maul=0.9)
    beleuchte((0.20, 0.34, 0.38, 0.75))
    for i, x in enumerate((-3.4, -1.9, 1.3, 2.9)):
        grasbueschel((x, -3.3, -0.05), 0.5, stoff("#5f9a4a"), i, 8, 0.05)


def garten():
    """Hera und Ronja rennen durch den Rasensprenger auf das Haus zu, die müden Geräte trotten hinterher."""
    himmel([(-2, "#fff0c8"), (4, "#ffd0b8"), (11, "#d9bfe0"), (22, "#93b6e6")])
    perspektive((0.0, -9.0, 1.7), (0.0, 0, 1.12), 46)
    scheibe(-9.5, 6.5, 2.1, "#fff3c4", "#ffe9b4")
    beleuchte((1.0, 0.82, 0.76, 0.95))
    hausteile.FENSTERLICHT = "#ffdc8a"
    boden("#86c653")
    stimmung("#f7e4dc", 0.35, "#6c7a78", 1.6)
    with gruppe((0, 24, 0), groesse=2.2):
        for i in range(12):
            busch((-9 + i * 1.6, 0, 0), 1.9, 1.3 + 0.3 * (i % 3), ("#7fb566", "#6fa35a", "#93bf6a")[i % 3], i)
    stimmung("#f7e4dc", 0.08, "#3a2a24", 1.1)
    haus((3.3, 9, 0), 1.05, 10)
    laubbaum((-5.6, 8, 0), 3.9, "#79bd4c", 3)
    stimmung()
    beleuchte((1.0, 0.90, 0.84, 1.0))
    zaun(-6.2, -0.4, 0, 0.85, 3.6, abstand=0.28)
    for i, n in enumerate(GERAETE):
        geraet_stellen(n, (-4.15 + 0.74 * i, 2.2 + 0.1 * (i % 2), 0), 26, 1.0, beine=(0.1, 0.45, 0.7, 0.95)[i], neigen=5)
    with gruppe((1.0, 0.75, 0), groesse=1.15):
        sprenger(0.3)
    hund_einsetzen("ronja", "lauf", (-0.2, -0.4, 0.02), -14, 1.8, phase=0.05, maul=1.0)
    hund_einsetzen("hera", "lauf", (2.45, 0.0, 0.02), -14, 1.75, kopf=(-130, 6, 0), maul=0.9)
    r = random.Random(8)
    for _ in range(30):
        x, z = r.uniform(-0.3, 2.4), r.uniform(0.3, 2.9)
        g = r.uniform(0.025, 0.05)
        kugel((x, -0.9, z), (g * 0.8, g * 0.6, g * 1.3), stoff("#e6f7ff", schatten=0.86), linie=0.007)
    vordergras(4, -3.8)
    for i, (x, f) in enumerate(((-2.1, "#ffffff"), (-1.8, "#ffe27a"), (2.4, "#f7a8c0"), (2.7, "#ffffff"))):
        blume((x, -3.85, 0.0), 0.46, f, start=i)


def schluss():
    """Alle schlafen: Die Geräte lehnen am Sofa, darüber liegt die Decke, Ronja mittendrin, die Hunde davor."""
    perspektive((0.0, -8.8, 2.35), (0.0, 0, 1.2), 46)
    beleuchte((0.86, 0.70, 0.66, 1.0))
    kiste((0, 2.4, 2), (16, 0.1, 8), stoff("#a9bd97", matt=True, muster=("streifen", "#a1b58f", 4.5, 0, 0.5)), rund=0, linie=0)
    boden("#cf9258", ("streifen", "#c4864c", 3.1, 1, 0.5))
    kiste((0, 2.3, 0.16), (16, 0.12, 0.32), stoff("#fbf4e6"), rund=0.02)
    # Fenster: Draussen geht gerade die Sonne auf
    kiste((-2.5, 2.3, 2.45), (1.75, 0.16, 1.5), stoff("#fffaf0"), rund=0.03)
    with leuchtend():
        kiste((-2.5, 2.2, 2.45), (1.5, 0.04, 1.25), verlauf([(1.8, "#ffd9a8"), (2.4, "#f7b9b4"), (3.1, "#a9a4d8")]), rund=0, linie=0)
        for k in range(3):
            kugel((-2.15, 2.17 - 0.005 * k, 2.15), (0.2 + 0.09 * (2 - k), 0.004, 0.2 + 0.09 * (2 - k)), durchsichtig("#fff0b8", 0.35) if k < 2 else stoff("#fff3c4", matt=True), linie=0, fein=3)
    for a, b in (((0.07, 0.06, 1.25), (-2.5, 2.12, 2.45)), ((1.5, 0.06, 0.07), (-2.5, 2.12, 2.45))):
        kiste(b, a, stoff("#fffaf0"), rund=0.01)
    # Stehlampe rechts
    rohr([(3.2, 1.6, 0), (3.2, 1.6, 2.1)], 0.045, stoff("#8a5a38"))
    with leuchtend():
        platte([(-0.42, 0), (0.42, 0), (0.26, 0.55), (-0.26, 0.55)], 0.3, stoff("#ffe3a0", matt=True), (3.2, 1.5, 2.05), linie=0.016, rund=0.03)
        for k in range(5):
            kugel((3.2, 1.9 + 0.02 * k, 2.3), (0.75 + 0.35 * k, 0.01, 0.75 + 0.35 * k), durchsichtig("#ffd98a", 0.08), linie=0, fein=3)
    beleuchte((1.0, 0.86, 0.78, 1.0))
    with gruppe((0.0, 1.05, 0), groesse=3.3):
        sofa(decke=False)
    # Die Geräte sitzen auf dem Sofa, aneinandergelehnt, mit geschlossenen Augen
    for i, (n, x, neig) in enumerate((("backofen", -1.3, 7), ("geschirrspueler", -0.45, 5), ("waschmaschine", 0.5, -5), ("tumbler", 1.35, -8))):
        with gruppe((x, 0.75, 1.05), (0, neig, -4), 1.3):
            schlafend(n)

    def decke(u, v, h=0.0):
        """Liegt über den Bäuchen der Geräte und fällt vorn über die Sofakante."""
        x = -1.95 + 3.9 * u
        w = 0.05 * math.sin(u * 17) + 0.03 * math.sin(u * 31 + 2)
        if v > 0.55:
            t = (v - 0.55) / 0.45
            return (x, 0.12 + 0.42 * t, 1.1 + 0.1 * t + w * 0.7 * t + h)
        t = v / 0.55
        return (x + 0.04 * math.sin(v * 9), 0.0 + 0.12 * t + w * (1 - t) - h, 0.36 + 0.74 * t ** 0.8 + 0.03 * math.sin(u * 23) * (1 - t))
    tuch(decke, stoff("#9cc8ee", schatten=0.78), 0.05, nu=90, nv=50)
    for v0, v1 in ((0.05, 0.11), (0.15, 0.18)):
        tuch(lambda u, v, v0=v0, v1=v1: decke(u, v0 + (v1 - v0) * v, 0.034), stoff("#e8f5ff", matt=True), 0.004, nu=90, nv=2, linie=0)
    hund_einsetzen("ronja", "arm", (0.0, 0.0, 1.17), -14, 1.55, kopf=(-42, -6, 8), hals=26)
    teppich(0.0, -1.35, 3.0, 0.62)
    for name, x, y, d in (("hera", -2.75, -1.1, -10), ("gaius", -1.42, -1.5, -8), ("yuki", -0.02, -1.15, -12), ("tschiggi", 1.25, -1.5, -8), ("ivy", 2.85, -1.2, -170)):
        hund_einsetzen(name, "arm", (x, y, 0.08), d, 1.12, kopf=(-42 if d > -90 else 42, -6, 8), hals=22)
    with gruppe((-3.3, 0.9, 0.32), (-10, -8, 0)):
        polster((0, 0, 0), (0.62, 0.26, 0.56), stoff("#2f4a8a"), zipfel=0.1)
    # Schlafzeichen
    with leuchtend():
        for x, z, g in ((1.95, 2.02, 0.08), (2.13, 2.27, 0.11), (2.38, 2.6, 0.14)):
            ecken = [(x - g, z + g), (x + g, z + g), (x - g, z - g), (x + g, z - g)]
            for (xa, za), (xb, zb) in zip(ecken, ecken[1:]):
                rohr([(xa, 0.1, za), (xb, 0.1, zb)], 0.03, stoff("#ffffff", matt=True), linie=0, je=1)


def zimmer(wand, streifen, holz, dielen, fenster):
    """Stube von vorn: Wand, Boden, Sockel und ein Fenster mit Himmel."""
    kiste((0, 2.4, 2), (16, 0.1, 8), stoff(wand, matt=True, muster=("streifen", streifen, 4.5, 0, 0.5)), rund=0, linie=0)
    boden(holz, ("streifen", dielen, 3.1, 1, 0.5))
    kiste((0, 2.3, 0.16), (16, 0.12, 0.32), stoff("#fbf4e6"), rund=0.02)
    kiste((-2.3, 2.3, 2.45), (1.75, 0.16, 1.5), stoff("#fffaf0"), rund=0.03)
    with leuchtend():
        kiste((-2.3, 2.2, 2.45), (1.5, 0.04, 1.25), verlauf(fenster), rund=0, linie=0)
    for a, b in (((0.07, 0.06, 1.25), (-2.3, 2.12, 2.45)), ((1.5, 0.06, 0.07), (-2.3, 2.12, 2.45))):
        kiste(b, a, stoff("#fffaf0"), rund=0.01)


def daheim():
    """Ava und Ronja sausen durch die Stube, die Geräte trotten an ihre Plätze zurück."""
    perspektive((0.0, -9.0, 1.9), (0.0, 0, 1.15), 46)
    beleuchte((1.0, 0.88, 0.78, 1.0))
    zimmer("#a9bd97", "#a1b58f", "#cf9258", "#c4864c", [(1.8, "#ffe9b4"), (2.4, "#ffd0b8"), (3.1, "#a9c4e8")])
    with gruppe((2.55, 1.35, 0), groesse=2.2):
        sofa()
    for i, n in enumerate(GERAETE):
        geraet_stellen(n, (-3.5 + 0.92 * i, 1.35 + 0.1 * (i % 2), 0), 24, 1.2, beine=(0.1, 0.45, 0.7, 0.95)[i])
    teppich(0.2, -0.6, 3.1, 0.75)
    hund_einsetzen("ronja", "lauf", (-0.75, -0.7, 0.05), -14, 1.9, phase=0.05, maul=1.0)
    hund_einsetzen("ava", "sprung", (1.7, -0.6, 0.45), -14, 1.75, kopf=(-110, 6, 0), maul=0.9)
    staub((-1.75, -0.7, 0.1), 3, 0.1, 3)
    for z in (0.6, 0.95, 1.3):
        strich(-3.3, -2.3 + 0.2 * z, -0.8, z)


def blutmond(x, z, r):
    with leuchtend():
        for k in range(5):
            kugel((x, 58.2 + 0.2 * k, z), (r * (1.3 + 0.4 * k), 0.02, r * (1.3 + 0.4 * k)), durchsichtig("#ff2a1a", 0.12), linie=0, fein=3)
        kugel((x, 58, z), (r, 0.05, r), stoff("#e8402c", matt=True), linie=0, fein=3)
        for s in (-1, 1):
            kugel((x + s * r * 0.36, 57.8, z + r * 0.12), (r * 0.24, 0.05, r * 0.28), stoff("#6d0f12", matt=True), linie=0, fein=2)
        for i in range(5):
            kiste((x + (i - 2) * r * 0.17, 57.8, z - r * 0.45), (r * 0.05, 0.05, r * 0.24), stoff("#6d0f12", matt=True), rund=0, linie=0)


def albtraum_wald():
    """Ronja allein vor dem Blutwald, Gaius liegt zerfleischt am Weg, an den Ästen hängen die Opfer."""
    himmel([(-2, "#8a1814"), (6, "#3d0a12"), (22, "#120308")])
    perspektive((0.0, -9.0, 1.6), (0.0, 0, 1.16), 46)
    blutmond(4.5, 9.5, 2.0)
    beleuchte((0.16, 0.06, 0.07, 0.5))
    r = random.Random(3)
    for i in range(13):
        x = -13 + i * 2.2 + r.uniform(-0.5, 0.5)
        rohr([(x, 20, 0), (x + 0.1, 20, 5), (x, 20, 12)], [0.42, 0.34, 0.28], stoff("#8a6a52"), linie=0)
    for x in (-3.6, 3.7):
        rohr([(x, 2.5, -0.1), (x - 0.1, 2.5, 1.8), (x, 2.5, 5)], [0.55, 0.4, 0.36], stoff("#7d5a43", schatten=0.7))
        s = 1 if x < 0 else -1
        rohr([(x, 2.4, 3.1), (x + s * 0.9, 2.3, 3.3), (x + s * 1.9, 2.3, 3.15)], [0.18, 0.12, 0.05], stoff("#7d5a43", schatten=0.7))
    with leuchtend():
        for x in (-2.3, 2.3):
            grauen.gehaengter(x, 2.15, 2.1, 0.85, "#2a0508", mit=x < 0)
    beleuchte((0.62, 0.36, 0.36, 0.6))
    boden("#6d5a4a", ("flecken", "#5f4438", 1.6, 0.55))
    beleuchte((0.95, 0.72, 0.70, 0.85))
    with gruppe((1.45, -0.9, 0.02), groesse=1.75):
        grauen.toter_hund("gaius")
    with gruppe((3.1, 0.2, 0), groesse=1.3):
        grauen.pfaehle()
    with gruppe((-3.0, -0.4, 0), groesse=1.5):
        grauen.berg()
    hund_einsetzen("ronja", "steh", (-1.0, -0.8, 0.02), -18, 1.9, kopf=(-10, -4, 0), ohr=(0.1, 0.1), maul=0.2)


def albtraum_dorf():
    """Tschiggi liegt unter der Darmleine, die Geräte zerren an den Resten."""
    himmel([(-2, "#9a1c12"), (6, "#480c12"), (22, "#150408")])
    perspektive((0.0, -10.5, 1.8), (0.0, 0, 1.3), 46)
    blutmond(-1.5, 11.6, 1.7)
    beleuchte((0.24, 0.10, 0.10, 0.5))
    hausteile.FENSTERLICHT = "#ff3a1c"
    for i in range(7):
        dorfhaus((-7.5 + i * 2.5, 13 + i % 2, 0), 2.3, 1.7 + 0.4 * (i % 3), "#e8c4a5", "#a85a42", giebel=i % 2 == 0, tuer=False, start=i)
    beleuchte((0.42, 0.22, 0.22, 0.5))
    boden("#a89a8a", ("flecken", "#8a5a50", 1.2, 0.6))
    for x, d, s in ((-4.3, "#b5583c", 1), (4.4, "#a84f38", 2)):
        dorfhaus((x, 2.6, 0), 2.9, 1.9, "#d8c0a0", d, start=s)
    beleuchte((0.92, 0.66, 0.64, 0.85))
    with gruppe((1.0, 0.5, 0), groesse=2.0):
        grauen.darmleine(0.14)
    for n, x, y, g in (("backofen", -2.75, 0.3, 1.7), ("waschmaschine", -1.55, 0.8, 1.6), ("tumbler", 3.1, 0.3, 1.6)):
        with gruppe((x, y, 0), (0, 0, 24 if x < 0 else -14), g):
            grauen.geraet(n, "ruhe", 0.0)
    with gruppe((1.35, -1.5, 0.02), groesse=1.6):
        grauen.toter_hund("tschiggi")
    hund_einsetzen("ronja", "sprung", (-0.5, -1.6, 0.4), -14, 1.7, maul=0.8)


def albtraum_haus():
    """Das eigene Wohnzimmer als Schlachthaus: Hera auf dem Teppich, die Geräte warten schon."""
    perspektive((0.0, -9.0, 1.9), (0.0, 0, 1.15), 46)
    beleuchte((0.55, 0.24, 0.24, 0.6))
    zimmer("#a9bd97", "#93a583", "#b07a48", "#8a5230", [(1.8, "#ff4a1c"), (2.4, "#b01810"), (3.1, "#4a0a10")])
    with leuchtend():
        for k, (x, z, g) in enumerate(((-0.7, 2.75, 0.4), (1.3, 3.0, 0.5), (3.4, 2.4, 0.35), (-3.7, 2.2, 0.3))):
            grauen.spritzer(x, z, 2.28, g, k, 14)
            grauen.laeufe(x - 0.35, x + 0.35, z, 2.27, k, 6, 1.5)
        for x in (-0.2, 2.5):
            grauen.fleischhaken(x, 3.0, 4.6, 1.9)
            grauen.gehaengter(x, 2.2, 1.85, 0.8, "#4a0a10", mit=x < 0)
    beleuchte((0.98, 0.70, 0.66, 0.85))
    for n, x, y in (("tumbler", 0.35, 0.9), ("geschirrspueler", 1.45, 0.6), ("backofen", 2.55, 0.8), ("waschmaschine", 3.6, 0.4)):
        with gruppe((x, y, 0), (0, 0, 14), 1.75):
            grauen.geraet(n, "ruhe", 0.0)
    with gruppe((1.2, -1.5, 0.03), groesse=1.7):
        grauen.toter_hund("hera")
    with gruppe((-3.0, 0.5, 0), groesse=1.5):
        grauen.hackstock()
    hund_einsetzen("ronja", "steh", (-1.55, -1.0, 0.03), -14, 1.9, kopf=(-8, -4, 0), ohr=(0.1, 0.1), maul=0.5)


def schlafend(name):
    """Ein Gerät ohne Beine mit geschlossenen Augen: Lider liegen über den Augen."""
    import geraete

    vorher = geraete.auge

    def zu(ort, r, farbe=None, dick=None, **_):
        x, y, z = ort
        kugel(ort, (r * 1.02, r * 0.5, r * 1.02), stoff(LID[name], schatten=0.85), linie=r * 0.17)
        rohr([(x + r * 0.78 * math.cos(w), y - r * 0.5, z + r * 0.1 - r * 0.5 * math.sin(w)) for w in [math.pi * k / 8 for k in range(9)]], r * 0.13, stoff(geraete.TINTE, matt=True), linie=0)
    geraete.auge = zu
    try:
        geraete.BAU[name]("ruhe", 0.0)
    finally:
        geraete.auge = vorher


LID = {"waschmaschine": "#e6ebf2", "tumbler": "#f2b13a", "geschirrspueler": "#c9d3dc", "backofen": "#c9c2bd"}


def nachtkarte():
    """karte.py bei Nacht: gleiche Landschaft und gleicher Weg, dazu Mond, Sterne und Lichter."""
    beleuchte((0.27, 0.33, 0.62, 0.85))
    hausteile.FENSTERLICHT = "#ffd36a"
    tagkarte.landschaft()
    tagkarte.fluss()
    beleuchte((0.52, 0.52, 0.76, 0.85))
    tagkarte.weg()
    beleuchte((0.27, 0.33, 0.62, 0.85))
    tagkarte.boden()
    beleuchte((0.34, 0.40, 0.68, 0.88))
    tagkarte.orte()
    r = random.Random(2)
    with leuchtend():
        kugel((5.1, 40.5, 5.05), (0.24, 0.02, 0.24), stoff("#fff6d8", matt=True), linie=0, fein=2)
        for k in range(4):
            kugel((5.1, 40.6 + 0.02 * k, 5.05), (0.34 + 0.12 * k, 0.01, 0.34 + 0.12 * k), durchsichtig("#cfdcff", 0.12), linie=0, fein=2)
        for _ in range(60):
            g = r.uniform(0.008, 0.016)
            kugel((r.uniform(0, 10.24), 45, r.uniform(4.7, 5.7)), (g, 0.01, g), stoff("#ffffff", matt=True), linie=0, fein=0.5)
        for _ in range(26):
            x, z = r.uniform(3.6, 5.0), r.uniform(0.3, 3.4)
            kugel((x, 11, z), (0.045, 0.01, 0.045), durchsichtig("#d8ff7a", 0.3), linie=0, fein=1)
            kugel((x, 10.9, z), (0.017, 0.01, 0.017), stoff("#f4ffb8", matt=True), linie=0, fein=1)


BILDER = {"6": berge, "7": dorf, "8": bach, "9": wald, "10": garten, "11": daheim, "12": albtraum_wald, "13": albtraum_dorf, "14": albtraum_haus, "schluss": schluss, "karte": nachtkarte}

if __name__ == "__main__":
    probe = "--probe" in sys.argv
    for n in gewaehlt(BILDER):
        szene(8 if probe else 32)
        beleuchte(None)
        hausteile.FENSTERLICHT = None
        BILDER[n]()
        if n == "karte":
            p = bild("heimweg/karte_nacht", tagkarte.GROESSE, neigung=0, standlinie=0, mitte_x=tagkarte.B / 2)
        else:
            p = bild(f"heimweg/kapitel_{n}", GROESSE)
        if probe:
            continue
        im = Image.open(p).convert("RGB")
        if n == "karte":
            teil_schreiben("welt", {"karteNacht": webp(im, "geschichte/karte_nacht", 86)})
        elif n == "schluss":
            teil_schreiben("welt", {"heimwegSchluss": webp(im, "geschichte/heimweg_schluss", 82)})
        else:
            teil_schreiben("welt", {"kapitel": {n: webp(im, f"geschichte/kapitel_{n}", 82)}})
