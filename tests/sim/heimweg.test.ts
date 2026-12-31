// Die Ideen des Heimwegs: Schlitten, Wäscheleine, Seerose, Glühwürmchen und Rasensprenger (docs/spec.md §14).
import { describe, expect, it } from 'vitest'
import {
  LEINE_TICKS,
  LEUCHTEN_TICKS,
  SCHLITTEN_TEMPO,
  SCHLITTEN_WEG,
  SIZE,
  SPRENGER_AN,
  SPRENGER_WARNT,
  TILE,
} from '../../src/sim/constants'
import { AUS, BODEN, HALT, Lauf, START_X, TIPP, bau, fallend } from './hilfen'

const X = 600

describe('Schlitten', () => {
  const objekte: Parameters<typeof bau>[0] = { objekte: [['schlitten', X]] }
  it('macht Ronja schneller, bis die Bahn zu Ende ist', () => {
    const l = new Lauf(bau(objekte)).bis((s) => s.schlittenBis > 0)
    expect(l.anzahl('schlitten')).toBe(1)
    l.tick(AUS, 2)
    expect(l.s.player.vx).toBeCloseTo(240 * SCHLITTEN_TEMPO)
    l.bis((s) => s.schlittenBis === 0)
    expect(l.s.player.x).toBeGreaterThanOrEqual(X + SCHLITTEN_WEG)
    l.tick(AUS, 2)
    expect(l.s.player.vx).toBe(240)
    expect(l.anzahl('schlitten_ende')).toBe(1)
  })
  it('trägt das Tempo auch durch einen Sprung', () => {
    const l = new Lauf(bau(objekte)).bis((s) => s.schlittenBis > 0).tick(AUS, 3)
    l.tick(TIPP).tick(HALT, 10)
    expect(l.s.player.onGround).toBe(false)
    expect(l.s.player.vx).toBeCloseTo(240 * SCHLITTEN_TEMPO)
  })
  it('rammt Geräte weg, ohne ein Herz zu kosten', () => {
    const l = new Lauf(
      bau({
        objekte: [
          ['schlitten', X],
          ['waschmaschine', X + 500],
          ['backofen', X + 800],
        ],
      }),
    ).bis((s) => s.player.x > X + 1000)
    expect([l.s.kos, l.s.hearts, l.s.noHit]).toEqual([2, 3, true])
  })
  it('steht nach einem Sturz wieder bereit', () => {
    const l = new Lauf(
      bau({ ...objekte, kachel: (r, c) => (c >= 20 && c < 60 && r >= 9 ? 'leer' : undefined) }),
    ).bis((s) => s.hearts < 3)
    expect(l.s.schlittenBis).toBe(0)
    expect(l.s.entities[0]!.alive).toBe(true)
  })
})

describe('Wäscheleine', () => {
  const level = bau({ objekte: [['leine', START_X]] })
  const aufLeine = () =>
    new Lauf(level, fallend(START_X, BODEN - SIZE.leine[1] - 1)).bis((s) => s.leineRest > 0)
  const hoehe = (tippAb: number | null) => {
    const l = aufLeine()
    for (let i = 0; l.s.leineRest > 0; i++) l.tick(i === tippAb ? TIPP : AUS)
    return l.hoehe()
  }
  it('hält Ronja kurz fest und wirft sie von selbst hoch', () => {
    const l = aufLeine()
    const { x } = l.s.player
    l.tick(AUS, LEINE_TICKS - 1)
    expect(l.s.player.x).toBe(x)
    l.tick()
    expect(l.s.player.vy).toBeLessThan(0)
    l.tick(AUS, 2)
    expect(l.s.player.x).toBeGreaterThan(x)
  })
  it('wirft höher, wer im tiefen Moment tippt, aber nicht, wer sofort tippt', () => {
    const normal = hoehe(null)
    expect(hoehe(10)).toBeGreaterThan(normal * 1.5)
    expect(hoehe(LEINE_TICKS - 1)).toBeGreaterThan(normal * 1.5)
    expect(hoehe(0)).toBeCloseTo(normal)
  })
  it('gibt die Pirouette wieder frei', () => {
    const l = aufLeine()
    l.bis((s) => s.leineRest === 0).tick(AUS, 5)
    l.tick(TIPP)
    expect(l.anzahl('pirouette')).toBe(1)
  })
  it('macht aus einem Tipp kurz davor keine Pirouette', () => {
    const l = new Lauf(level, fallend(START_X, BODEN - SIZE.leine[1] - 12)).tick(TIPP)
    expect(l.anzahl('pirouette')).toBe(0)
  })
})

