"""Prüft die fertigen Weltbilder: Vertrag, nahtlose Kanten, Deckung, Grössenbudget, keine Metadaten.
Figuren und Gegenstände: Standlinie, Mitte und sichtbare Grösse gegen SIZE aus src/sim/constants.ts.

uv run --no-project --python 3.13 --with pillow python grafik/pruefen.py
"""
import json
import re
from pathlib import Path

from PIL import Image, ImageChops, ImageStat

from packen import ASSETS

WURZEL = ASSETS.parent.parent
HEIMWEG = ("berge_abend", "dorf_nacht", "bach_gewitter", "wald_nacht", "garten_morgen", "haus_morgen")
ALBTRAUM = ("wald_blut", "dorf_blut", "haus_blut")
WELTEN = ("haus", "garten", "wald", "bach", "dorf", "berge", *HEIMWEG, *ALBTRAUM)
SPRITES = (
    "waschmaschine tumbler geschirrspueler backofen waschmaschine_ko tumbler_ko geschirrspueler_ko backofen_ko "
    "backofen_warnung backofen_aktiv geschirrspueler_aktiv knochen kissen checkpoint checkpoint_umarmt ziel ziel_umarmt "
    "sofa sofa_garten plattform plattform_bach decke schneeball schneeball_ko "
    "schlitten leine seerose schwarm ast ast_dunkel sprenger sprenger_aktiv "
    "schneeball_wald_nacht schneeball_ko_wald_nacht schneeball_garten_morgen schneeball_ko_garten_morgen schneeball_haus_morgen schneeball_ko_haus_morgen schlitten_garten_morgen "
    "waschmaschine_blut tumbler_blut geschirrspueler_blut backofen_blut waschmaschine_ko_blut tumbler_ko_blut geschirrspueler_ko_blut "
    "backofen_ko_blut backofen_warnung_blut backofen_aktiv_blut geschirrspueler_aktiv_blut knochen_blut kissen_blut checkpoint_blut "
    "checkpoint_umarmt_blut checkpoint_tot_blut ziel_blut ziel_umarmt_blut ziel_tot_blut sofa_blut schneeball_blut schneeball_ko_blut "
    "leine_blut seerose_blut schwarm_blut ast_blut ast_dunkel_blut hund_gaius_blut hund_tschiggi_blut hund_hera_blut "
    "stueck_bein stueck_rippen stueck_darm stueck_ohr stueck_brocken stueck_auge stueck_lache"
).split()
UI = "herz herz_leer knochen kissen kissen_leer stern stern_leer pause ton_an ton_aus".split()
KACHELN = "boden boden_oben einweg wasser eis rand_links rand_rechts rand_links_tief rand_rechts_tief".split()
STROM = ("strom_vor", "strom_zurueck")  # nur am Bach, bei jedem Wetter
BUDGET_WELT = 8 * 1024 * 1024  # ohne den Heimweg
BUDGET_HEIMWEG = 5 * 1024 * 1024  # sechs Welten, ihre Dinge, Kapitel- und Schlussbilder, Nachtkarte
BUDGET_ALBTRAUM = 2_200_000  # drei Welten, blutige Figuren und Dinge, drei Kapitelbilder
BUDGET_TITEL = 1 * 1024 * 1024  # Titelhintergrund, Ronja darauf, erstes Geschichtsbild, Garten-Ebenen und Symbole
BUDGET_AUSBAU = 3_000_000  # alles, was der Ausbau «Ronja lernt dazu» an Dateien mitbringt
# Bilder, die ihre Trefferfläche bewusst nicht füllen: Der Schwarm schwebt lose, der Strahl wächst aus der Düse,
# über die Seerose ragt die Blüte, Pfosten der Leine, Kufen und der Schein der Äste stehen seitlich über.
FREI = ("schwarm", "sprenger", "seerose", "leine", "schlitten", "ast", "stueck")
LUECKEN = tuple(w for w in WELTEN if not w.startswith("bach"))  # Welten mit Bodenlücken ohne Wasser

fehler = []


def pruefe(bedingung, text):
    if not bedingung:
        fehler.append(text)


def spalte(im, x):
    return im.crop((x, 0, x + 1, im.height))


def unterschied(a, b):
    """Mittlere Abweichung zweier Spalten, Farbe mit Deckung gewichtet."""
    def flach(s):
        grund = Image.new("RGBA", s.size, (128, 128, 128, 255))
        grund.alpha_composite(s)
        return grund.convert("RGB")
    return sum(ImageStat.Stat(ImageChops.difference(flach(a), flach(b))).mean) / 3


