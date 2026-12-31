"""Der Heimweg und der Albtraum (docs/spec.md §14 und §15): dieselben Orte zu einer anderen Tageszeit und die neuen Dinge darin.

grafik/blender.sh grafik/heimweg.py [berge_abend … garten_morgen haus_morgen wald_blut dorf_blut haus_blut dinge] [--nur=ebenen|mitte|abgrund|senke|boden|deko|ort] [--probe]
Die Szenen stammen aus welten.py und werden mit neuem Licht gerendert: Jede Farbe wird getönt (formen.beleuchte),
Himmel, Mond, Fenster und Laternen leuchten selbst. --probe: nur die Ebenen, klein, in den Arbeitsordner.
"""
import math
import random
import sys

import haus
import welten
from abgrund import ABGRUND, B as ABGRUND_B
from abschnitte import ABSCHNITTE
from formen import (
    TAU, beleuchte, bild, blatt_umriss, durchsichtig, gewaehlt, gruppe, kiste, klumpen, kugel, leuchtend, misch, platte, rohr, stimmung,
    stoff, szene, tuch, wiederholen, zylinder,
)
from geraete import schlitten, sternchen, tumbler
from packen import atlas, teil_schreiben, webp
from senke import SENKE, B as SENKE_B
from welten import W

# --- Himmel -----------------------------------------------------------------------------------


def sterne(n, start, unten=2.4):
    r = random.Random(start)
    for i in range(n):
        x, z, g = r.uniform(0, W), r.uniform(unten, 5.05), r.choice((0.008, 0.011, 0.016))
        kugel((x, 59, z), (g, 0.01, g), stoff(r.choice(("#ffffff", "#ffeec2", "#cfe0ff")), matt=True), linie=0, fein=0.4)


def schein(x, z, r, farbe, stufen=4, deckung=0.1, y=58.8):
    for k in range(stufen):
        kugel((x, y + 0.05 * k, z), (r * (1 + 0.45 * k), 0.01, r * (1 + 0.45 * k)), durchsichtig(farbe, deckung), linie=0, fein=2)


def mond(x, z, r):
    schein(x, z, r * 1.25, "#cfdcff")
    kugel((x, 58, z), (r, 0.02, r), stoff("#fff6d8", matt=True), linie=0, fein=3)
    for dx, dz, g in ((-0.3, 0.25, 0.2), (0.28, -0.1, 0.26), (-0.1, -0.42, 0.15)):
        kugel((x + dx * r, 57.9, z + dz * r), (g * r, 0.01, g * r), stoff("#efe2b4", matt=True), linie=0, fein=2)


def abend():
    schein(6.6, 2.75, 0.62, "#ffe2a0", 5, 0.13)
    kugel((6.6, 58, 2.75), (0.55, 0.02, 0.55), stoff("#fff0b8", matt=True), linie=0, fein=3)
    for x, z, b in ((1.6, 3.7, 1.5), (4.0, 4.3, 1.1), (8.9, 3.9, 1.4), (6.2, 3.55, 0.9)):
        kugel((x, 57, z), (b, 0.01, 0.045), stoff("#ffc48e", matt=True), linie=0, fein=2)
        kugel((x + 0.35, 57, z - 0.1), (b * 0.6, 0.01, 0.03), stoff("#ffd9a8", matt=True), linie=0, fein=2)


def nacht():
    sterne(110, 4)
    mond(8.7, 4.05, 0.4)


def waldnacht():
    sterne(80, 9, 3.0)
    mond(5.1, 4.1, 0.5)


def gewitter():
    r = random.Random(6)
    for i in range(16):
        x, z, g = (i + r.random() * 0.6) * W / 16, r.uniform(4.1, 4.95), r.uniform(0.5, 0.85)
        klumpen([(x + dx * g, 57 - i * 0.02, z + dz * g, (g * q, 0.1, g * q * 0.62)) for dx, dz, q in ((-0.5, 0, 0.5), (0, 0.12, 0.62), (0.5, -0.03, 0.5))],
                stoff(r.choice(("#46566a", "#526278", "#3c4b5e")), schatten=0.86, grenze=-0.1), koernung=0.06, linie=0)


