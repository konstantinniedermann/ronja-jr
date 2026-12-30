// Was auf dem Heimweg (Levels 6 bis 10) über die gemeinsamen Zusagen hinaus gilt, siehe docs/spec.md §13 und §14.
import { expect, it } from 'vitest'
import { LEVELS } from '../../src/levels'
import type { LevelDef, LevelId, SimState } from '../../src/shared/types'
import { amCheckpoint } from '../../src/sim/bot'
import { fest } from '../../src/sim/entities'
import { HZ, SIZE, SPRENGER_AN, SPRENGER_AUS, TILE } from '../../src/sim/constants'
import { createSim, step } from '../../src/sim/sim'
import { haengendeWaende, rueckwurf } from './rueckwurf'

const AUS = { down: false, pressed: false }
const schaden = (s: SimState) => s.events.find((e) => e.type === 'treffer' || e.type === 'sturz')

/** Ein einziger Tipp, `halten` Ticks lang, bis zur Landung. Null bei Schaden. */
function einTipp(s: SimState, level: LevelDef, halten: number): SimState | null {
  for (let k = 0; k < 500; k++) {
    s = step(s, level, { down: k < halten, pressed: k === 0 })
    if (schaden(s)) return null
    if (k > 0 && (s.player.onGround || s.status !== 'laeuft')) return s
  }
  return null
}

export interface Stelle {
  spalte: number
  /** So viele Ticks lang gelingt hier ein einzelner Sprung ohne Pirouette. */
  fenster: number
}

/** Läuft ohne Tipp bis zur nächsten Gefahr, nimmt dort die Mitte des grössten Fensters und so weiter. */
export function gehe(level: LevelDef, start: SimState): { stellen: Stelle[]; ende: SimState } {
  let s = start
  const stellen: Stelle[] = []
  for (let n = 0; n < 80; n++) {
    const pfad = [s]
    for (;;) {
      s = step(s, level, AUS)
      if (schaden(s) || s.status !== 'laeuft' || (s.player.onGround && s.player.vx === 0)) break
      pfad.push(s)
    }
    if (s.status === 'schmust' || s.status === 'ziel') break
    const gefahr = schaden(s)?.x ?? s.player.x
    let bester: SimState[] = []
    for (const halten of [1, 6, 12, 25]) {
      let lauf: SimState[] = []
      for (const vor of pfad.slice(-150)) {
        const danach = vor.player.onGround || vor.coyote > 0 ? einTipp(vor, level, halten) : null
        lauf = danach && danach.player.x > gefahr + 1 ? [...lauf, danach] : []
        if (lauf.length > bester.length) bester = lauf
      }
    }
    stellen.push({ spalte: Math.round(gefahr / TILE), fenster: bester.length })
    if (bester.length === 0) break
    s = bester[Math.floor(bester.length / 2)]!
  }
  return { stellen, ende: s }
}

/** Stege und Dächer, unter denen ein Weg durchführt: erste und letzte Spalte, Zeile. */
function hoheFlaechen(level: LevelDef): [von: number, bis: number, zeile: number][] {
  const traegt = (r: number, c: number) => {
    const k = level.tiles[r]?.[c]
    return k !== undefined && (k === 'einweg' || fest(k))
  }
  const hoch = (r: number, c: number) =>
    traegt(r, c) &&
    !traegt(r - 1, c) &&
    Array.from({ length: 10 - r }, (_, i) => r + 1 + i).some((u) => !traegt(u, c))
  const liste: [number, number, number][] = []
  for (let r = 0; r <= 7; r++)
    for (let c = 1; c < level.width; c++) {
      if (!hoch(r, c)) continue
      const von = c
      while (hoch(r, c + 1)) c++
      if (c > von) liste.push([von, c, r])
    }
  return liste
}

/** Wer oben nichts oder irgendwo einmal tippt: 60 Ticks nach der Landung kein Treffer, 30 bis zur nächsten Lücke. */
function abgang(ganz: LevelDef, von: number, bis: number, zeile: number): string[] {
  // Nur was in Reichweite steht. Ein Gerät auf der Fläche selbst ist schon k.o.
  const entities = ganz.entities.filter(
    (e) =>
      e.x > (von - 5) * TILE && e.x < (bis + 30) * TILE && !(e.y === zeile * TILE && e.x < (bis + 1) * TILE),
  )
  const level: LevelDef = { ...ganz, entities }
  const s0 = createSim(level)
  const frei = s0.entities.map((e) => (e.kind === 'checkpoint' ? { ...e, phase: 'aktiv' as const } : e))
  const fehler: string[] = []
  for (const halten of [0, 2, 12, 30, 60, 90])
    for (let x = von * TILE; x <= (bis + 3) * TILE; x += 18) {
      let s: SimState = {
        ...s0,
        entities: frei,
        player: { ...s0.player, x: Math.min(x, (bis + 1) * TILE), y: zeile * TILE },
      }
      for (let i = 0; i < 20 && s.player.x < x; i++) s = step(s, level, AUS)
      let danach = -1
      for (let i = 0; i < 600 && danach < HZ && s.status === 'laeuft'; i++) {
        s = step(s, level, { down: i < halten, pressed: halten > 0 && i === 0 })
        const e = schaden(s)
        if (e && !(e.type === 'sturz' && danach >= 30))
          fehler.push(`Tipp bei ${(x / TILE).toFixed(1)}, ${halten} Ticks: ${e.type} ${danach} nach Landung`)
        if (e) break
        if (danach >= 0) danach++
        else if (s.player.onGround && s.player.y > zeile * TILE) danach = 0
      }
    }
  return fehler
}

