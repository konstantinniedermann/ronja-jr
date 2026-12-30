import { describe, expect, it } from 'vitest'
import { wetterleuchten } from '../../src/game/blitz'

const BILDER = 60
const verlauf = (ruhig: boolean) =>
  Array.from({ length: 60 * BILDER }, (_, i) => wetterleuchten(i / BILDER, ruhig))

describe('Wetterleuchten', () => {
  it('hellt höchstens einmal in fünf Sekunden auf und bleibt ein Schleier', () => {
    const hell = verlauf(false)
    const beginne = hell.flatMap((h, i) => (h > 0 && !hell[i - 1] ? [i / BILDER] : []))
    expect(beginne.length).toBeGreaterThan(3)
    for (const [i, b] of beginne.entries()) if (i) expect(b - beginne[i - 1]!).toBeGreaterThan(5)
    expect(Math.max(...hell)).toBeLessThan(0.4)
  })

  it('flackert nicht: einmal hell, dann nur noch dunkler', () => {
    const hell = verlauf(false)
    const gipfel = hell.filter((h, i) => h > (hell[i - 1] ?? 0) && h >= (hell[i + 1] ?? 0)).length
    const beginne = hell.filter((h, i) => h > 0 && !hell[i - 1]).length
    expect(gipfel).toBe(beginne)
  })

  it('bleibt bei reduzierter Bewegung aus', () => {
    expect(Math.max(...verlauf(true))).toBe(0)
  })
})