def morgen():
    schein(1.2, 1.9, 0.75, "#ffe9b4", 5, 0.13)
    kugel((1.2, 58, 1.9), (0.6, 0.02, 0.6), stoff("#fff3c4", matt=True), linie=0, fein=3)
    for x, z, b in ((3.4, 3.9, 1.3), (6.3, 4.4, 1.6), (9.2, 3.7, 1.1)):
        kugel((x, 57, z), (b, 0.01, 0.05), stoff("#ffd3c4", matt=True), linie=0, fein=2)


def blutnacht():
    """Blutmond mit Totenkopf hinter schwarzen Schwaden."""
    schein(7.2, 3.75, 0.95, "#ff2a1a", 5, 0.1)
    kugel((7.2, 58, 3.75), (0.78, 0.02, 0.78), stoff("#e8402c", matt=True), linie=0, fein=3)
    for dx, dz, b, h in ((-0.27, 0.1, 0.19, 0.22), (0.27, 0.1, 0.19, 0.22), (0, -0.2, 0.07, 0.12)):
        kugel((7.2 + dx, 57.9, 3.75 + dz), (b, 0.01, h), stoff("#6d0f12", matt=True), linie=0, fein=2)
    for i in range(5):
        kiste((7.2 - 0.26 + 0.13 * i, 57.9, 3.3), (0.035, 0.01, 0.17), stoff("#6d0f12", matt=True), rund=0.01, linie=0)
    for x, z, b in ((1.4, 4.2, 1.7), (4.2, 3.6, 1.5), (8.6, 4.5, 1.5), (7.0, 3.25, 1.1), (2.6, 3.1, 1.0)):
        kugel((x, 57, z), (b, 0.01, 0.07), stoff("#2a070c", matt=True), linie=0, fein=2)


# licht: je Ebene (hinten, Mitte, vorne), boden: Kacheln, Zierde und Lücken. Der Boden bleibt heller als die Ferne,
# damit der Weg auch nachts sofort zu lesen ist.
WELTEN = {
    "berge_abend": {
        "ort": "berge", "himmel": ([(0.8, "#ffe0a4"), (2.2, "#ffb183"), (3.6, "#d97f95"), (5.2, "#6f5aa6")], abend),
        "licht": ((0.98, 0.62, 0.68, 1.0), (0.95, 0.60, 0.66, 1.0), (0.82, 0.55, 0.70, 1.0)), "boden": (1.0, 0.78, 0.80, 1.0), "fenster": None,
    },
    "dorf_nacht": {
        "ort": "dorf", "himmel": ([(0.8, "#3d4f86"), (2.4, "#27346a"), (5.2, "#121a40")], nacht),
        "licht": ((0.13, 0.17, 0.36, 0.75), (0.17, 0.21, 0.42, 0.8), (0.14, 0.18, 0.36, 0.8)), "boden": (0.40, 0.45, 0.74, 0.85), "fenster": "#ffd36a",
    },
    "bach_gewitter": {
        "ort": "bach", "himmel": ([(0.8, "#8ea2ae"), (2.6, "#64788a"), (5.2, "#36455a")], gewitter),
        "licht": ((0.30, 0.38, 0.47, 0.55), (0.30, 0.40, 0.46, 0.6), (0.26, 0.36, 0.42, 0.65)), "boden": (0.52, 0.62, 0.70, 0.75), "fenster": None,
    },
    "wald_nacht": {
        "ort": "wald", "himmel": ([(0.6, "#2c5562"), (2.6, "#1a3550"), (5.2, "#0d1a34")], waldnacht),
        "licht": ((0.07, 0.15, 0.24, 0.6), (0.09, 0.17, 0.26, 0.65), (0.06, 0.12, 0.18, 0.7)), "boden": (0.32, 0.46, 0.60, 0.8), "fenster": None,
    },
    "garten_morgen": {
        "ort": "garten", "himmel": ([(0.8, "#fff0c8"), (2.0, "#ffd0b8"), (3.6, "#d9bfe0"), (5.2, "#93b6e6")], morgen),
        "licht": ((1.0, 0.80, 0.78, 0.9), (1.0, 0.82, 0.74, 0.95), (0.80, 0.70, 0.72, 0.95)), "boden": (1.0, 0.88, 0.80, 1.0), "fenster": "#ffdc8a",
    },
    "haus_morgen": {
        "ort": "haus", "himmel": ([(0.8, "#fff0c8"), (2.0, "#ffd0b8"), (3.6, "#d9bfe0"), (5.2, "#93b6e6")], morgen),
        "licht": ((1.0, 0.84, 0.72, 1.0), (1.0, 0.85, 0.72, 1.0), (0.92, 0.76, 0.68, 1.0)), "boden": (1.0, 0.90, 0.78, 1.0), "fenster": None,
    },
    # Der Albtraum: Der Boden bleibt deutlich heller als alles dahinter, sonst wäre er unfair statt schwer.
    "wald_blut": {
        "ort": "wald", "himmel": ([(0.6, "#7a1414"), (2.6, "#3d0a12"), (5.2, "#120308")], blutnacht),
        "licht": ((0.20, 0.05, 0.06, 0.5), (0.17, 0.07, 0.08, 0.45), (0.10, 0.03, 0.04, 0.5)), "boden": (0.62, 0.36, 0.36, 0.55), "fenster": None,
    },
    "dorf_blut": {
        "ort": "dorf", "himmel": ([(0.6, "#8a1c12"), (2.6, "#480c12"), (5.2, "#150408")], blutnacht),
        "licht": ((0.22, 0.07, 0.07, 0.5), (0.24, 0.10, 0.10, 0.45), (0.13, 0.05, 0.06, 0.5)), "boden": (0.66, 0.42, 0.42, 0.5), "fenster": "#ff3a1c",
    },
    "haus_blut": {
        "ort": "haus", "himmel": ([(0.6, "#a02010"), (2.6, "#5a0e12"), (5.2, "#1a0408")], blutnacht),
        "licht": ((0.26, 0.08, 0.08, 0.5), (0.26, 0.10, 0.10, 0.5), (0.14, 0.05, 0.05, 0.5)), "boden": (0.70, 0.40, 0.38, 0.6), "fenster": None,
    },
}


