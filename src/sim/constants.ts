// Alle Zahlen aus docs/spec.md §3 und §4. Längen in px, Zeiten in Ticks, Geschwindigkeiten in px/s.
import type { Faehigkeit, WorldId } from '../shared/types'

export const HZ = 60
export const DT = 1 / HZ
export const TICK_MS = 1000 / HZ

export const TILE = 48
export const ROWS = 11
export const VIEW_HEIGHT = 540
export const VIEW_MIN_WIDTH = 960
export const VIEW_MAX_WIDTH = 1200

export const GRAVITY = 2400
export const MAX_FALL = 900

export const JUMP_VY = -860
export const JUMP_CUT_VY = -350
/** Mindesthöhe eines Sprungs: vorher wird nicht gekappt. */
export const JUMP_MIN_HEIGHT = 48

export const SPIN_VY = -420
export const SPIN_TICKS = 27
export const SPIN_GRAVITY = 0.6

export const COYOTE_TICKS = 6
export const BUFFER_TICKS = 6

export const BOUNCE_ENEMY_VY = -620
export const BOUNCE_SOFA_VY = -1050

export const INVULNERABLE_TICKS = 90
export const MAX_HEARTS = 3
export const HUG_TICKS = 60

export const SIZE = {
  ronja: [60, 44],
  waschmaschine: [56, 64],
  tumbler: [56, 56],
  geschirrspueler: [56, 60],
  backofen: [60, 64],
  knochen: [28, 28],
  kissen: [40, 32],
  checkpoint: [48, 96],
  ziel: [144, 96],
  sofa: [120, 48],
  plattform: [144, 24],
  wind: [144, 288],
  schneeball: [96, 96],
  schlitten: [120, 36],
  leine: [192, 72],
  seerose: [192, 24],
  schwarm: [96, 96],
  ast: [144, 24],
  sprenger: [96, 240],
} as const

export const WASCHMASCHINE_TAKT = 90
export const WASCHMASCHINE_HUEPFT = 48 // px hoch, 30 Ticks Flug
export const WASCHMASCHINE_FLUG = 30

export const TUMBLER_VX = -80
export const TUMBLER_WECKT = 672

export const KLAPPE_OFFEN = 60
export const KLAPPE_ZU = 60
export const KLAPPE_LAENGE = 48

export const OFEN_REICHWEITE = 96
export const OFEN_AN = 45
export const OFEN_AUS = 75
/** Die letzten Ticks der Ruhezeit glüht der Ofen. */
export const OFEN_WARNUNG = 20

export const PLATTFORM_WEG = 96
export const PLATTFORM_TAKT = 180

export const SEGEL_FALL = 110
export const SEGEL_TICKS = 50
export const WIND_STEIGT = -300
export const WIND_KRAFT = 1800

export const STROM_VOR = 1.4
export const STROM_ZURUECK = 0.7

export const WAND_FALL = 140
export const WAND_VY = -760
export const WAND_NACHSICHT = 6
/** Bis so hoch über den Füssen hüpft sie gerade hinauf, statt sich abzustossen. */
export const WAND_STUFE = 2 * TILE
/** So oft wirft dieselbe Stelle Ronja höchstens nach links zurück, mit der Rettungsblase seltener. */
export const WAND_WUERFE = 5
export const WAND_WUERFE_BLASE = 3

export const SCHNEEBALL_ABSTAND = 240
export const SCHNEEBALL_TEMPO = 0.97
export const SCHNEEBALL_WEG = 28 * TILE
/** So viele px je Tick steigt oder sinkt er an Stufen. */
export const SCHNEEBALL_STEIGT = 15

// --- Heimweg, docs/spec.md §14 ---
/** Auf dem Schlitten ist Ronja so viel schneller und rammt Geräte weg. */
export const SCHLITTEN_TEMPO = 1.3
export const SCHLITTEN_WEG = 30 * TILE
/** So lange gibt die Wäscheleine nach; ein Tipp in den letzten LEINE_TIPP Ticks trägt hoch hinaus. */
export const LEINE_TICKS = 22
export const LEINE_TIPP = 16
export const LEINE_VY = -860
export const LEINE_HOCH_VY = -1120
/** px je Tick, die eine Seerose unter Ronja sinkt und danach wieder steigt */
export const SEEROSE_SINKT = 0.9
export const SEEROSE_STEIGT = 0.6
export const SEEROSE_TIEF = 72
/** So lange tragen die Äste, nachdem Ronja einen Schwarm Glühwürmchen berührt hat. */
export const LEUCHTEN_TICKS = 300
/** Der Rasensprenger wartet auf Ronja: so viele px vor ihr gluckst er, dann läuft der Strahl, bis sie vorbei ist. */
export const SPRENGER_WARNT = 340
export const SPRENGER_AN = 220
export const SPRENGER_VY = -620
export const SPRENGER_KRAFT = 9000

/** Beim so vielten Herzverlust im selben Abschnitt kommt die Rettungsblase. */
export const BLASE_AB = 3
export const RETTUNG_VY = -1250
/** Unter einer niedrigen Decke federt die Blase oft; gemeldet wird höchstens so selten. */
export const RETTUNG_MELDET = 20

/** Auf Eis gibt es keine Nachsicht nach der Kante. */
export const COYOTE_EIS = 0

/** Vorgaben je Level aus docs/spec.md §5. */
export const LEVEL_VORGABEN: readonly {
  world: WorldId
  speed: number
  width: number
  checkpoints: number
  kann: readonly Faehigkeit[]
  /** Albtraum, siehe docs/spec.md §15 */
  hart?: boolean
}[] = [
  { world: 'haus', speed: 240, width: 200, checkpoints: 2, kann: [] },
  { world: 'garten', speed: 260, width: 330, checkpoints: 3, kann: ['segeln'] },
  { world: 'wald', speed: 285, width: 430, checkpoints: 4, kann: ['segeln'] },
  { world: 'bach', speed: 310, width: 540, checkpoints: 5, kann: ['segeln'] },
  { world: 'dorf', speed: 335, width: 660, checkpoints: 6, kann: ['segeln', 'wandsprung'] },
  { world: 'berge', speed: 360, width: 820, checkpoints: 7, kann: ['segeln', 'wandsprung'] },
  { world: 'berge_abend', speed: 310, width: 666, checkpoints: 5, kann: ['segeln', 'wandsprung'] },
  { world: 'dorf_nacht', speed: 320, width: 647, checkpoints: 5, kann: ['segeln', 'wandsprung'] },
  { world: 'bach_gewitter', speed: 330, width: 720, checkpoints: 6, kann: ['segeln', 'wandsprung'] },
  { world: 'wald_nacht', speed: 345, width: 731, checkpoints: 6, kann: ['segeln', 'wandsprung'] },
  { world: 'garten_morgen', speed: 365, width: 963, checkpoints: 8, kann: ['segeln', 'wandsprung'] },
  { world: 'haus_morgen', speed: 365, width: 716, checkpoints: 6, kann: ['segeln', 'wandsprung'] },
  { world: 'wald_blut', speed: 380, width: 462, checkpoints: 2, kann: ['segeln', 'wandsprung'], hart: true },
  { world: 'dorf_blut', speed: 390, width: 438, checkpoints: 2, kann: ['segeln', 'wandsprung'], hart: true },
  { world: 'haus_blut', speed: 405, width: 470, checkpoints: 2, kann: ['segeln', 'wandsprung'], hart: true },
]
