# Stand der Umsetzung
Veröffentlicht ist der Stand bis Level 10, die Levels 11 bis 14 warten auf die Freigabe. Ein Push auf `main` prüft, baut und veröffentlicht.

| Task | Stand |
|---|---|
| 0 Gerüst | fertig |
| 1 Simulation | fertig |
| 2 Levels und Bot | fertig |
| 3 Bestenliste, Pages | fertig |
| 4 Darstellung | fertig |
| 5 Menüs | fertig |
| 6 Ronja | fertig |
| 7 Welt | fertig |
| 8 Ton | fertig |
| 9 Zusammenbau | fertig |
| 10 Veröffentlichen | fertig: https://konstantinniedermann.github.io/ronja-jr/ |
| Ausbau «Ronja lernt dazu» (Spec §13) | fertig: fünf neu gebaute Levels, Fähigkeiten, Rettungsblase, Kissen, Kapitelbilder, zwei Tonschalter |
| Gemeinsamer Baustein: Startbildschirm-Anleitung, «Das Spiel ist zu Ende» | fertig und veröffentlicht, hier und in ronja-td |
| «Ronjas Heimweg», Levels 6 bis 10 (Spec §14) | fertig: fünf Levels mit eigenem Einfall, zweite Kartenseite, Kapitelbilder, zweiter Schluss |
| Daheim und Albtraum, Levels 11 bis 14, Level 10 überarbeitet (Spec §15) | umgesetzt, noch nicht veröffentlicht |

**Nächster Schritt:** auf echten Handys ausprobieren, siehe letzte Zeile der Nachweise.

## Nachweise zu Spec §12
| Punkt | Nachweis |
|---|---|
| Orte, Geschichte, Menüs, Ton, Bestenliste vollständig | E2E `komplett`, `menue`, `spiel`; Suche nach TODO und Platzhaltern ohne Fund, Ersatzgrafik gibt es nur im Entwicklungsserver |
| Ronja erkennbar, Animationen ohne Sprünge | Vergleich Standbild gegen drei Fotos; Bildfolgen aus `node tools/schau.mjs <ordner> bewegung` Bild für Bild angesehen |
| Übergänge, Ladeanzeige, Rückmeldung, Feier | Bildfolgen Ziel, Umarmung, Finale; zwei Durchgänge «Blick von aussen» ohne Vorwissen, Befunde behoben |
| Bot beendet alle Levels, Tests, Lint, Build | `npm test`: 1308 Tests, 9 übersprungen (Prüfungen, für die es im jeweiligen Level nichts gibt); `npm run e2e`: Chromium 179, WebKit 178 und 1 übersprungen (volle Speichergrenze, nur in Chromium prüfbar), Leistung 7; `pages-check` 12.10 MB |
| Daheim und Albtraum (Spec §15) | alle Zahlen vom 31.12.2026: `npm test` 1436 Tests, 11 übersprungen; der Bot schafft die Levels 11 bis 14 fehlerfrei, ohne Segeln geht keines der Levels 12 bis 14, ohne Wandsprung weder 13 noch 14. E2E `albtraum`: vor 30 Sternen keine Spur, Bestätigung ab 18, Neustart ohne Herzen. `npm run e2e` in Chromium und WebKit und die Leistungsprüfung sind grün, `pages-check` 13.93 MB. Von Menschen noch nicht gespielt |
| Unter 8 ms je Bild bei vierfach gebremstem Prozessor | auf der veröffentlichten Seite 95 % der Bilder unter 3.6 bis 5.3 ms, Median 1.6 bis 2.5 ms. Auf dem ausgelasteten Rechner einmal bis 8.6 ms, zwei Wiederholungen bis 7.4 ms. Speicher wächst über Level 5 nicht |
| Update von der ersten Fassung | E2E `offline` mit dem damaligen Service Worker: Offene Seiten spielen zu Ende, danach läuft die neue Fassung, Spielstand bleibt |
| Schwierigkeit | künstlicher Spieler mit Streuung: steigt von Level 1 bis 5, ausser dass Level 3 im Modell etwas schwerer ist als Level 4. Heimweg nach demselben Modell, Herzverluste je Lauf bei kleiner und grosser Streuung: Level 6 1.3 und 2.8 (Level 3: 2.3 und 5.4), Level 10 1.3 und 4.0 (Level 5: 2.7 und 5.2). Der Heimweg ist im Modell also eher leichter als gedacht. Von Kindern noch nicht gespielt |
| Jeder Bildschirm und Levelabschnitt angesehen | `node tools/schau.mjs <ordner>` in 667×375, 844×390, 915×412, mit Notch und im Hochformat |
| Veröffentlichte Seite durchgespielt | `RONJA_URL=https://konstantinniedermann.github.io/ronja-jr/ npm run e2e` nach dem Heimweg: Chromium und WebKit je 133 grün, 46 übersprungen (prüfen nur den lokalen Stand), Leistung 7 grün. In WebKit davon einer erst nach Berichtigung des Tests, der über ein echtes Netz auf sein eigenes zurückgehaltenes Bild wartete |
| Nur auf dem echten Handy prüfbar | Bildrate, Ton (auch nach einem Anruf), Tippgefühl, Tastatur bei der Namensfrage, Anleitung und Installation auf dem Startbildschirm (iPhone und Android), Vorleser |