def stelle_ein(welt, licht):
    v = WELTEN[welt]
    welten.HIMMEL = v["himmel"]
    haus.FENSTERLICHT = v["fenster"]
    beleuchte(licht)


def glanzlichter(welt, i):
    """Was es nur nachts gibt: Laternen im Dorf, Augenpaare und Glühwürmchen im Wald, Morgennebel im Garten."""
    r = random.Random(11 + i)
    if welt.endswith("_blut"):
        from albtraum import schauplatz
        with leuchtend():
            schauplatz(welt, i, r)
        return
    with leuchtend():
        if welt == "dorf_nacht" and i == 1:
            for x in (0.9, 3.4, 6.2, 8.6):
                rohr([(x, 0.6, 0.85), (x, 0.6, 2.05)], 0.028, stoff("#1c2138"), linie=0)
                kiste((x, 0.55, 2.05), (0.17, 0.1, 0.24), stoff("#ffe08a", matt=True), rund=0.03, unten=True, linie=0.012)
                platte([(-0.14, 0), (0.14, 0), (0, 0.13)], 0.1, stoff("#1c2138"), (x, 0.55, 2.29), linie=0)
                schein(x, 2.17, 0.22, "#ffd36a", 5, 0.055, y=0.5)
        if welt == "wald_nacht" and i == 1:
            for _ in range(5):
                x, z = r.uniform(0.5, W - 0.5), r.uniform(1.25, 2.3)
                for s in (-1, 1):
                    kugel((x + s * 0.06, 0.3, z), (0.032, 0.01, 0.04), stoff("#ffe27a", matt=True), linie=0, fein=1)
                    kugel((x + s * 0.06, 0.28, z), (0.01, 0.01, 0.03), stoff("#101820", matt=True), linie=0, fein=1)
        if welt == "wald_nacht" and i > 0:
            for _ in range(26):
                x, z = r.uniform(0, W), r.uniform(1.0, 3.6)
                kugel((x, 0.2, z), (0.05, 0.01, 0.05), durchsichtig("#d8ff7a", 0.25), linie=0, fein=1)
                kugel((x, 0.18, z), (0.018, 0.01, 0.018), stoff("#f4ffb8", matt=True), linie=0, fein=1)
        if welt == "garten_morgen" and i == 1:
            for x, z, b in ((1.2, 1.12, 1.9), (4.9, 1.05, 2.3), (8.6, 1.15, 2.0)):
                kugel((x, 0.3, z), (b, 0.01, 0.13), durchsichtig("#fff4e6", 0.34), linie=0, fein=3)
                kugel((x + 0.5, 0.28, z - 0.09), (b * 0.7, 0.01, 0.09), durchsichtig("#ffffff", 0.3), linie=0, fein=3)


