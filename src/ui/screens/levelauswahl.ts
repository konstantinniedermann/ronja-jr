import { DECKEN_LEVEL, GAST, LETZTES_LEVEL, type LevelId } from '../../shared/types'
import { LEVEL_VORGABEN } from '../../sim/constants'
import { kartenBild, ortBild, ronja, sprite } from '../bilder'
import { h, knopf, zeichnung } from '../dom'
import type { Profil } from '../storage'
import { symbol } from '../symbole'
import { LANDSCHAFT } from '../szenen'
import { MENUE } from '../texte'
import { avatar } from './spieler'

/** Mitte der Rundbilder in Prozent des Kartenbilds (16:9), gleich wie ORTE in grafik/karte.py: Durch sie führt der Weg. */
const ORTE: readonly [number, number][] = [
  [10, 61.6],
  [26, 38.7],
  [42, 61.6],
  [58, 38.7],
  [74, 61.6],
  [90, 38.7],
]
/** Auf dem Heimweg geht es denselben Weg zurück: Level 6 steht bei den Bergen, am Ende wartet das Haus. */
const HINWEG: readonly LevelId[] = [0, 1, 2, 3, 4, 5]
const HEIMWEG: readonly LevelId[] = [10, 9, 8, 7, 6]
/** Pfoten zwischen zwei Orten, als Anteil des Weges vom unteren Ort aus (oben ist das Schild im Weg). */
const SCHRITTE = [0.41, 0.52]
/** Abstand der Pfoten von der Wegmitte in Prozent der Bildbreite */
const SPURWEITE = 0.6

const weltVon = (id: LevelId) => LEVEL_VORGABEN[id]!.world