describe('Seerose', () => {
  const teich = (n = 1) =>
    bau({
      kachel: (r, c) => (c >= 6 && c < 60 ? (r === 10 ? 'wasser' : 'leer') : undefined),
      objekte: Array.from({ length: n }, (_, i) => ['seerose', 384 + i * 192, BODEN + 24]),
    })
  it('trägt Ronja und sinkt unter ihr', () => {
    const l = new Lauf(teich()).bis((s) => s.player.x > 400)
    expect(l.s.player.onGround).toBe(true)
    expect(l.s.player.y).toBeGreaterThan(BODEN)
    expect(l.s.entities[0]!.y - SIZE.seerose[1]).toBeCloseTo(l.s.player.y, 0)
  })
  it('steigt wieder, sobald niemand mehr darauf steht', () => {
    const l = new Lauf(teich()).bis((s) => s.player.x > 440)
    const tief = l.s.entities[0]!.y
    l.tick(TIPP).tick(HALT, 20)
    expect(l.s.entities[0]!.y).toBeLessThan(tief)
  })
  it('reicht im Tempo des Heimwegs für den Lauf über ein ganzes Blatt', () => {
    const l = new Lauf({ ...teich(), speed: 330 }).bis((s) => s.player.x > 384 + 96 + 20)
    expect(l.s.hearts).toBe(3)
    expect(l.s.player.onGround).toBe(true)
  })
  it('liegt das nächste Blatt dicht daran, muss Ronja hinüberhüpfen', () => {
    const l = new Lauf({ ...teich(3), speed: 330 }).bis((s) => s.hearts < 3 || s.player.x > 900)
    expect(l.s.hearts).toBe(2)
  })
  it('geht unter, wenn Ronja zu lange darauf bleibt', () => {
    const s0 = new Lauf(teich()).bis((s) => s.player.x > 330).s
    // Als hielte sie jemand fest: immer wieder an dieselbe Stelle.
    const l = new Lauf(teich(), s0)
    let nass = false
    for (let i = 0; i < 200 && !nass; i++) {
      l.s = { ...l.s, player: { ...l.s.player, x: 384 } }
      l.tick()
      nass = l.s.hearts < 3
    }
    expect(nass).toBe(true)
  })
})

describe('Glühwürmchen', () => {
  const schlucht = (mitSchwarm: boolean) =>
    bau({
      kachel: (r, c) => (c >= 12 && c < 21 && r >= 9 ? 'leer' : undefined),
      objekte: [
        ...(mitSchwarm ? ([['schwarm', 450]] as [['schwarm', number]]) : []),
        ['ast', 12 * TILE + 72, BODEN + 24],
        ['ast', 15 * TILE + 72, BODEN + 24],
        ['ast', 18 * TILE + 72, BODEN + 24],
      ],
    })
  it('lassen Äste leuchten, die dann tragen', () => {
    const l = new Lauf(schlucht(true)).bis((s) => s.player.x > 23 * TILE)
    expect(l.anzahl('leuchten')).toBe(1)
    expect(l.s.hearts).toBe(3)
  })
  it('ohne sie fällt Ronja durch', () => {
    const l = new Lauf(schlucht(false)).bis((s) => s.hearts < 3)
    expect(l.anzahl('sturz')).toBe(1)
  })
  it('verlöschen nach einer Weile und wecken beim nächsten Mal neu', () => {
    const l = new Lauf(
      bau({
        objekte: [
          ['schwarm', 450],
          ['schwarm', 2200],
        ],
      }),
    ).bis((s) => s.leuchten > 0)
    l.bis((s) => s.leuchten === 0, AUS, LEUCHTEN_TICKS + 60)
    l.bis((s) => s.leuchten > 0)
    expect(l.anzahl('leuchten')).toBe(2)
  })
})

describe('Rasensprenger', () => {
  const Q = START_X + 700
  const level = bau({ objekte: [['sprenger', Q]] })
  it('hebt Ronja mit seinem Strahl hoch, auch ohne Tipp', () => {
    const l = new Lauf(level)
    let hoch = 0
    while (l.s.player.x < Q + 200) {
      l.tick()
      hoch = Math.max(hoch, BODEN - l.s.player.y)
    }
    expect(hoch).toBeGreaterThan(300)
    expect(l.anzahl('sprenger')).toBe(1)
    expect(l.s.hearts).toBe(3)
  })
  it('wartet auf Ronja: erst Ruhe, dann Vorwarnung, dann Strahl', () => {
    const l = new Lauf(level)
    const phase = () => l.s.entities[0]!.phase
    l.tick()
    expect(phase()).toBe('ruhe')
    l.bis((s) => s.player.x > Q - SPRENGER_WARNT + 10)
    expect(phase()).toBe('warnung')
    l.bis((s) => s.player.x > Q - SPRENGER_AN + 10)
    expect(phase()).toBe('aktiv')
    l.bis((s) => s.player.x > Q + SPRENGER_AN + 10)
    expect(phase()).toBe('ruhe')
  })
})