export function pruefeHeimweg(id: LevelId): void {
  const level = LEVELS[id]
  const pflicht: LevelDef = { ...level, kann: [] }
  const menschen = level.entities.filter((e) => e.kind === 'checkpoint')
  const anfaenge: [string, SimState][] = [
    ['Start', createSim(pflicht)],
    ...menschen.map((m, i): [string, SimState] => [`Mensch ${i + 1}`, amCheckpoint(pflicht, m.id)]),
  ]

  it.each(anfaenge)(
    `Level ${id} lässt ab %s an jeder Gefahr mindestens 8 Ticks für einen Sprung ohne Pirouette`,
    (_, start) => {
      // Der Sprenger läuft mit der Uhr: Der Weg muss in jedem Takt gelingen.
      const dauer = SPRENGER_AUS + SPRENGER_AN
      const takte = level.entities.some((e) => e.kind === 'sprenger') ? [0, 25, 50, 75, 100, 125] : [0]
      for (const takt of takte) {
        const entities = start.entities.map((e) =>
          e.kind === 'sprenger' ? { ...e, timer: (e.timer + takt) % dauer } : e,
        )
        const { stellen, ende } = gehe(pflicht, { ...start, entities })
        expect(
          stellen.filter((f) => f.fenster < 8),
          `Takt ${takt}`,
        ).toEqual([])
        expect(['schmust', 'ziel']).toContain(ende.status)
      }
    },
  )

  it.each(hoheFlaechen(level))(
    `Level ${id}: Von der hohen Fläche in Spalte %i bis %i, Zeile %i, landet Ronja sicher`,
    (von, bis, zeile) => expect(abgang(level, von, bis, zeile)).toEqual([]),
  )

  const waende = haengendeWaende(level)
  it.runIf(waende.length > 0).each(waende)(
    `Level ${id}: Der Rückwurf an der Wand in Spalte %i kostet nie ein Herz`,
    (c) => {
      const { geworfen, schaden: orte } = rueckwurf(level, c)
      expect(geworfen).toBeGreaterThan(0)
      expect(orte).toEqual([])
    },
  )

  const leinen = level.entities.filter((e) => e.kind === 'leine')
  it.runIf(leinen.length > 0)(
    `Level ${id}: Nach jeder Leine landet Ronja ohne Tipp und mit einem sicher`,
    () => {
      for (const leine of leinen)
        for (let dx = -90; dx <= 90; dx += 15)
          for (const tippt of [false, true]) {
            const s0 = createSim(level)
            const y = leine.y - SIZE.leine[1] - 1
            let s: SimState = {
              ...s0,
              coyote: 0,
              player: { ...s0.player, x: leine.x + dx, y, vy: 300, onGround: false },
            }
            s = step(s, level, AUS)
            expect(s.leineRest, 'die Leine federt').toBeGreaterThan(0)
            for (let i = 0; i < 400 && !s.player.onGround && s.status === 'laeuft'; i++) {
              const jetzt = tippt && s.leineRest === 8
              s = step(s, level, { down: jetzt, pressed: jetzt })
              expect(
                schaden(s),
                `Leine in Spalte ${leine.x / TILE}, Versatz ${dx}, Tipp ${tippt}`,
              ).toBeUndefined()
            }
            expect(s.player.onGround).toBe(true)
          }
    },
  )

  const sprenger = level.entities.filter((e) => e.kind === 'sprenger')
  it.runIf(sprenger.length > 0)(
    `Level ${id}: Kein Rasensprenger wirft Ronja in Gefahr, egal in welchem Takt`,
    () => {
      for (const q of sprenger)
        for (let timer = 0; timer < SPRENGER_AUS + SPRENGER_AN; timer += 5) {
          const s0 = createSim(level)
          let s: SimState = {
            ...s0,
            entities: s0.entities.map((e) => (e.id === q.id ? { ...e, timer } : e)),
            player: { ...s0.player, x: q.x - 90, y: q.y },
          }
          let boden = 0
          for (let i = 0; i < 300 && boden < 30 && s.status === 'laeuft'; i++) {
            s = step(s, level, AUS)
            expect(schaden(s), `Sprenger in Spalte ${q.x / TILE}, Takt ${timer}`).toBeUndefined()
            boden = s.player.onGround && s.player.x > q.x + 80 ? boden + 1 : 0
          }
        }
    },
  )
}