# --- Bilder -----------------------------------------------------------------------------------


def rahmen(welt, **felder):
    teil_schreiben("welt", {"worlds": {welt: {**welten._alt(welt), **felder}}})


def ebene(welt, bau, i, name, probe):
    szene(8 if probe else 16)
    stelle_ein(welt, WELTEN[welt]["licht"][i])
    bau()
    glanzlichter(welt, i)
    wiederholen(W)
    if probe:
        return bild(f"probe/{name}", (1024, 512), neigung=0, standlinie=0, mitte_x=W / 2)
    return bild(f"welten/{name}", (2048, 1024), neigung=0, standlinie=0, mitte_x=W / 2)


def ebenen(welt, probe=False):
    pfade = []
    for i, bau in enumerate(welten.EBENEN[WELTEN[welt]["ort"]]):
        p = ebene(welt, bau, i, f"{welt}_{i}", probe)
        if not probe:
            pfade.append(webp(welten.oeffnen(p, "RGBA" if i else "RGB"), f"welten/{welt}_{i}", 86))
    if not probe:
        rahmen(welt, layers=pfade)


def mitte(welt):
    pfade = [
        webp(welten.oeffnen(ebene(welt, bau, 1, f"{welt}_mitte_{i}", False)), f"welten/{welt}_mitte_{i}", 86)
        for i, bau in enumerate(ABSCHNITTE[WELTEN[welt]["ort"]])
    ]
    rahmen(welt, mitte=pfade)


def fuellung(welt, art, satz, groesse, breite):
    ort = WELTEN[welt]["ort"]
    if ort not in satz:
        return
    szene(32)
    stelle_ein(welt, WELTEN[welt]["boden"])
    satz[ort]()
    wiederholen(breite)
    p = bild(f"boden/{welt}_{art}", groesse, neigung=0, standlinie=groesse[1], mitte_x=breite / 2)
    rahmen(welt, **{art: webp(welten.oeffnen(p), f"boden/{welt}_{art}", 86)})


def boden(welt):
    ort = WELTEN[welt]["ort"]
    fuell, einweg = welten.BOEDEN[ort]

    def getoent(bau):
        def fn():
            stelle_ein(welt, WELTEN[welt]["boden"])
            bau()
        return fn

    def lege(name, bau, groesse=(384, 96), art="RGBA", q=86):
        return webp(welten.kachel(f"{welt}_{name}", getoent(bau), groesse, 96).convert(art), f"boden/{welt}_{name}", q)

    ganz = welten.kachel(welt, getoent(fuell), (384, 192), 192).convert("RGB")
    art = {
        "boden_oben": webp(ganz.crop((0, 0, 384, 96)), f"boden/{welt}_oben", 86),
        "boden": webp(ganz.crop((0, 96, 384, 192)), f"boden/{welt}", 86),
        "einweg": lege("einweg", einweg),
        "wasser": lege("wasser", welten.wasser_kachel, art="RGB"),
        "eis": lege("eis", welten.eis_kachel, art="RGB"),
    }
    if ort == "bach":
        for name, richtung in (("strom_vor", 1), ("strom_zurueck", -1)):
            art[name] = lege(name, lambda richtung=richtung: welten.strom_kachel(richtung), art="RGB")
    for name, seite in (("rand_links", -1), ("rand_rechts", 1)):
        for zusatz in ("", "_tief"):
            art[name + zusatz] = lege(name + zusatz, lambda seite=seite, zusatz=zusatz: welten.rand_bild(ort, seite, bool(zusatz)), (96, 96))
    rahmen(welt, tiles=art)


def deko(welt):
    if welt.endswith("_blut"):
        return  # grafik/albtraum.py: Die drei Welten teilen sich ihre Zierde.
    ort, bilder = WELTEN[welt]["ort"], {}
    for ding, (bau, groesse) in welten.DEKO[ort].items():
        szene(32)
        stelle_ein(welt, WELTEN[welt]["boden"])
        stimmung(welten.DUNST[ort], 0.17, "#54423a", 0.8)
        bau()
        name = f"deko_{welt}_{ding}"
        bilder[name] = welten._aufstellen(bild(f"deko/{name}", (groesse[0] + 128, groesse[1] + 128), neigung=8, standlinie=80))
    seiten = atlas(f"deko_{welt}", bilder, 84)
    teil_schreiben("welt", {"sprites": {n: {"atlas": seiten[0], "frames": [n], "fps": 1} for n in bilder}})
    rahmen(welt, deko=list(bilder))