def nahtlos(pfad, im, danach=None, erlaubt=2.0):
    """Der Sprung über die Bildkante darf nicht grösser sein als zwischen Nachbarspalten im Bild.

    danach: Bild, das rechts anschliesst, ohne Angabe das Bild selbst.
    """
    im = im.convert("RGBA")
    kante = unterschied(spalte((danach or im).convert("RGBA"), 0), spalte(im, im.width - 1))
    innen = max(unterschied(spalte(im, x), spalte(im, x + 1)) for x in range(8, im.width - 8, max(1, im.width // 256)))
    pruefe(kante <= max(erlaubt, innen), f"{pfad}: Kante {kante:.1f}, im Bild höchstens {innen:.1f}")
    return kante


def abschnitte(welt, w, oeffne):
    """Mittlere Ebene: Jeder Abschnitt muss an jeden passen, auch an sich selbst."""
    pfade = [w["layers"][1], *w.get("mitte", [])]
    pruefe(len(pfade) == 3, f"{welt}: zwei weitere Abschnitte der mittleren Ebene")
    bilder = [oeffne(p) for p in pfade]
    schlimmste = 0
    for p, im in zip(pfade, bilder):
        pruefe(im.size == (2048, 1024), f"{p}: Grösse")
        pruefe(im.convert("RGBA").getchannel("A").getextrema()[0] < 255, f"{p}: Ebene verdeckt alles")
    for p, links in zip(pfade, bilder):
        for q, rechts in zip(pfade, bilder):
            if links.size == rechts.size:
                kante = nahtlos(f"{p} vor {q}", links, rechts)
                # Alle Kanten sind gleich gezeichnet, darum gilt hier eine feste, enge Grenze.
                pruefe(kante <= 2.0, f"{p} vor {q}: Naht {kante:.1f}")
                schlimmste = max(schlimmste, kante)
    print(f"{welt + ', mittlere Ebene':24} Naht höchstens {schlimmste:4.1f}")


def fuellung(pfad, im, groesse):
    """Gemeinsames von Abgrund und Senke: kachelbar, unter der Kante deckend, letzte Zeile einfarbig."""
    pruefe(im.size == groesse, f"{pfad}: Grösse")
    im = im.convert("RGBA")
    nahtlos(pfad, im)
    pruefe(im.getchannel("A").crop((0, 48, im.width, im.height)).getextrema()[0] == 255, f"{pfad}: unterhalb der Kante durchsichtig")
    letzte = im.convert("RGB").crop((0, im.height - 1, im.width, im.height))
    pruefe(max(b - t for t, b in letzte.getextrema()) <= 6, f"{pfad}: unterste Zeile nicht einfarbig")
    return im


def senke(pfad, im, mindestens=150):
    im = fuellung(pfad, im, (512, 256))
    hell = ImageStat.Stat(im.convert("L").crop((0, 24, im.width, 96))).mean[0]
    pruefe(hell > mindestens, f"{pfad}: Helligkeit {hell:.0f}, zu nah am Abgrund")


def abgrund(welt, pfad, im):
    im = fuellung(pfad, im, (512, 512))
    pruefe(im.getchannel("A").crop((0, 0, im.width, 2)).getextrema()[0] < 128, f"{pfad}: Oberkante ist eine gerade Linie")

    def hell(y0, y1):
        return ImageStat.Stat(im.convert("L").crop((0, y0, im.width, y1))).mean[0]
    pruefe(hell(48, 144) > hell(192, 288) > hell(416, 512), f"{pfad}: wird nach unten nicht dunkler")
    pruefe(hell(48, 512) < 90, f"{pfad}: zu hell, Gefahr nicht erkennbar")


def titel_ronja(s, oeffne):
    """Doppelt so grosse Bilder der Pose `fenster`, sonst deckungsgleich. Gibt die Dateien zurück."""
    blaetter = {}
    for pfad in (s["atlas"], json.loads((ASSETS / "teile" / "ronja.json").read_text())["ronja"]["atlas"][0]):
        blaetter[pfad] = json.loads((ASSETS / pfad).read_text())
    gross, klein = blaetter.values()
    alt = [f for f in sorted(klein["frames"]) if f.startswith("ronja_fenster_")]
    pruefe(len(s["frames"]) == len(alt) == 8, "titelRonja: acht Bilder")
    for f, g in zip(s["frames"], alt):
        a, b = gross["frames"][f], klein["frames"][g]
        pruefe(a["sourceSize"] == {"w": 512, "h": 512}, f"{f}: Grösse")
        for k, wert in a["spriteSourceSize"].items():
            pruefe(abs(wert - 2 * b["spriteSourceSize"][k]) <= 4, f"{f}: anderer Ausschnitt als {g}")
    dateien = (s["atlas"], str(Path(s["atlas"]).parent / gross["meta"]["image"]))
    oeffne(dateien[1])
    summe = sum((ASSETS / p).stat().st_size for p in dateien)
    pruefe(summe <= 300_000, f"titelRonja: {summe / 1000:.0f} KB, erlaubt sind 300 KB")
    print(f"titelRonja               {summe / 1000:.0f} KB")
    return dateien


def schluss(m, oeffne):
    """Grund + erstes Bild der Folge ergibt story[3]; alle Bilder passen in den ganzen Ausschnitt."""
    s = m["schluss"]
    pruefe(len(s["frames"]) == 8 and s["fps"] == 8, "schluss: 8 Bilder mit 8 Bildern je Sekunde")
    daten = json.loads((ASSETS / s["atlas"]).read_text())
    blattpfad = str(Path(s["atlas"]).parent / daten["meta"]["image"])
    blatt = oeffne(blattpfad).convert("RGBA")
    pruefe(max(blatt.size) <= 4096, "schluss: Blatt grösser als 4096")
    grund, ganz = (oeffne(p).convert("RGBA") for p in (m["schlussGrund"], m["story"][3]))
    pruefe(grund.size == ganz.size == (1600, 900), "schluss: Grösse des Grunds")
    for name in s["frames"]:
        f = daten["frames"][name]
        a, z = f["frame"], f["spriteSourceSize"]
        pruefe(f["sourceSize"] == {"w": 1600, "h": 900}, f"{name}: Ausschnitt")
        pruefe(z["x"] > 0 and z["y"] > 0 and z["x"] + z["w"] < 1600 and z["y"] + z["h"] < 900, f"{name}: Hunde am Bildrand abgeschnitten")
        if name == s["frames"][0]:
            lage = Image.new("RGBA", (1600, 900))
            lage.paste(blatt.crop((a["x"], a["y"], a["x"] + a["w"], a["y"] + a["h"])), (z["x"], z["y"]))
            diff = ImageChops.difference(Image.alpha_composite(grund, lage).convert("L"), ganz.convert("L"))
            # Kompression streut einzelne Punkte; eine Verschiebung um 1 px träfe jede Kontur
            anteil = sum(diff.histogram()[60:]) / (1600 * 900)
            pruefe(anteil < 0.001, f"schluss: {anteil:.2%} der Punkte weichen von story[3] ab")
            print(f"schluss                  Abweichung {anteil:.3%}")
    summe = sum((ASSETS / p).stat().st_size for p in (s["atlas"], blattpfad, m["schlussGrund"]))
    pruefe(summe < 900_000, f"schluss: {summe / 1000:.0f} KB, erlaubt sind 900 KB")
    print(f"schluss                  {summe / 1000:.0f} KB")


def masse():
    """SIZE aus der Simulation, in Weltpixeln."""
    text = (WURZEL / "src" / "sim" / "constants.ts").read_text()
    block = re.search(r"export const SIZE = \{(.*?)\}", text, re.S).group(1)
    return {n: (int(b), int(h)) for n, b, h in re.findall(r"(\w+): \[(\d+), (\d+)\]", block)}


def aufstellung(name, bild, kanten, groesse):
    """kanten: links, rechts, unten, oben in Weltpixeln, gemessen ab Bildmitte und Standlinie."""
    links, rechts, unten, oben = kanten
    kadaver = name.endswith("_ko_blut")
    name = name.removesuffix("_blut")
    if kadaver or name.endswith("_tot"):  # Was da liegt, berührt niemand mehr.
        return
    pruefe(-8 <= unten <= 1, f"{bild}: steht {unten:.0f} px neben der Standlinie")
    art = next((n for n in groesse if name == n or name.startswith(n + "_")), None)
    if art is None:  # Deko
        pruefe(abs(links + rechts) / 2 <= 8, f"{bild}: {(links + rechts) / 2:.0f} px neben der Mitte")
        return
    b, h = groesse[art]
    # Der Angriff reicht nach links über den Körper hinaus, seine Reichweite steht in den Regeln.
    if not name.endswith("_aktiv"):
        pruefe(abs(links + rechts) / 2 <= 6, f"{bild}: {(links + rechts) / 2:.0f} px neben der Mitte")
        # Winkende Arme und Sterne über dem Kopf dürfen etwas weiter ausladen als der Körper.
        # Die Flügel der Plattformen schlagen seitlich neben der Standfläche.
        frei = 44 if art == "plattform" else 32 if art == "checkpoint" else 16 if name.endswith("_ko") else 8
        pruefe(b - 8 <= rechts - links <= b + frei, f"{bild}: {rechts - links:.0f} px breit, SIZE {b}")
    pruefe(abs(rechts - b / 2) <= (22 if art == "plattform" else 16 if art == "checkpoint" else 12 if name.endswith("_ko") else 6), f"{bild}: rechte Kante bei {rechts:.0f} px, SIZE {b / 2:.0f}")
    # Sterne beim k.o. und das Kopfteil des Liegestuhls ragen über die Trefferfläche, die Liegefläche selbst nicht.
    # Das Lenkrad des Rasenmähers steht vor Ronja, sie sitzt auf dem Deck darunter.
    hoch = 32 if name == "schlitten_garten_morgen" else 16 if name.endswith("_ko") else 18 if name == "sofa_garten" else 10
    pruefe(h - 4 <= oben <= h + hoch, f"{bild}: {oben:.0f} px hoch, SIZE {h}")


def neue_bewegungen():
    """Segeln und Wandsprung in beiden Ronja-Atlanten. Gibt die Dateien ihrer eigenen Seiten zurück."""
    m = json.loads((ASSETS / "teile" / "ronja.json").read_text())
    dateien = set()
    for hund in ("ronja", "ronjaWeste"):
        def kanten(anim):
            """Links, rechts, unten, oben jedes Bilds in Weltpixeln ab Bildmitte und Standlinie."""
            aus = []
            for f in m[hund]["anims"][anim]["frames"]:
                seite = next((p for p in m[hund]["atlas"] if f in json.loads((ASSETS / p).read_text())["frames"]), None)
                if seite is None:
                    fehler.append(f"{hund}: {f} fehlt im Atlas")
                    continue
                if anim in ("segeln", "wand"):
                    dateien.update((seite, seite.replace(".json", ".webp")))
                d = json.loads((ASSETS / seite).read_text())["frames"][f]
                q, g = d["spriteSourceSize"], d["sourceSize"]
                pruefe(g == {"w": 256, "h": 256}, f"{f}: Grösse")
                pruefe(q["x"] > 0 and q["y"] > 0 and q["x"] + q["w"] < 256 and q["y"] + q["h"] < 256, f"{f}: am Bildrand abgeschnitten")
                aus.append(((q["x"] - 128) / 2, (q["x"] + q["w"] - 128) / 2, (240 - q["y"] - q["h"]) / 2, (240 - q["y"]) / 2))
            return aus

        for anim, n in (("segeln", 8), ("wand", 4)):
            a = m[hund]["anims"].get(anim, {"frames": [], "loop": False})
            pruefe(len(a["frames"]) == n and a["loop"], f"{hund}: {anim} braucht {n} Bilder in Schleife")
        if not all(a in m[hund]["anims"] for a in ("segeln", "wand")):
            continue
        # Ausgestreckt: jedes Bild deutlich breiter und flacher als jedes Bild im Fall
        segeln, fall = ([(r - l) / (o - u) for l, r, u, o in kanten(a)] for a in ("segeln", "fall"))
        pruefe(min(segeln) > 1.35 * max(fall), f"{hund}: Umriss beim Segeln ({min(segeln):.2f}) zu nah am Fall ({max(fall):.2f})")
        for l, r, u, o in kanten("wand"):
            pruefe(27 <= r <= 33, f"{hund}: Pfoten bei {r:.0f} px, die Wand steht bei 30")
            pruefe(-6 <= u <= 2, f"{hund}: hängt {u:.0f} px neben der Standlinie")
        print(f"{hund:24} Breite zu Höhe: Segeln ab {min(segeln):.2f}, Fall bis {max(fall):.2f}")
    return dateien


def main():
    groesse = masse()
    m = json.loads((ASSETS / "teile" / "welt.json").read_text())
    dateien = {"teile/welt.json"}

    def oeffne(pfad):
        dateien.add(pfad)
        ganz = ASSETS / pfad
        if not ganz.exists():
            fehler.append(f"{pfad} fehlt")
            return Image.new("RGBA", (1, 1))
        return Image.open(ganz)

    for name in SPRITES:
        pruefe(name in m["sprites"], f"Sprite {name} fehlt")
    for name, s in m["sprites"].items():
        dateien.add(s["atlas"])
        d = json.loads((ASSETS / s["atlas"]).read_text())
        blatt = oeffne(str(Path(s["atlas"]).parent / d["meta"]["image"]))
        pruefe(max(blatt.size) <= 2048, f"{s['atlas']}: grösser als 2048")
        for f in s["frames"]:
            pruefe(f in d["frames"], f"{name}: Bild {f} fehlt im Atlas")
            q, g = d["frames"][f]["spriteSourceSize"], d["frames"][f]["sourceSize"]
            # Berührt ein Motiv den Bildrand, ist es abgeschnitten.
            frei = q["x"] > 0 and q["y"] > 0 and q["x"] + q["w"] < g["w"] and q["y"] + q["h"] < g["h"]
            pruefe(frei, f"{f}: am Bildrand abgeschnitten")
            if name != "decke" and not name.startswith(FREI):  # hängt frei, hat keine Trefferfläche
                x, y = (q["x"] - g["w"] / 2) / 2, (g["h"] - 16 - q["y"]) / 2
                aufstellung(name, f, (x, x + q["w"] / 2, y - q["h"] / 2, y), groesse)
    for name in UI:
        pruefe(oeffne(m["ui"][name]).size == (128, 128), f"Symbol {name}: Grösse")
    pruefe(len(m["story"]) == 4, "Geschichte: vier Bilder")
    schluss(m, oeffne)
    pruefe(oeffne(m["karte"]).size == (2048, 1152), "Karte: Grösse")
    pruefe(oeffne(m["titel"]).size == (2048, 1152), "Titelbild: Grösse")
    ronja = titel_ronja(m["titelRonja"], oeffne)
    dateien.update(ronja)
    pruefe(oeffne(m["karteNacht"]).size == (2048, 1152), "Nachtkarte: Grösse")
    pruefe(oeffne(m["heimwegSchluss"]).size == (1600, 900), "Schluss des Heimwegs: Grösse")
    for p in m["story"]:
        pruefe(oeffne(p).size == (1600, 900), f"{p}: Grösse")
    kapitel = m.get("kapitel", {})
    pruefe(sorted(kapitel) == sorted(str(i) for i in range(1, 15)), "Kapitel: ein Bild für jedes Level ab 1")
    for p in kapitel.values():
        pruefe(oeffne(p).size == (1600, 900), f"{p}: Grösse")
    for welt in WELTEN:
        pruefe(oeffne(m["orte"][welt]).size == (384, 384), f"Vorschaubild {welt}: Grösse")
        w = m["worlds"][welt]
        pruefe(len(w["layers"]) == 3, f"{welt}: drei Ebenen")
        for i, p in enumerate(w["layers"]):
            im = oeffne(p)
            pruefe(im.size == (2048, 1024), f"{p}: Grösse")
            # Im Blutdorf endet das Bild mitten in einem Haus: gleiche Stelle wie im Dorf, nur mehr Kontrast zum Mond.
            kante = nahtlos(p, im, erlaubt=7.0 if p.endswith("dorf_blut_0.webp") else 2.0)
            deckend = im.convert("RGBA").getchannel("A").getextrema()[0] == 255
            pruefe(deckend or i > 0, f"{p}: hinterste Ebene ist nicht deckend")
            pruefe(i == 0 or not deckend, f"{p}: Ebene verdeckt alles")
            print(f"{p:24} Kante {kante:4.1f}")
        abschnitte(welt, w, oeffne)
        pruefe(("abgrund" in w) == (welt in LUECKEN), f"{welt}: Abgrund fehlt oder ist überflüssig")
        if "abgrund" in w:
            abgrund(welt, w["abgrund"], oeffne(w["abgrund"]))
        # Nachts ist auch die Senke dunkler, bleibt aber klar heller als jeder Abgrund (unter 90).
        senke(w["senke"], oeffne(w["senke"]), 45 if welt in ALBTRAUM else 105 if welt in HEIMWEG else 150)
        for art in KACHELN:
            im = oeffne(w["tiles"][art])
            if art.startswith("rand"):
                pruefe(im.size == (96, 96), f"{welt} {art}: Grösse")
            else:
                pruefe(im.size == (384, 96), f"{welt} {art}: Grösse")
                # Eine Abweichung unter 3 von 255 sieht niemand; das gefärbte Wasser liegt knapp über 2.
                nahtlos(w["tiles"][art], im, erlaubt=3.0 if welt in (*HEIMWEG, *ALBTRAUM) else 2.0)
        for art in STROM:
            pruefe((art in w["tiles"]) == welt.startswith("bach"), f"{welt}: Kachel {art} fehlt oder ist überflüssig")
            if art in w["tiles"]:
                im = oeffne(w["tiles"][art])
                pruefe(im.size == (384, 96) and im.convert("RGBA").getchannel("A").getextrema()[0] == 255, f"{welt} {art}: Grösse oder Deckung")
                nahtlos(w["tiles"][art], im)
        pruefe(len(w["deko"]) >= 6, f"{welt}: mindestens sechs Dekoteile")
        for d in w["deko"]:
            pruefe(d in m["sprites"], f"{welt}: {d} ohne Sprite")

    summe = sum((ASSETS / p).stat().st_size for p in dateien if (ASSETS / p).exists())
    titel = sum((ASSETS / p).stat().st_size for p in (m["titel"], *ronja, m["story"][0], *m["worlds"]["garten"]["layers"], *m["ui"].values()))
    blatt = m["sprites"]["schneeball"]["atlas"]
    neu = {*neue_bewegungen(), *(kapitel[str(i)] for i in range(1, 6)), blatt, blatt.replace(".json", ".webp"), *(m["worlds"]["bach"]["tiles"][a] for a in STROM)}
    ausbau = sum((ASSETS / p).stat().st_size for p in neu)
    pruefe(ausbau <= BUDGET_AUSBAU, f"Ausbau {ausbau / 1e6:.2f} MB, erlaubt sind 3 MB")
    print(f"Ausbau                   {len(neu)} Dateien, {ausbau / 1e6:.2f} MB")
    marken = (*HEIMWEG, "heimweg", "verfolger", "karte_nacht", *(f"kapitel_{i}." for i in range(6, 12)))
    dunkel = ("_blut", "blut_", *(f"kapitel_{i}." for i in range(12, 15)))
    heimweg = sum((ASSETS / p).stat().st_size for p in dateien if any(k in p for k in marken) and (ASSETS / p).exists())
    albtraum = sum((ASSETS / p).stat().st_size for p in dateien if any(k in p for k in dunkel) and (ASSETS / p).exists())
    print(f"Albtraum                 {albtraum / 1e6:.2f} MB")
    pruefe(albtraum <= BUDGET_ALBTRAUM, f"Albtraum {albtraum / 1e6:.2f} MB, erlaubt sind {BUDGET_ALBTRAUM / 1e6:.1f} MB")
    print(f"Heimweg                  {heimweg / 1e6:.2f} MB")
    pruefe(heimweg <= BUDGET_HEIMWEG, f"Heimweg {heimweg / 1e6:.1f} MB, erlaubt sind 5 MB")
    pruefe(summe - heimweg - albtraum <= BUDGET_WELT, f"Weltbilder {(summe - heimweg - albtraum) / 1e6:.1f} MB, erlaubt sind 8 MB")
    pruefe(titel <= BUDGET_TITEL, f"Titelbild-Bestandteile {titel / 1e6:.1f} MB")

    icons = WURZEL / "public" / "icons"
    for name, g in (("icon-192", 192), ("icon-512", 512), ("icon-maskable-512", 512)):
        p = icons / f"{name}.png"
        pruefe(p.exists() and Image.open(p).size == (g, g), f"{name}.png fehlt oder hat die falsche Grösse")
    # Blender schreibt Dateipfade in PNG-Textblöcke, die dürfen nicht ins öffentliche Repo.
    for p in [*icons.glob("*.png"), *(WURZEL / "docs" / "referenz").glob("*.png"), *ASSETS.rglob("*.webp")]:
        with Image.open(p) as im:
            im.load()
            extra = set(im.info) - {"transparency", "gamma", "dpi", "loop", "background", "timestamp", "duration"}
            pruefe(not extra, f"{p.name}: Metadaten {sorted(extra)}")

    print(f"{len(dateien)} Dateien, {summe / 1e6:.2f} MB, Titelbild {titel / 1e6:.2f} MB")
    if fehler:
        raise SystemExit("\n".join(fehler))
    print("Alles in Ordnung")


if __name__ == "__main__":
    main()
