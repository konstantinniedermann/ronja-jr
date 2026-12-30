// Die Leine und Ronja hängen immer gleich tief, sonst schwebte sie über dem Seil.
import { expect, test } from 'vitest'
import { LEINE_TIEF, haengtIn, leineTiefe, leineUnterRonja } from '../../src/game/leine'
import { LEVELS } from '../../src/levels/index'
import type { SimState } from '../../src/shared/types'
import { LEINE_TICKS, SIZE } from '../../src/sim/constants'
import { createSim } from '../../src/sim/sim'

function inDerLeine(rest: number, versatz = 0): { s: SimState; leine: SimState['entities'][number] } {
  const s = createSim(LEVELS[7])
  const leine = s.entities.find((e) => e.kind === 'leine')!
  s.player.x = leine.x + versatz
  s.player.y = leine.y - SIZE.leine[1]
  s.leineRest = rest
  return { s, leine }
}

test('gespannt, in der Mitte der Zeit am tiefsten, am Schluss wieder gespannt', () => {
  expect(leineTiefe(inDerLeine(0).s)).toBe(0)
  expect(leineTiefe(inDerLeine(LEINE_TICKS).s)).toBeCloseTo(0)
  expect(leineTiefe(inDerLeine(LEINE_TICKS / 2).s)).toBeCloseTo(1)
})

test('Ronja sinkt in der Mitte der Leine ganz ein, an den Pfosten gar nicht', () => {
  const mitte = inDerLeine(LEINE_TICKS / 2)
  expect(haengtIn(mitte.s, mitte.leine)).toBe(true)
  expect(leineUnterRonja(mitte.s, 0)).toBeCloseTo(LEINE_TIEF)
  expect(leineUnterRonja(inDerLeine(LEINE_TICKS / 2, SIZE.leine[0] / 2).s, 0)).toBeCloseTo(0)
})

test('ohne Federn und neben der Leine bleibt sie, wo sie ist', () => {
  expect(leineUnterRonja(inDerLeine(0).s, 0)).toBe(0)
  expect(leineUnterRonja(inDerLeine(LEINE_TICKS / 2, 400).s, 0)).toBe(0)
})
