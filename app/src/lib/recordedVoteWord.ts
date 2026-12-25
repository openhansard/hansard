import type { MarkedTranscriptPart } from '@/lib/attachedFiles'
import type { TranscriptSegment } from '@/lib/transcript'

// NOTE: "division" alone can be an electoral, police or government division, so only phrases that are always about a vote are listed
const VOTE_PHRASE_PATTERN = new RegExp(
  [
    '(?<=\\b(?:claim(?:s|ed|ing)?|call(?:s|ed|ing)? for|ask(?:s|ed|ing)? for|take(?:n)?|taking) a )division\\b',
    '(?<=\\b(?:proceed(?:s|ed|ing)? with|result of) the )division\\b',
    '(?<=\\bsupport(?:s|ing)? (?:a|the) )division(?=,? (?:please )?(?:rise|stand)\\b)',
    '\\bdivision(?= bells?\\b)',
    '(?<=\\b(?:a|the) )division(?= (?:will(?: now)? be|is|was) taken\\b(?! over))',
    '^division(?=[.!]$|, (?:sir|mr speaker|mr chairman)[.!]?$| taken:)',
  ].join('|'),
  'gi'
)
// "a Division III officer" and "a division of labour" are not votes
const OTHER_DIVISION_PATTERN =
  /^\s+(?:(?:[Oo]f|[Bb]etween|[Aa]mong|[Oo]fficers?|[Ss]tatus)\b|[IVX]+\b|[A-F]\b|\d)/

export function findRecordedVoteWord(text: string): [number, number] | null {
  for (const match of text.matchAll(VOTE_PHRASE_PATTERN)) {
    const end = match.index + match[0].length
    if (!OTHER_DIVISION_PATTERN.test(text.slice(end))) {
      return [match.index, end]
    }
  }
  return null
}

export interface RecordedVoteWordParts {
  parts: MarkedTranscriptPart[]
  wordSegment?: TranscriptSegment
  // What follows the word with no space, such as a full stop, which must not wrap onto the next line
  tailSegment?: TranscriptSegment
}

// Cuts the paragraph's first voting use of "division" into its own segment. A word inside a link stays as it is, because a tap there follows the link.
export function splitAtRecordedVoteWord(
  parts: MarkedTranscriptPart[]
): RecordedVoteWordParts {
  const range = findRecordedVoteWord(
    parts
      .flatMap((part) => part.segments)
      .map((segment) => segment.text)
      .join('')
  )
  if (range === null) return { parts }
  const [start, end] = range
  let segmentStart = 0
  for (const [partIndex, part] of parts.entries()) {
    for (const [segmentIndex, segment] of part.segments.entries()) {
      const wordStart = start - segmentStart
      const wordEnd = end - segmentStart
      segmentStart += segment.text.length
      if (wordStart < 0 || wordEnd > segment.text.length) continue
      if (part.reportSlug !== null) return { parts }
      const after = segment.text.slice(wordEnd)
      const tailLength = after.length - after.replace(/^\S+/, '').length
      const wordSegment = {
        ...segment,
        text: segment.text.slice(wordStart, wordEnd),
      }
      const tailSegment = { ...segment, text: after.slice(0, tailLength) }
      const pieces = [
        { ...segment, text: segment.text.slice(0, wordStart) },
        wordSegment,
        tailSegment,
        { ...segment, text: after.slice(tailLength) },
      ].filter((piece) => piece.text !== '')
      const segments = [...part.segments]
      segments.splice(segmentIndex, 1, ...pieces)
      const splitParts = [...parts]
      splitParts[partIndex] = { ...part, segments }
      return {
        parts: splitParts,
        wordSegment,
        tailSegment: tailLength > 0 ? tailSegment : undefined,
      }
    }
  }
  return { parts }
}
