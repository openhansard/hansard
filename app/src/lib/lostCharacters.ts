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

function splitEdgesBesideMarks(
  segment: LostCharacterSegment,
  isAfterMark: boolean,
  isBeforeMark: boolean
): LostCharacterSegment[] {
  if (segment.isMarked || segment.isLost) return [segment]
  const first = (isAfterMark && segment.text.match(/^\S/u)?.[0]) || ''
  const rest = segment.text.slice(first.length)
  const last = (isBeforeMark && rest.match(/\S$/u)?.[0]) || ''
  return [first, rest.slice(0, rest.length - last.length), last]
    .filter((text) => text !== '')
    .map((text) => ({ ...segment, text }))
}

// A highlighted phrase that holds a space is left out, because it can be wider than the screen.
function isUnbrokenBetween(
  before: LostCharacterSegment,
  after: LostCharacterSegment
): boolean {
  return (
    (before.isLost || after.isLost) &&
    ![before, after].some(
      (segment) => segment.isMarked && /\s/.test(segment.text)
    ) &&
    !/\s$/.test(before.text) &&
    !/^\s/.test(after.text)
  )
}

// A line can break on either side of a mark's button, which would split "17(r)%" or "entrep�t". Each run of more than one segment holds a mark with the character or highlight that touches it, and has to stay on one line. A run takes no more than that, because Chinese text has no spaces to end it.
export function groupByUnbrokenRun(
  segments: LostCharacterSegment[]
): LostCharacterSegment[][] {
  const runs: LostCharacterSegment[][] = []
  const pieces = segments.flatMap((segment, index) =>
    splitEdgesBesideMarks(
      segment,
      segments[index - 1]?.isLost ?? false,
      segments[index + 1]?.isLost ?? false
    )
  )
  let previousPiece: LostCharacterSegment | undefined
  for (const piece of pieces) {
    if (previousPiece && isUnbrokenBetween(previousPiece, piece)) {
      runs[runs.length - 1].push(piece)
    } else {
      runs.push([piece])
    }
    previousPiece = piece
  }
  return runs
}