export function levelauswahl(o: {
  profil: Profil
  /** Zuerst den Heimweg zeigen */
  heimweg: boolean
  gewechselt(heimweg: boolean): void
  ton: HTMLElement
  zurueck(): void
  bestenliste(): void
  spieler(): void
  waehle(id: LevelId): void
  gesperrt(text: string): void
}): HTMLElement {
  const { profil } = o
  const name = profil.nick || MENUE.ohneNamen
  const karte = h('div', { class: 'karte' })
  const titel = h('h2', { id: 'levels-titel' })
  const wechsel = h('div', { class: 'wegwechsel' })

  /** Pfoten zwischen den Orten `nr - 1` und `nr`. */
  function spuren(nr: number, begangen: boolean, zurueck: boolean): HTMLElement[] {
    const [x1, y1] = ORTE[nr - 1]!
    const [x2, y2] = ORTE[nr]!
    return SCHRITTE.map((anteil, k) => {
      const t = y1 > y2 ? anteil : 1 - anteil
      // Wie weg_punkte in grafik/karte.py: waagrecht am Ort, dazwischen geschwungen. Gerechnet in Bildbreiten.
      const hoch = ((y2 - y1) * 9) / 16
      const steigung = Math.atan2(((hoch * Math.PI) / 2) * Math.sin(Math.PI * t), x2 - x1)
      const seite = k % 2 ? SPURWEITE : -SPURWEITE
      const x = x1 + (x2 - x1) * t - Math.sin(steigung) * seite
      const y = (y1 * 9) / 16 + (hoch * (1 - Math.cos(Math.PI * t))) / 2 + Math.cos(steigung) * seite
      const pfote = symbol('pfote', `spur ${begangen ? 'an' : ''}`)
      const dreh = steigung + (zurueck ? -Math.PI / 2 : Math.PI / 2)
      pfote.style.cssText = `left:${x}%;top:${(y * 16) / 9}%;rotate:${dreh}rad`
      return pfote
    })
  }

  function ort(id: LevelId, [x, y]: readonly [number, number]): HTMLElement {
    const welt = weltVon(id)
    const text = MENUE.orte[welt].name
    const offen = id <= profil.unlocked
    const sterne = profil.stars[id]
    const dran = offen && id === profil.unlocked && !sterne
    const anzahl = sterne?.filter(Boolean).length ?? 0
    const knoten = h(
      'button',
      {
        type: 'button',
        class: `ort ${offen ? '' : 'zu'} ${dran ? 'dran' : ''}`,
        'data-level': id,
        'aria-disabled': !offen && 'true',
        'aria-label': `${MENUE.level(id, text)}, ${offen ? MENUE.sterneVon3(anzahl) : MENUE.gesperrt}`,
      },
      h('span', { class: 'ort-bild' }, ortBild(welt), !offen && symbol('schloss', 'ort-schloss')),
      sterne && sprite(`hund_${GAST[id]}`, 'ort-gast'),
      dran && ronja('sitz', 'ort-ronja'),
      h('span', { class: 'ort-schild' }, id > 0 && h('b', {}, String(id)), text),
      h(
        'span',
        { class: 'ort-sterne' },
        ...[0, 1, 2].map((s) => symbol(sterne?.[s] ? 'stern' : 'stern_leer')),
      ),
    )
    knoten.addEventListener('click', () => {
      if (offen) return o.waehle(id)
      o.gesperrt(MENUE.zuerst(MENUE.orte[weltVon(profil.unlocked)].name))
      knoten.classList.remove('wackelt')
      void knoten.offsetWidth
      knoten.classList.add('wackelt')
    })
    return h('li', { style: `--x:${x}%;top:${y}%` }, knoten)
  }

  /** Das Haus ist auf dem Heimweg kein Level, sondern das Ziel. */
  function daheim([x, y]: readonly [number, number]): HTMLElement {
    const da = !!profil.stars[LETZTES_LEVEL]
    return h(
      'li',
      { style: `--x:${x}%;top:${y}%` },
      h(
        'div',
        { class: `ort daheim ${da ? '' : 'fern'}` },
        h('span', { class: 'ort-bild' }, ortBild('haus')),
        da && ronja('sitz', 'ort-ronja'),
        h('span', { class: 'ort-schild' }, MENUE.daheim),
      ),
    )
  }

  function zeige(heimweg: boolean) {
    const teile: HTMLElement[] = []
    for (let nr = 1; nr < ORTE.length; nr++) {
      const bis = heimweg ? HEIMWEG[nr - 1]! + 1 : nr
      const begangen = heimweg && bis > LETZTES_LEVEL ? !!profil.stars[LETZTES_LEVEL] : bis <= profil.unlocked
      teile.push(...spuren(nr, begangen, heimweg))
    }
    const orte = heimweg
      ? [...HEIMWEG.map((id, i) => ort(id, ORTE[i + 1]!)).reverse(), daheim(ORTE[0]!)]
      : HINWEG.map((id) => ort(id, ORTE[id]!))
    karte.classList.toggle('nacht', heimweg)
    karte.replaceChildren(
      kartenBild(heimweg, () => zeichnung(LANDSCHAFT)),
      ...teile,
      h('ol', { class: 'orte' }, ...orte),
    )
    titel.textContent = heimweg ? MENUE.heimweg : MENUE.wohin
    if (profil.unlocked > DECKEN_LEVEL)
      wechsel.replaceChildren(
        knopf(
          heimweg ? MENUE.hinweg : MENUE.heimweg,
          () => {
            o.gewechselt(!heimweg)
            zeige(!heimweg)
          },
          {
            symbol: heimweg ? 'zurueck' : 'weiter',
            art: 'haupt',
            klasse: 'klein',
          },
        ),
      )
  }
  zeige(o.heimweg)

  const spieler = h(
    'button',
    { type: 'button', class: 'knopf neben spieler-knopf', 'aria-label': MENUE.spielerWechseln(name) },
    avatar(profil.nick, 0),
    h('span', { class: 'nick' }, name),
  )
  spieler.addEventListener('click', o.spieler)

  return h(
    'section',
    { class: 'schirm levels', 'aria-labelledby': 'levels-titel' },
    h(
      'header',
      { class: 'kopf' },
      knopf(MENUE.zurueck, o.zurueck, { symbol: 'zurueck', rund: true }),
      titel,
      wechsel,
      spieler,
      knopf(MENUE.bestenliste, o.bestenliste, { symbol: 'pokal', rund: true }),
      o.ton,
    ),
    karte,
  )
}