def ort(welt):
    szene(48)
    licht = WELTEN[welt]["licht"][1]
    stelle_ein(welt, tuple(min(1.0, w * 1.5) for w in licht[:3]) + (licht[3],))
    welten.ORTE[WELTEN[welt]["ort"]]()
    with leuchtend():
        if welt in ("dorf_nacht", "wald_nacht"):
            kugel((0.5, -2, 1.55), (0.17, 0.02, 0.17), stoff("#fff6d8", matt=True), linie=0.012, fein=2)
        if welt == "bach_gewitter":
            platte([(0.02, 1.85), (0.2, 1.85), (0.1, 1.5), (0.24, 1.5), (-0.06, 0.95), (0.04, 1.36), (-0.1, 1.36)], 0.02, stoff("#ffe27a", matt=True), (0.35, -2, 0), linie=0.018)
        if welt == "wald_nacht":
            r = random.Random(3)
            for _ in range(9):
                kugel((r.uniform(-0.6, 0.8), -2, r.uniform(0.3, 1.2)), (0.035, 0.01, 0.035), stoff("#eaff8a", matt=True), linie=0, fein=1)
    pfad = webp(welten.oeffnen(bild(f"orte/{welt}", (384, 384), neigung=0), "RGB"), f"orte/{welt}", 86)
    teil_schreiben("welt", {"orte": {welt: pfad}})


# --- Dinge ------------------------------------------------------------------------------------


def waescheleine(tief):
    """1.92 breit, Leine auf 0.72. tief: So weit hängt sie in der Mitte durch."""
    for s in (-1, 1):
        kiste((s * 0.92, 0, 0), (0.075, 0.075, 0.86), stoff("#c98f5a", muster=("holz", "#b07a48", 7, 2)), rund=0.015, unten=True)
        rohr([(s * 0.92 - 0.13, 0, 0.8), (s * 0.92 + 0.13, 0, 0.8)], 0.024, stoff("#a5703f"), linie=0.012, je=2)

    def z(x):
        return 0.72 - tief * (1 - (x / 0.92) ** 2)
    n = 14
    rohr([(-0.92 + 1.84 * i / n, -0.05, z(-0.92 + 1.84 * i / n)) for i in range(n + 1)], 0.02, stoff("#fff6e0"), linie=0.012)
    for x, b, f in ((-0.62, 0.3, "#f0567a"), (-0.22, 0.34, "#ffd34d"), (0.2, 0.3, "#5ec8f2"), (0.6, 0.32, "#7ed36a")):
        lang = max(0.18, min(0.42, z(x) - 0.06))
        tuch(lambda u, v, x=x, b=b, lang=lang: (x + (u - 0.5) * b, -0.07 + 0.02 * math.sin(u * 11 + x), z(x + (u - 0.5) * b) - lang * (1 - v) + 0.012 * math.sin(u * 9)), stoff(f, schatten=0.76), 0.02, nu=20, nv=8, linie=0.012)
        for dx in (-0.35, 0.35):
            kiste((x + dx * b, -0.1, z(x + dx * b)), (0.03, 0.03, 0.08), stoff("#fff6e0"), rund=0.008, linie=0.008)


