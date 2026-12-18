import {
  LOST_CHARACTER_CONTEXT_LENGTH,
  LOST_CHARACTER_MARK,
  LOST_CHARACTER_REVERTED_NOTE_LEAD,
  LOST_CHARACTER_REVERTED_NOTE_TAIL,
  LOST_CHARACTER_SITTING_NOTE_LEAD,
  LOST_CHARACTER_SITTING_NOTE_TAIL,
} from '@/constants/lostCharacterNotes/constants'
import { LostCharacterNoteSource } from '@/constants/lostCharacterNotes/enums'
import type { LostCharacterReading } from '@/types/reports/interfaces'

// A letter is quoted to set it apart from the sentence. The quote mark, the pound sign and the fractions show as they are.
function formatReading(reading: string): string {
  return /^\p{L}$/u.test(reading) ? `"${reading}"` : reading
}

function buildLostCharacterNote(
  entry: LostCharacterReading
): string | undefined {
  const reading = formatReading(entry.reading)
  switch (entry.source) {
    case LostCharacterNoteSource.REVERTED_READING:
      return `${LOST_CHARACTER_REVERTED_NOTE_LEAD} ${reading} ${LOST_CHARACTER_REVERTED_NOTE_TAIL}`
    case LostCharacterNoteSource.SITTING_COPY:
      return `${LOST_CHARACTER_SITTING_NOTE_LEAD} ${reading} ${LOST_CHARACTER_SITTING_NOTE_TAIL}`
    default:
      return undefined
  }
}

// A mark is found again by the characters on each side of it in the stored text, because speech ids can change when a report is read in again. If Parliament revises the text near a mark, nothing matches and the mark keeps the plain note.
export function buildLostCharacterNotes(
  transcript: string,
  readings: LostCharacterReading[] | undefined
): (string | undefined)[] {
  const notes: (string | undefined)[] = []
  let index = transcript.indexOf(LOST_CHARACTER_MARK)
  while (index !== -1) {
    const before = transcript.slice(
      Math.max(0, index - LOST_CHARACTER_CONTEXT_LENGTH),
      index
    )
    const after = transcript.slice(
      index + LOST_CHARACTER_MARK.length,
      index + LOST_CHARACTER_MARK.length + LOST_CHARACTER_CONTEXT_LENGTH
    )
    const reading = readings?.find(
      (candidate) => candidate.before === before && candidate.after === after
    )
    notes.push(
      reading === undefined ? undefined : buildLostCharacterNote(reading)
    )
    index = transcript.indexOf(
      LOST_CHARACTER_MARK,
      index + LOST_CHARACTER_MARK.length
    )
  }
  return notes
}

function countLostCharacters(text: string): number {
  return text.split(LOST_CHARACTER_MARK).length - 1
}

// If the segments hold a different number of marks than the stored text did, no note is matched to a mark, so a mismatch shows the current note.
export function splitLostCharacterNotesBySegment(
  segmentTexts: string[],
  notes: (string | undefined)[]
): (string | undefined)[][] {
  const markCounts = segmentTexts.map(countLostCharacters)
  const isAligned =
    markCounts.reduce((total, count) => total + count, 0) === notes.length
  let markIndex = 0
  return markCounts.map((count) => {
    const segmentNotes = isAligned
      ? notes.slice(markIndex, markIndex + count)
      : []
    markIndex += count
    return segmentNotes
  })
}

export function buildLostCharacterNotesBySegment(
  transcript: string,
  readings: LostCharacterReading[] | undefined,
  segmentTexts: string[]
): (string | undefined)[][] {
  return splitLostCharacterNotesBySegment(
    segmentTexts,
    buildLostCharacterNotes(transcript, readings)
  )
}
