import { expect, it } from 'vitest'
import { LEVELS } from '../../src/levels'
import type { SimState } from '../../src/shared/types'
import { TILE } from '../../src/sim/constants'
import { createSim, step } from '../../src/sim/sim'
import { pruefeHeimweg } from './heimweg-hilfen'

pruefeHeimweg(10)

it('Level 10: Zum Kissen über dem Rasensprenger genügt ein Tipp in einem Fenster von mindestens 30 Ticks', () => {
  const level = LEVELS[10]
  const start = createSim(level)
  const strahl = level.entities.find((e) => e.kind === 'sprenger' && Math.floor(e.x / TILE) === 261)!
  const gelingt = (tipp: number) => {
    let s: SimState = { ...start, player: { ...start.player, x: strahl.x - 300, y: strahl.y } }
    for (let i = 0; i < 200; i++) {
      s = step(s, level, { down: i === tipp, pressed: i === tipp })
      if (s.events.some((e) => e.type === 'kissen')) return true
    }
    return false
  }
  let fenster = 0
  let laenge = 0
  for (let tipp = 0; tipp < 120; tipp++) {
    laenge = gelingt(tipp) ? laenge + 1 : 0
    fenster = Math.max(fenster, laenge)
  }
  expect(fenster).toBeGreaterThanOrEqual(30)
})
