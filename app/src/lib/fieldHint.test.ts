import { isFieldHintOpenAfterClick } from '@/lib/fieldHint'
import { describe, expect, it } from 'vitest'

describe('isFieldHintOpenAfterClick', () => {
  it.each(['touch', 'pen'])(
    'closes an open hint on a %s press and opens a closed one',
    (pointerType) => {
      expect(isFieldHintOpenAfterClick(pointerType, true)).toBe(false)
      expect(isFieldHintOpenAfterClick(pointerType, false)).toBe(true)
    }
  )

  it.each(['mouse', undefined])(
    'leaves the hint open on a %s click',
    (pointerType) => {
      expect(isFieldHintOpenAfterClick(pointerType, true)).toBe(true)
      expect(isFieldHintOpenAfterClick(pointerType, false)).toBe(true)
    }
  )
})