def rasenmaeher(t=0.0):
    """Roter Aufsitzmäher mit den Massen des Schlittens, 1.2 × 0.36: Ronja steht auf dem flachen Deck."""
    gummi = stoff("#3b3a42")
    for x, r in ((-0.42, 0.115), (0.4, 0.095)):
        for y in (0.15, -0.17):
            with gruppe((x, y, r), (90, 0, 0)):
                zylinder((0, 0, -0.04), r, 0.08, gummi, linie=0.013)
                zylinder((0, 0, 0.042), r * 0.5, 0.006, stoff("#ffd34d", matt=True), linie=0.007)
                for k in range(3):
                    w = -TAU * t / 3 + k * TAU / 3
                    rohr([(0, 0, 0.05), (r * 0.42 * math.cos(w), r * 0.42 * math.sin(w), 0.05)], 0.009, stoff("#8a5a1c", matt=True), linie=0, je=1)
    kiste((-0.02, 0, 0.07), (0.5, 0.34, 0.09), stoff("#4d4a59"), rund=0.03, unten=True)
    kiste((-0.02, 0, 0.17), (1.16, 0.3, 0.13), stoff("#e2473f", schatten=0.7), rund=0.045, unten=True)
    kiste((-0.02, 0, 0.29), (0.9, 0.27, 0.04), stoff("#5a5560"), rund=0.015, unten=True, linie=0.011)
    # Lenkrad vor Ronjas Pfoten, hinten der Grasfang
    rohr([(0.42, 0, 0.29), (0.34, 0, 0.5)], 0.018, gummi, linie=0.009, je=1)
    rohr([(0.27, 0, 0.47), (0.41, 0, 0.545)], 0.026, gummi, linie=0.011, je=1)
    kugel((0.555, -0.09, 0.235), (0.028, 0.045, 0.036), stoff("#fff2a8", matt=True), linie=0.01)
    kiste((0.12, -0.155, 0.235), (0.62, 0.012, 0.026), stoff("#ffffff", matt=True), rund=0.005, linie=0)
    for i in range(9):
        platte(blatt_umriss(0.12, 0.03), 0.01, stoff(("#6fbf3f", "#8fd65a")[i % 2]), (-0.27 + 0.065 * i, -0.2, 0.0), (0, (i * 37) % 50 - 25, 0), linie=0.006)


def seerose():
    """1.92 × 0.24: Blatt mit aufgebogenem Rand, seitlich eine Blüte."""
    n = 48
    u = [(0.95 * math.cos(TAU * i / n) * (0.97 + 0.03 * math.cos(5 * TAU * i / n)), 0.27 * math.sin(TAU * i / n)) for i in range(n)]
    platte(u, 0.075, stoff("#4fae4a", schatten=0.72), (0, 0, 0.185), (90, 0, 0), rund=0.03)
    platte([(x * 0.87, y * 0.78) for x, y in u], 0.01, stoff("#7ccf58", matt=True), (0, 0, 0.226), (90, 0, 0), linie=0)
    for i in range(9):
        w = TAU * (i + 0.5) / 9
        rohr([(0.1 * math.cos(w), 0.03 * math.sin(w), 0.234), (0.76 * math.cos(w), 0.19 * math.sin(w), 0.234)], [0.012, 0.004], stoff("#4fae4a", matt=True), linie=0, je=1)
    with gruppe((0.74, -0.12, 0.2)):
        for lage, (k, g, f) in enumerate(((7, 0.15, "#f59ac0"), (5, 0.11, "#ffd0e2"))):
            for i in range(k):
                w = math.radians(-70 + 140 * i / (k - 1))
                platte(blatt_umriss(g, 0.075), 0.015, stoff(f, schatten=0.84), (0, -0.02 * lage, 0), (0, math.degrees(w), 0), linie=0.01)
        kugel((0, -0.06, 0.03), 0.032, stoff("#ffd34d"), linie=0.008)


def schwarm(t):
    """Glühwürmchen mit freundlichem Leuchten, kreisen umeinander."""
    r = random.Random(5)
    for i in range(9):
        w0, q, h, tempo = r.uniform(0, TAU), r.uniform(0.12, 0.42), r.uniform(0.18, 0.86), r.choice((-1, 1))
        x = q * math.cos(w0 + tempo * TAU * t)
        z = h + 0.05 * math.sin(TAU * t + w0)
        g = 0.05 if i % 3 else 0.075
        for k in range(3):
            kugel((x, 0.2 + 0.01 * k, z), (g * (1.5 + k * 0.7), 0.01, g * (1.5 + k * 0.7)), durchsichtig("#dfff6a", 0.2), linie=0, fein=1)
        kugel((x, 0, z), (g, g * 0.8, g * 0.85), stoff("#f6ffa0", matt=True), linie=0.01)
        kugel((x - tempo * g * 0.9, -0.01, z + g * 0.3), g * 0.5, stoff("#5a4630"), linie=0.007)
        for s in (-1, 1):
            platte([(0, 0), (s * g * 0.9, g * 1.5), (s * g * 0.1, g * 1.4)], 0.004, stoff("#ffffff", matt=True), (x, -0.03, z + g * 0.4), linie=0.005)


