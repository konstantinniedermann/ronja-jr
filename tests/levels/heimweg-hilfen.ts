// Was auf dem Heimweg (Levels 6 bis 10) über die gemeinsamen Zusagen hinaus gilt, siehe docs/spec.md §13 und §14.
import { expect, it } from 'vitest'
import { LEVELS } from '../../src/levels'
import type { LevelDef, LevelId, SimState } from '../../src/shared/types'
import { amCheckpoint } from '../../src/sim/bot'
import { SIZE, SPRENGER_AN, SPRENGER_AUS, TILE } from '../../src/sim/constants'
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
      const { stellen, ende } = gehe(pflicht, start)
      expect(stellen.filter((f) => f.fenster < 8)).toEqual([])
      expect(['schmust', 'ziel']).toContain(ende.status)
    },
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
            for (let i = 0; i < 400 && !s.player.onGround && s.status === 'laeuft'; i++) {
              const jetzt = tippt && s.leineRest === 8
              s = step(s, level, { down: jetzt, pressed: jetzt })
              expect(
                schaden(s),
                `Leine in Spalte ${leine.x / TILE}, Versatz ${dx}, Tipp ${tippt}`,
              ).toBeUndefined()
            }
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
