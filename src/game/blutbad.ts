// Der Albtraum (docs/spec.md §15): Blut spritzt und bleibt liegen, Körperteile fliegen und bleiben ebenfalls liegen.
import type Phaser from 'phaser'
import { ROWS, TILE } from '../sim/constants'
import { fest, kachel } from '../sim/entities'
import type { LevelDef } from '../shared/types'
import { GLIEDER } from './bedarf'
import { EBENE, type Effekte } from './effekte'
import { zeigeBild, type Bildfolge, type Kunst } from './kunst'
import { F, FX } from './zeichen'

export const BLUTFARBEN = [0xc4101c, 0x8f0a14, 0xe02a30]
const FALL = 1500
/** So viele Stücke und Lachen liegen höchstens herum; dann verschwindet das älteste. */
const MAX_STUECKE = 36
const MAX_LACHEN = 28
/** Mitte der Lache in ihrem Bild, als Anteil der Höhe */
const LACHE_MITTE = 0.65
/** So hoch über der Standlinie liegt die Mitte eines Stücks im Bild, siehe teil() in grafik/albtraum.py. */
const MITTE = 20

interface Stueck {
  bild: Phaser.GameObjects.Image
  vx: number
  vy: number
  dreh: number
  fliegt: boolean
}

const zufall = (a: number, b: number) => a + Math.random() * (b - a)

export class Blutbad {
  private readonly stuecke: Stueck[]
  private readonly lachen: Phaser.GameObjects.Image[]
  private stueckNr = 0
  private lacheNr = 0

  constructor(
    szene: Phaser.Scene,
    private readonly level: LevelDef,
    private readonly kunst: Kunst,
    private readonly fx: Effekte,
  ) {
    const bild = (tiefe: number) => szene.add.image(0, 0, FX).setVisible(false).setDepth(tiefe)
    this.stuecke = Array.from({ length: MAX_STUECKE }, () => ({
      bild: bild(EBENE.objekt + 0.5),
      vx: 0,
      vy: 0,
      dreh: 0,
      fliegt: false,
    }))
    this.lachen = Array.from({ length: MAX_LACHEN }, () => bild(EBENE.schatten + 0.1))
  }

  /** Oberkante des Bodens unter diesem Punkt, null über einem Abgrund oder Wasser. */
  private boden(x: number, y: number): number | null {
    const c = Math.floor(x / TILE)
    for (let r = Math.max(0, Math.floor(y / TILE)); r < ROWS; r++) {
      const k = kachel(this.level, r, c)
      if (k === 'wasser') return null
      if (fest(k) || k === 'einweg') return r * TILE
    }
    return null
  }

  spritze(x: number, y: number, n: number, wucht = 1): void {
    this.fx.streue(F.tropfen, n, x, y, {
      weite: 3.6,
      tempo: 430 * wucht,
      g: 1200,
      dauer: 0.9,
      gross: 0.42,
      ende: 0.15,
      um: 16,
      farben: BLUTFARBEN,
    })
    this.fx.streue(F.staub, Math.ceil(n / 4), x, y, {
      tempo: 130 * wucht,
      dauer: 0.35,
      gross: 0.55,
      farben: BLUTFARBEN,
    })
  }

  lache(x: number, y: number, gross = 1): void {
    const boden = this.boden(x, y - 4)
    if (boden === null) return
    const b = this.lachen[this.lacheNr++ % MAX_LACHEN]!
    zeigeBild(b, this.kunst.sprite('stueck_lache'), 0)
    // Der Ursprung liegt in der Mitte der Lache, so liegt sie flach auf der Bodenkante.
    b.setOrigin(0.5, LACHE_MITTE)
      .setPosition(x, boden + 4)
      .setScale(0.5 * gross * zufall(0.8, 1.1), 0.42)
      .setFlipX(Math.random() < 0.5)
      .setVisible(true)
  }

  /** Ein Kadaver bleibt liegen. */
  liege(f: Bildfolge, x: number, y: number): void {
    const boden = this.boden(x, y - 4)
    if (boden === null) return
    const s = this.stuecke[this.stueckNr++ % MAX_STUECKE]!
    s.fliegt = false
    zeigeBild(s.bild, f, 0)
    s.bild.setPosition(x, boden).setRotation(0).setScale(0.5).setVisible(true)
  }

  /** Reisst etwas in Stücke: n Teile fliegen, Blut spritzt, eine Lache bleibt. */
  zerfetze(x: number, y: number, n: number, wucht = 1): void {
    this.spritze(x, y, 10 + n * 3, wucht)
    this.lache(x, y, 0.7 + n * 0.06)
    const erstes = this.stueckNr
    for (let i = 0; i < n; i++) {
      const s = this.stuecke[this.stueckNr++ % MAX_STUECKE]!
      zeigeBild(s.bild, this.kunst.sprite(`stueck_${GLIEDER[(erstes + i) % GLIEDER.length]!}`), 0)
      s.bild
        .setOrigin(0.5, 1 - (2 * MITTE + 16) / s.bild.frame.realHeight)
        .setPosition(x + zufall(-14, 14), y + zufall(-14, 14))
        .setScale(zufall(0.45, 0.62))
        .setRotation(zufall(-3, 3))
        .setVisible(true)
      s.vx = zufall(-260, 380) * wucht
      s.vy = zufall(-760, -260) * wucht
      s.dreh = zufall(-11, 11)
      s.fliegt = true
    }
  }

  bewege(dt: number): void {
    for (const s of this.stuecke) {
      if (!s.fliegt) continue
      const b = s.bild
      s.vy += FALL * dt
      const vorher = b.y
      b.x += s.vx * dt
      b.y += s.vy * dt
      b.rotation += s.dreh * dt
      const boden = s.vy > 0 ? this.boden(b.x, vorher) : null
      if (boden !== null && b.y >= boden - 7) {
        b.y = boden - 7
        if (s.vy > 320) {
          // Ein matschiger Hüpfer, dann bleibt es liegen.
          s.vy *= -0.28
          s.vx *= 0.45
          s.dreh *= 0.4
          this.fx.streue(F.tropfen, 2, b.x, boden - 4, {
            weite: 2.4,
            tempo: 150,
            g: 700,
            dauer: 0.4,
            gross: 0.22,
            farben: BLUTFARBEN,
          })
        } else s.fliegt = false
      } else if (b.y > (ROWS + 6) * TILE) {
        s.fliegt = false
        b.setVisible(false)
      }
    }
  }
}