def ast(hell):
    """1.44 × 0.24: hell trägt er Ronja und leuchtet, dunkel ist er nur ein Schatten."""
    holz, blatt, rand = ("#c8f56a", "#f0ffa8", 0.02) if hell else ("#2f4a56", "#3a5a62", 0.008)
    if hell:
        for k in range(3):
            kiste((0, 0.3 + 0.01 * k, 0.15), (1.42 + 0.06 * k, 0.01, 0.16 + 0.07 * k), durchsichtig("#d8ff7a", 0.17), rund=0.08, linie=0)
    rohr([(-0.72, 0, 0.18), (-0.3, 0, 0.17), (0.2, 0, 0.185), (0.72, 0, 0.18)], [0.055, 0.06, 0.055, 0.05], stoff(holz, matt=not hell, schatten=0.8), linie=rand)
    for x, s in ((-0.55, 1), (-0.2, -1), (0.15, 1), (0.5, -1)):
        rohr([(x, 0, 0.14), (x + 0.1 * s, 0, 0.05)], [0.02, 0.012], stoff(holz, matt=not hell), linie=rand * 0.6, je=2)
        platte(blatt_umriss(0.15, 0.085), 0.012, stoff(blatt, matt=True), (x + 0.1 * s, -0.05, 0.05), (0, 60 * s, 0), linie=rand * 0.6)


def sprenger(t=None):
    """Bunter Rasensprenger, mit t speit er: Strahl 0.96 × 2.4."""
    if t is not None:
        r = random.Random(3)
        for k, (b, f, d) in enumerate(((0.36, "#8fd8f8", 0.42), (0.24, "#c4ecfc", 0.5), (0.11, "#ffffff", 0.75))):
            u = [(b * (0.45 + 0.4 * z / 2.2) + 0.03 * math.sin(z * 9 - TAU * t + k), z) for z in [0.3 + 1.95 * i / 24 for i in range(25)]]
            platte([(-x, z) for x, z in u] + u[::-1], 0.01, durchsichtig(f, d), (0, 0.1 - 0.03 * k, 0), linie=0)
        for i in range(16):
            z = 0.4 + 1.95 * ((i / 16 + t) % 1)
            x = r.uniform(-1, 1) * (0.2 + 0.16 * z / 2.2)
            g = r.uniform(0.035, 0.06)
            kugel((x, -0.05, z), (g * 0.8, g * 0.5, g * 1.25), stoff("#dff5ff", schatten=0.85), linie=0.008)
        for s in (-1, 0, 1):
            klumpen([(s * 0.24, 0, 2.28 - 0.06 * abs(s), 0.14), (s * 0.24 + 0.07, 0, 2.34 - 0.06 * abs(s), 0.09)], stoff("#eafaff", schatten=0.9), koernung=0.02, linie=0.011)
    for s in (-1, 1):
        rohr([(0, 0, 0.1), (s * 0.24, -0.02, 0.03)], 0.03, stoff("#3f7fd6"), linie=0.013, je=2)
    zylinder((0, 0, 0.04), 0.13, 0.16, stoff("#ff7a5c"), radius2=0.09, rund=0.02)
    zylinder((0, 0, 0.2), 0.055, 0.12, stoff("#ffd34d"), rund=0.01)
    for s in (-1, 1):
        kugel((s * 0.045, -0.115, 0.14), (0.026, 0.012, 0.032), stoff("#ffffff", matt=True), linie=0.007)
        kugel((s * 0.045, -0.128, 0.14), (0.012, 0.008, 0.016), stoff("#2a1d1c", matt=True), linie=0)


