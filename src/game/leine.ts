// Wie tief die Wäscheleine gerade hängt. Ronja und die Leine zeichnen danach, die Simulation kennt nur die Restzeit.
import { LEINE_TICKS, SIZE } from '../sim/constants'
import type { EntityState, SimState } from '../shared/types'

/** Tiefster Punkt des letzten Bilds von `leine` in Weltpixeln, gleich wie in grafik/heimweg.py */
export const LEINE_TIEF = 36
const HALB = SIZE.leine[0] / 2

/** 0: gespannt, 1: ganz unten */
export const leineTiefe = (s: SimState, anteil = 0): number =>
  s.leineRest > 0 ? Math.sin((Math.PI * (LEINE_TICKS - s.leineRest + anteil)) / LEINE_TICKS) : 0

/** Hängt Ronja gerade in dieser Leine? */
export const haengtIn = (s: SimState, e: EntityState): boolean =>
  s.leineRest > 0 && Math.abs(s.player.x - e.x) < HALB + 40 && Math.abs(s.player.y - e.y + SIZE.leine[1]) < 8

/** So weit unter der gespannten Leine steht Ronja. */
export function leineUnterRonja(s: SimState, anteil: number): number {
  const e = s.leineRest > 0 ? s.entities.find((x) => x.kind === 'leine' && haengtIn(s, x)) : undefined
  if (!e) return 0
  const seite = Math.min(1, Math.abs(s.player.x - e.x) / HALB)
  return LEINE_TIEF * leineTiefe(s, anteil) * (1 - seite * seite)
}
