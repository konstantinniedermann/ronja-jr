import type { LevelDef, LevelId } from '../shared/types'
import { level0 } from './level0'
import { level1 } from './level1'
import { level2 } from './level2'
import { level3 } from './level3'
import { level4 } from './level4'
import { level5 } from './level5'
import { level6 } from './level6'
import { level7 } from './level7'
import { level8 } from './level8'
import { level9 } from './level9'
import { level10 } from './level10'
import { level11 } from './level11'
import { level12 } from './level12'
import { level13 } from './level13'
import { level14 } from './level14'

export const LEVELS: Record<LevelId, LevelDef> = {
  0: level0,
  1: level1,
  2: level2,
  3: level3,
  4: level4,
  5: level5,
  6: level6,
  7: level7,
  8: level8,
  9: level9,
  10: level10,
  11: level11,
  12: level12,
  13: level13,
  14: level14,
}
export { parseLevel } from './parser'