def riesentumbler(t):
    """Verfolger mit den Massen des Schneeballs, 0.96: Der Körper rollt, das Gesicht bleibt vorn."""
    r = 0.44
    with gruppe((0, 0, 0.48)):
        with gruppe((0, 0, 0), (0, 360 * t, 0)):
            with gruppe((0, 0, 0), (90, 0, 0)):
                zylinder((0, 0, -0.2), r + 0.025, 0.4, stoff("#ffc02e", schatten=0.72), rund=0.07)
            for i in range(8):
                w = TAU * i / 8
                kiste((r * math.cos(w), -0.12, r * math.sin(w)), (0.1, 0.2, 0.07), stoff("#e8842a"), rund=0.02, dreh=(0, 90 - math.degrees(w), 0), linie=0.012)
        with gruppe((0, 0, 0), (90, 0, 0)):
            zylinder((0, 0, 0.17), r - 0.08, 0.06, stoff("#ffe3a0", schatten=0.85), linie=0.013)
        from geraete import augenpaar, mund
        with gruppe((0.03, 0, 0), (0, 5 * math.sin(TAU * t), 0)):
            augenpaar((0.02, 0.1), 0.23, 0.095, -0.26, "ruhe", braue=24, blick=(0.36, -0.05))
            mund((0.03, -0.29, -0.15), 0.27, 0.13, farbe="#8a2f1d")


def riesentumbler_ko(t):
    from geraete import augenpaar, mund

    with gruppe((0, 0, 0.26), (0, 4 * math.sin(TAU * t), 0), (1.05, 1, 0.62)):
        with gruppe((0, 0, 0), (90, 0, 0)):
            zylinder((0, 0, -0.18), 0.4, 0.36, stoff("#ffc02e", schatten=0.72), rund=0.06)
            zylinder((0, 0, 0.17), 0.32, 0.04, stoff("#ffe3a0", schatten=0.85), linie=0.013)
        augenpaar((0, 0.07), 0.22, 0.09, -0.24, "ko")
        mund((0, -0.27, -0.14), 0.2, 0.1, "welle")
    sternchen(t, 0.86, 0.28)


def dinge():
    beleuchte(None)
    satz = {
        "schlitten": (1, 1, (416, 160), lambda t: schlitten()),
        "schlitten_garten_morgen": (3, 14, (416, 160), rasenmaeher),
        "leine": (4, 1, (512, 224), lambda t: waescheleine(0.36 * t * 4 / 3)),
        "seerose": (1, 1, (480, 160), lambda t: seerose()),
        "schwarm": (8, 10, (256, 256), schwarm),
        "ast": (1, 1, (384, 128), lambda t: ast(True)),
        "ast_dunkel": (1, 1, (384, 128), lambda t: ast(False)),
        "sprenger": (1, 1, (160, 128), lambda t: sprenger()),
        "sprenger_aktiv": (6, 14, (256, 560), sprenger),
    }
    verfolger = {"schneeball": (8, 10, (256, 256), riesentumbler), "schneeball_ko": (6, 10, (256, 256), riesentumbler_ko)}
    for blatt, teile in (("heimweg", satz), ("verfolger", verfolger)):
        bilder, sprites = {}, {}
        for name, (n, fps, groesse, bau) in teile.items():
            folge = []
            for i in range(n):
                szene(32)
                bau(i / n)
                folge.append(f"{blatt}_{name}_{i}")
                bilder[folge[-1]] = bild(f"heimweg/{folge[-1]}", groesse, neigung=8)
            sprites[name] = (folge, fps)
        seiten = atlas(blatt, bilder, 86)
        if len(seiten) != 1:
            raise SystemExit(f"{blatt}: mehr als eine Atlasseite")
        eintrag = {n: {"atlas": seiten[0], "frames": f, "fps": fps} for n, (f, fps) in sprites.items()}
        if blatt == "verfolger":
            eintrag = {f"{n}_{welt}": e for n, e in eintrag.items() for welt in ("wald_nacht", "garten_morgen", "haus_morgen")}
        teil_schreiben("welt", {"sprites": eintrag})


if __name__ == "__main__":
    nur = next((a.split("=")[1] for a in sys.argv if a.startswith("--nur=")), None)
    for wahl in gewaehlt([*WELTEN, "dinge"]):
        if wahl == "dinge":
            dinge()
            continue
        if "--probe" in sys.argv:
            ebenen(wahl, True)
            continue
        for name, fn in (
            ("ebenen", ebenen), ("mitte", mitte), ("boden", boden), ("deko", deko), ("ort", ort),
            ("abgrund", lambda w: fuellung(w, "abgrund", ABGRUND, (512, 512), ABGRUND_B)), ("senke", lambda w: fuellung(w, "senke", SENKE, (512, 256), SENKE_B)),
        ):
            if nur in (None, name):
                fn(wahl)
