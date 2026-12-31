// Welche Bilddateien ein Level braucht. Das Manifest darf unvollständig sein.
import {
  DECKEN_LEVEL,
  GAST,
  istAlbtraum,
  ortVon,
  type DogAtlas,
  type EntityKind,
  type LevelDef,
  type SpriteDef,
  type UiArt,
  type WorldArt,
  type WorldId,
} from '../shared/types'

export interface ManifestTeil {
  ronja?: DogAtlas
  ronjaWeste?: DogAtlas
  sprites?: Record<string, SpriteDef>
  worlds?: Partial<Record<WorldId, Partial<WorldArt>>>
  ui?: Partial<Record<UiArt, string>>
}

/** Bilder je Objekt über den Grundnamen hinaus. */
const ZUSATZ: Partial<Record<EntityKind, readonly string[]>> = {
  waschmaschine: ['_ko'],
  tumbler: ['_ko'],
  geschirrspueler: ['_ko', '_aktiv'],
  backofen: ['_ko', '_warnung', '_aktiv'],
  checkpoint: ['_umarmt'],
  ziel: ['_umarmt'],
  schneeball: ['_ko'],
  ast: ['_dunkel'],
  sprenger: ['_aktiv'],
}
export const HUD_BILDER = [
  'herz',
  'herz_leer',
  'knochen',
  'kissen',
  'kissen_leer',
  'pause',
] as const satisfies readonly UiArt[]

/** Was im Albtraum fliegt und liegen bleibt, siehe blutbad.ts */
export const GLIEDER = ['bein', 'rippen', 'darm', 'ohr', 'brocken', 'auge'] as const

/**
 * `<name>_<welt>` geht vor, wenn es das gibt, im Albtraum dann `<name>_blut`, zuletzt `<name>_<ort>`: Auf dem Heimweg
 * gelten Winterkleider und Möbel des Orts.
 */
export function variante(sprites: ManifestTeil['sprites'], name: string, welt: WorldId): string {
  const blut = welt.endsWith('_blut') ? [`${name}_blut`] : []
  return [`${name}_${welt}`, ...blut, `${name}_${ortVon(welt)}`].find((n) => sprites?.[n]) ?? name
}

/** Alle Figuren und Dinge, die in diesem Level vorkommen. */
export function spriteNamen(level: LevelDef): string[] {
  const namen = new Set<string>([`hund_${GAST[level.id]}`])
  if (level.lehrer) namen.add(`hund_${level.lehrer.name}`)
  for (const e of level.entities) {
    // Den Aufwind zeichnet aufwind.ts selbst.
    if (e.kind === 'wind') continue
    namen.add(e.kind)
    for (const z of ZUSATZ[e.kind] ?? []) namen.add(e.kind + z)
  }
  if (level.id === DECKEN_LEVEL) namen.add('decke')
  if (istAlbtraum(level.id))
    for (const n of ['checkpoint_tot', 'ziel_tot', 'stueck_lache', ...GLIEDER.map((g) => `stueck_${g}`)])
      namen.add(n)
  return [...namen]
}

export const hundAtlas = (m: ManifestTeil, welt: WorldId): DogAtlas | undefined =>
  ortVon(welt) === 'bach' ? (m.ronjaWeste ?? m.ronja) : m.ronja

export function bedarf(m: ManifestTeil, level: LevelDef): { atlanten: string[]; bilder: string[] } {
  const welt = m.worlds?.[level.world]
  const atlanten = new Set(hundAtlas(m, level.world)?.atlas ?? [])
  const namen = spriteNamen(level).map((n) => variante(m.sprites, n, level.world))
  for (const n of [...namen, ...(welt?.deko ?? [])]) {
    const s = m.sprites?.[n]
    if (s) atlanten.add(s.atlas)
  }
  const bilder = new Set<string>([
    ...(welt?.layers ?? []),
    ...(welt?.mitte ?? []),
    ...Object.values(welt?.tiles ?? {}),
    ...(welt?.abgrund ? [welt.abgrund] : []),
    ...(welt?.senke ? [welt.senke] : []),
  ])
  for (const u of HUD_BILDER) {
    const datei = m.ui?.[u]
    if (datei) bilder.add(datei)
  }
  return { atlanten: [...atlanten], bilder: [...bilder] }
}
