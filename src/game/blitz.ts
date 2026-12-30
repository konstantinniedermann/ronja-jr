const ALLE = 7.5
const AUF = 0.12
const AB = 0.9
const HELL = 0.34

/**
 * Wetterleuchten am Bach: Deckkraft des hellen Schleiers nach `zeit` Sekunden. Alle paar Sekunden hellt die
 * Landschaft einmal sanft auf, nie flackernd, und bei reduzierter Bewegung gar nicht.
 */
export function wetterleuchten(zeit: number, ruhig: boolean): number {
  if (ruhig || zeit < ALLE) return 0
  const t = zeit % ALLE
  return HELL * (t < AUF ? t / AUF : Math.max(0, 1 - (t - AUF) / AB))
}
