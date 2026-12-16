import { LOST_CHARACTER } from '@/constants/reports/constants'
import type { HighlightSegment } from '@/lib/highlight'

// Parliament's copy prints "�" for a character it lost. "(r)", "«", "ª" and "¬" directly after a digit stand for a lost one too. "(c)", "(R)" and "º" there are clause letters and degrees.
const LOST_CHARACTER_PATTERN = new RegExp(
  `${LOST_CHARACTER}|(?<=\\d)(?:\\(r\\)|«|ª|¬)`,
  'g'
)

export interface LostCharacterSegment extends HighlightSegment {
  isLost: boolean
}

// The marks are found in the joined text, because a highlight can leave the digit at the end of one segment and its mark at the start of the next. A highlighted segment stays whole.
export function splitByLostCharacters(
  segments: HighlightSegment[]
): LostCharacterSegment[] {
  const text = segments.map((segment) => segment.text).join('')
  const lostMatches = [...text.matchAll(LOST_CHARACTER_PATTERN)]
  let segmentStart = 0
  return segments.flatMap(({ text: segmentText, isMarked }) => {
    const start = segmentStart
    const end = start + segmentText.length
    segmentStart = end
    if (isMarked) return [{ text: segmentText, isMarked, isLost: false }]
    const parts: LostCharacterSegment[] = []
    let partStart = start
    for (const match of lostMatches) {
      const matchEnd = match.index + match[0].length
      if (match.index < start || matchEnd > end) continue
      parts.push(
        { text: text.slice(partStart, match.index), isMarked, isLost: false },
        { text: match[0], isMarked, isLost: true }
      )
      partStart = matchEnd
    }
    parts.push({ text: text.slice(partStart, end), isMarked, isLost: false })
    return parts.filter((part) => part.text !== '')
  })
}
