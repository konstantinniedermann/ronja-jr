// Zusagen für den Albtraum, docs/spec.md §15: schaffbar, aber nur mit den Fähigkeiten, und ohne Gnade.
import { describe, expect, it } from 'vitest'
import { LEVELS } from '../../src/levels'
import type { EntityKind, Faehigkeit, LevelId } from '../../src/shared/types'
import { amCheckpoint, loese, solve, spieleBand, strecke } from '../../src/sim/bot'
import { LEVEL_VORGABEN, ROWS, SIZE, TILE } from '../../src/sim/constants'
import { createSim } from '../../src/sim/sim'

const LANGE = 400_000
const STRECKEN = [0, 1, 2]

/** `braucht`: diese Fähigkeit fehlt auf mindestens einer Strecke so sehr, dass es keinen Weg mehr gibt. */
export function pruefeAlbtraum(
  id: LevelId,
  teil: 'start' | 'strecken' | 'kissen',
  braucht: readonly Faehigkeit[] = [],
): void {
  const level = LEVELS[id]
  const vorgabe = LEVEL_VORGABEN[id]!
  const alle = (...arten: EntityKind[]) => level.entities.filter((e) => arten.includes(e.kind))
  const checkpoints = alle('checkpoint')

  if (teil === 'start')
    describe(`Level ${id}`, () => {
      it('hält die Vorgaben ein', () => {
        expect([level.id, level.world, level.speed, level.width]).toEqual([
          id,
          vorgabe.world,
          vorgabe.speed,
          vorgabe.width,
        ])
        expect(level.hart).toBe(true)
        expect(level.hints).toEqual([])
        expect(checkpoints).toHaveLength(2)
        expect(alle('kissen')).toHaveLength(3)
        expect(alle('ziel')).toHaveLength(1)
      })

      it('gibt Menschen festen Boden und freien Platz', () => {
        for (const e of alle('checkpoint', 'ziel')) {
          const halb = SIZE[e.kind][0] / 2 + SIZE.ronja[0] / 2
          for (let c = Math.floor((e.x - halb) / TILE); c < Math.ceil((e.x + halb) / TILE); c++)
            for (let r = 0; r < ROWS; r++)
              expect(level.tiles[r]![c], `${e.kind}, Spalte ${c}, Zeile ${r}`).toBe(
                r * TILE < e.y ? 'leer' : 'boden',
              )
        }
      })

      it.each(braucht)(
        'ist ohne %s nicht zu schaffen, auch nicht auf den Tick genau',
        (f) => {
          const ohne = { ...level, kann: level.kann.filter((k) => k !== f) }
          const wege = STRECKEN.map((nr) => {
            const { level: teil, ...ab } = strecke(ohne, nr)
            return loese(teil, { noHit: true, slack: 0, ...ab })
          })
          expect(wege).toContain(null)
        },
        LANGE,
      )
    })

  if (teil === 'strecken')
    describe(`Level ${id} von Mensch zu Mensch`, () => {
      it.each(STRECKEN)(
        'Strecke %i ist fehlerfrei zu schaffen, mit einem Tick Spielraum je Tipp',
        (nr) => {
          const { level: teil, ...ab } = strecke(level, nr)
          const loesung = loese(teil, { noHit: true, slack: 1, ...ab })
          expect(loesung).not.toBeNull()
          const start =
            ab.fromCheckpoint === undefined ? createSim(teil) : amCheckpoint(teil, ab.fromCheckpoint)
          const ende = spieleBand(teil, loesung!.band, start)
          expect([ende.status, ende.noHit]).toEqual(['ziel', true])
        },
        LANGE,
      )
    })

  if (teil === 'kissen')
    describe(`Kissen in Level ${id}`, () => {
      it.each(alle('kissen').map((k, i) => [i + 1, k.id]))(
        'Kissen %i ist zu holen, ohne ein Herz zu verlieren',
        (_, pillowId) => {
          const band = solve(level, { noHit: true, slack: 1, pillowId })
          expect(band).not.toBeNull()
          const kissen = level.entities.find((e) => e.id === pillowId)!
          const davor = checkpoints.filter((c) => c.x < kissen.x).at(-1)
          const geholt: (number | undefined)[] = []
          const ende = spieleBand(level, band!, davor && amCheckpoint(level, davor.id), (s) =>
            geholt.push(...s.events.filter((e) => e.type === 'kissen').map((e) => e.id)),
          )
          expect(geholt).toContain(pillowId)
          expect(ende.noHit).toBe(true)
        },
        LANGE,
      )
    })
}
