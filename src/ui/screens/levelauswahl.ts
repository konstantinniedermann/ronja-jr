import { ALBTRAUM, DECKEN_LEVEL, GAST, istAlbtraum, type LevelId } from '../../shared/types'
import { LEVEL_VORGABEN } from '../../sim/constants'
import { albtraumOffen, istOffen } from '../bestenliste'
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
export type Kartenseite = 'hinweg' | 'heimweg' | 'albtraum'
/**
 * Level je Ort, von links. Auf dem Heimweg geht es denselben Weg zurück, im Albtraum auch, aber nur noch drei Orte weit.
 */
const WEGE: Record<Kartenseite, readonly (LevelId | null)[]> = {
  hinweg: [0, 1, 2, 3, 4, 5],
  heimweg: [11, 10, 9, 8, 7, 6],
  albtraum: [ALBTRAUM[2]!, null, ALBTRAUM[1]!, null, ALBTRAUM[0]!, null],
}
/** Pfoten zwischen zwei Orten, als Anteil des Weges vom unteren Ort aus (oben ist das Schild im Weg). */
const SCHRITTE = [0.41, 0.52]
/** Abstand der Pfoten von der Wegmitte in Prozent der Bildbreite */
const SPURWEITE = 0.6

const weltVon = (id: LevelId) => LEVEL_VORGABEN[id]!.world

export function levelauswahl(o: {
  profil: Profil
  /** Diese Seite zuerst zeigen */
  seite: Kartenseite
  gewechselt(seite: Kartenseite): void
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
    const offen = istOffen(profil, id)
    const sterne = profil.stars[id]
    const dran = offen && (istAlbtraum(id) || id === profil.unlocked) && !sterne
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
      sterne && sprite(`hund_${GAST[id]}${istAlbtraum(id) ? '_blut' : ''}`, 'ort-gast'),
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
      const zuerst = istAlbtraum(id) ? ALBTRAUM.find((a) => !profil.stars[a])! : profil.unlocked
      o.gesperrt(MENUE.zuerst(MENUE.orte[weltVon(zuerst)].name))
      knoten.classList.remove('wackelt')
      void knoten.offsetWidth
      knoten.classList.add('wackelt')
    })
    return h('li', { style: `--x:${x}%;top:${y}%` }, knoten)
  }

  /** Ist der Weg zwischen den Orten `nr - 1` und `nr` schon begangen? null: Da führt kein Weg durch. */
  function begangen(seite: Kartenseite, nr: number): boolean | null {
    if (seite === 'hinweg') return istOffen(profil, WEGE.hinweg[nr]!)
    if (seite === 'heimweg') return istOffen(profil, WEGE.heimweg[nr - 1]!)
    const ziel = WEGE.albtraum.slice(0, nr).findLast((id) => id !== null)!
    return WEGE.albtraum.slice(nr).some((id) => id !== null) ? istOffen(profil, ziel) : null
  }

  function zeige(seite: Kartenseite) {
    const weg = WEGE[seite]
    const zurueck = seite !== 'hinweg'
    const teile: HTMLElement[] = []
    for (let nr = 1; nr < ORTE.length; nr++) {
      const an = begangen(seite, nr)
      if (an !== null) teile.push(...spuren(nr, an, zurueck))
    }
    const orte = weg.flatMap((id, i) => (id === null ? [] : [ort(id, ORTE[i]!)]))
    if (zurueck) orte.reverse()
    karte.classList.toggle('nacht', zurueck)
    karte.classList.toggle('albtraum', seite === 'albtraum')
    karte.replaceChildren(
      kartenBild(zurueck, () => zeichnung(LANDSCHAFT)),
      ...teile,
      h('ol', { class: 'orte' }, ...orte),
    )
    titel.textContent = { hinweg: MENUE.wohin, heimweg: MENUE.heimweg, albtraum: MENUE.albtraumWohin }[seite]
    const nach = (ziel: Kartenseite, zeichen: 'zurueck' | 'weiter', klasse = '') =>
      knopf(
        MENUE[ziel],
        () => {
          o.gewechselt(ziel)
          zeige(ziel)
        },
        { symbol: zeichen, art: 'haupt', klasse: `klein ${klasse}` },
      )
    if (profil.unlocked <= DECKEN_LEVEL) return
    // Vom Albtraum gibt es keine Spur, bevor er offen ist.
    if (seite === 'hinweg') wechsel.replaceChildren(nach('heimweg', 'weiter'))
    else if (seite === 'albtraum') wechsel.replaceChildren(nach('heimweg', 'zurueck'))
    else
      wechsel.replaceChildren(
        nach('hinweg', 'zurueck'),
        ...(albtraumOffen(profil) ? [nach('albtraum', 'weiter', 'blutig')] : []),
      )
  }
  zeige(o.seite)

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
