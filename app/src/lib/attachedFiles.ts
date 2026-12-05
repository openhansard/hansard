import type { SpeechData } from '@/api/reports/getReport'
import type {
  AttachedFileData,
  AttachedFilePointerData,
} from '@/api/reports/getReportAttachedFiles'
import type { SittingAttachedFileData } from '@/api/sittings/getSittingAttachedFiles'
import {
  ATTACHED_FILE_FAILED_CHECK_NOTE_TEXT,
  ATTACHED_FILES_FIRST_SITTING,
} from '@/constants/constants'
import { formatSittingDate } from '@/lib/format'
import type { TranscriptLinkRange, TranscriptPart } from '@/lib/reportLinks'
import { buildSpeechText, splitTranscriptByLinks } from '@/lib/reportLinks'
import type { TranscriptSegment } from '@/lib/transcript'

export interface AttachedFileLine {
  url: string
  printedTitle: string
  fileName: string | null
  failedCheckNoteText: string | null
}

export interface AttachedFileNote {
  number: number
  url: string
  printedTitle: string
  fileName: string | null
  failedCheckNoteText: string | null
  hasMarker: boolean
  refLetters: string[]
}

export interface AttachedFileNoteMarker {
  number: number
  refLetter: string
}

export interface TranscriptNoteMarker extends AttachedFileNoteMarker {
  position: number
}

export interface ReportAttachedFileNotes {
  notes: AttachedFileNote[]
  markersByOrdinal: Map<number, TranscriptNoteMarker[]>
}

export interface SittingAttachedFileNotes {
  notes: AttachedFileNote[]
  markersByReportSlug: Map<string, AttachedFileNoteMarker[]>
}

export interface MarkedTranscriptPart extends TranscriptPart {
  noteMarkers: TranscriptNoteMarker[]
}

interface AttachedFileSource {
  url: string
  printed_title: string
  file_name: string
  failed_check_date: string | null
}

interface AttachedFileNoteSource extends AttachedFileSource {
  markerCount: number
}

interface ListedPointer extends AttachedFilePointerData {
  url: string
  file: AttachedFileData
}

interface PlacedPointer {
  url: string
  speechOrdinal: number
  speechIndex: number
  position: number
  pointerOrdinal: number
}

interface NormalizedText {
  text: string
  textIndexes: number[]
}

const ZERO_WIDTH_SPACE = '​'
const NO_BREAK_SPACE = ' '
const SPACE = ' '
const BOLD_MARKER_CHARACTER = '*'
const ITALIC_MARKER = '_'
const WHITESPACE = /\s/
const FIRST_REF_LETTER_CODE = 'a'.charCodeAt(0)

export function canListAttachedFiles(sittingDate: string): boolean {
  return sittingDate >= ATTACHED_FILES_FIRST_SITTING
}

export function buildAttachedFileFailedCheckNote(
  failedCheckDate: string
): string {
  return `${ATTACHED_FILE_FAILED_CHECK_NOTE_TEXT} ${formatSittingDate(failedCheckDate)}.`
}

export function getAttachedFileNoteId(noteNumber: number): string {
  return `attached-file-note-${noteNumber}`
}

function getRefLetters(markerCount: number): string[] {
  if (markerCount < 2) return []
  return Array.from({ length: markerCount }, (_, index) =>
    String.fromCharCode(FIRST_REF_LETTER_CODE + index)
  )
}

function isListedPointer(
  pointer: AttachedFilePointerData
): pointer is ListedPointer {
  return pointer.file !== null && pointer.url !== null
}

// Files that share a printed title, such as one member's vernacular speech in
// two parts, are told apart only by the file name Parliament gives them.
function buildAttachedFileNotes(
  sources: AttachedFileNoteSource[]
): AttachedFileNote[] {
  const titleCounts = new Map<string, number>()
  for (const source of sources) {
    titleCounts.set(
      source.printed_title,
      (titleCounts.get(source.printed_title) ?? 0) + 1
    )
  }
  return sources.map((source, index) => ({
    number: index + 1,
    url: source.url,
    printedTitle: source.printed_title,
    fileName:
      (titleCounts.get(source.printed_title) ?? 0) > 1
        ? source.file_name
        : null,
    failedCheckNoteText:
      source.failed_check_date === null
        ? null
        : buildAttachedFileFailedCheckNote(source.failed_check_date),
    hasMarker: source.markerCount > 0,
    refLetters: getRefLetters(source.markerCount),
  }))
}

// NOTE: the scraper ties a pointer to the n-th occurrence of its words in text
// normalised by services/attached_file.py's _normalize_text, so the page counts
// occurrences in text normalised the same way.
function normalizeAttachedFileText(text: string): NormalizedText {
  const characters: { character: string; index: number }[] = []
  for (let index = 0; index < text.length; index++) {
    const character = text[index]
    if (character === ZERO_WIDTH_SPACE) continue
    characters.push({
      character: character === NO_BREAK_SPACE ? SPACE : character,
      index,
    })
  }
  let normalizedText = ''
  const textIndexes: number[] = []
  let position = 0
  while (position < characters.length) {
    const { character, index } = characters[position]
    if (
      character === BOLD_MARKER_CHARACTER &&
      characters[position + 1]?.character === BOLD_MARKER_CHARACTER
    ) {
      position += 2
      continue
    }
    position += 1
    if (character === ITALIC_MARKER) continue
    if (WHITESPACE.test(character)) {
      if (normalizedText === '' || normalizedText.endsWith(SPACE)) continue
      normalizedText += SPACE
      textIndexes.push(index)
      continue
    }
    normalizedText += character
    textIndexes.push(index)
  }
  if (normalizedText.endsWith(SPACE)) {
    normalizedText = normalizedText.slice(0, -1)
    textIndexes.pop()
  }
  return { text: normalizedText, textIndexes }
}

function findOccurrenceStarts(text: string, words: string): number[] {
  if (words === '') return []
  const starts: number[] = []
  let start = text.indexOf(words)
  while (start !== -1) {
    starts.push(start)
    start = text.indexOf(words, start + words.length)
  }
  return starts
}

// NOTE: when a paragraph holds as many occurrences of the words as pointers
// tied to it, the pointers take them in order. When it holds more, the stored
// tie names the paragraph but not the occurrence, so the marker goes at the
// paragraph's end.
function placeParagraphPointers(
  speech: SpeechData,
  speechIndex: number,
  paragraphPointers: AttachedFilePointerData[]
): PlacedPointer[] {
  const speechText = buildSpeechText(speech)
  const normalizedSpeechText = normalizeAttachedFileText(speechText)
  const wordsToPointers = new Map<string, AttachedFilePointerData[]>()
  for (const pointer of paragraphPointers) {
    const words = normalizeAttachedFileText(pointer.printed_text).text
    wordsToPointers.set(words, [...(wordsToPointers.get(words) ?? []), pointer])
  }
  const placedPointers: PlacedPointer[] = []
  for (const [words, wordsPointers] of wordsToPointers) {
    const starts = findOccurrenceStarts(normalizedSpeechText.text, words)
    wordsPointers.forEach((pointer, index) => {
      if (!isListedPointer(pointer)) return
      placedPointers.push({
        url: pointer.url,
        speechOrdinal: speech.ordinal,
        speechIndex,
        position:
          starts.length === wordsPointers.length
            ? normalizedSpeechText.textIndexes[
                starts[index] + words.length - 1
              ] + 1
            : speechText.length,
        pointerOrdinal: pointer.ordinal,
      })
    })
  }
  return placedPointers
}

function placeReportPointers(
  pointers: AttachedFilePointerData[],
  speeches: SpeechData[]
): PlacedPointer[] {
  const speechOrdinalToPointers = new Map<number, AttachedFilePointerData[]>()
  for (const pointer of pointers) {
    if (pointer.speech_ordinal === null) continue
    speechOrdinalToPointers.set(pointer.speech_ordinal, [
      ...(speechOrdinalToPointers.get(pointer.speech_ordinal) ?? []),
      pointer,
    ])
  }
  return speeches
    .flatMap((speech, speechIndex) =>
      placeParagraphPointers(
        speech,
        speechIndex,
        speechOrdinalToPointers.get(speech.ordinal) ?? []
      )
    )
    .sort(
      (a, b) =>
        a.speechIndex - b.speechIndex ||
        a.position - b.position ||
        a.pointerOrdinal - b.pointerOrdinal
    )
}

export function buildReportAttachedFileNotes(
  pointers: AttachedFilePointerData[],
  speeches: SpeechData[],
  sittingDate: string
): ReportAttachedFileNotes {
  const markersByOrdinal = new Map<number, TranscriptNoteMarker[]>()
  if (!canListAttachedFiles(sittingDate)) {
    return { notes: [], markersByOrdinal }
  }
  const placedPointers = placeReportPointers(pointers, speeches)
  const markedUrls = [
    ...new Set(placedPointers.map((placedPointer) => placedPointer.url)),
  ]
  const urlToSource = new Map<string, AttachedFileNoteSource>()
  for (const pointer of pointers) {
    if (!isListedPointer(pointer) || urlToSource.has(pointer.url)) continue
    urlToSource.set(pointer.url, {
      url: pointer.url,
      printed_title: pointer.file.printed_title,
      file_name: pointer.file.file_name,
      failed_check_date: pointer.failed_check_date,
      markerCount: placedPointers.filter(
        (placedPointer) => placedPointer.url === pointer.url
      ).length,
    })
  }

  function getNoteRank(source: AttachedFileNoteSource): number {
    const markedIndex = markedUrls.indexOf(source.url)
    return markedIndex === -1 ? markedUrls.length : markedIndex
  }

  const notes = buildAttachedFileNotes(
    [...urlToSource.values()].sort((a, b) => getNoteRank(a) - getNoteRank(b))
  )
  const urlToPlacedCount = new Map<string, number>()
  for (const placedPointer of placedPointers) {
    const note = notes[markedUrls.indexOf(placedPointer.url)]
    const markerIndex = urlToPlacedCount.get(placedPointer.url) ?? 0
    urlToPlacedCount.set(placedPointer.url, markerIndex + 1)
    markersByOrdinal.set(placedPointer.speechOrdinal, [
      ...(markersByOrdinal.get(placedPointer.speechOrdinal) ?? []),
      {
        number: note.number,
        refLetter: note.refLetters[markerIndex] ?? '',
        position: placedPointer.position,
      },
    ])
  }
  return { notes, markersByOrdinal }
}

export function buildSittingAttachedFileNotes(
  files: SittingAttachedFileData[],
  reportSlugs: string[]
): SittingAttachedFileNotes {
  const listedFiles = files.filter(
    (file): file is SittingAttachedFileData & { url: string } =>
      file.url !== null
  )
  const filesReportSlugs = listedFiles.map((file) => {
    const pointerReportSlugs = new Set(
      file.pointers.map((pointer) => pointer.report_slug)
    )
    return reportSlugs.filter((reportSlug) =>
      pointerReportSlugs.has(reportSlug)
    )
  })
  const notes = buildAttachedFileNotes(
    listedFiles.map((file, index) => ({
      ...file,
      markerCount: filesReportSlugs[index].length,
    }))
  )
  const markersByReportSlug = new Map<string, AttachedFileNoteMarker[]>()
  notes.forEach((note, index) => {
    filesReportSlugs[index].forEach((reportSlug, markerIndex) => {
      markersByReportSlug.set(reportSlug, [
        ...(markersByReportSlug.get(reportSlug) ?? []),
        { number: note.number, refLetter: note.refLetters[markerIndex] ?? '' },
      ])
    })
  })
  return { notes, markersByReportSlug }
}

function cutSegmentsAtPositions(
  segments: TranscriptSegment[],
  positions: number[]
): TranscriptSegment[] {
  const cutSegments: TranscriptSegment[] = []
  let segmentStart = 0
  for (const segment of segments) {
    const segmentEnd = segmentStart + segment.text.length
    let pieceStart = segmentStart
    for (const position of positions) {
      if (position <= pieceStart || position >= segmentEnd) continue
      cutSegments.push({
        kind: segment.kind,
        text: segment.text.slice(
          pieceStart - segmentStart,
          position - segmentStart
        ),
      })
      pieceStart = position
    }
    cutSegments.push({
      kind: segment.kind,
      text: segment.text.slice(pieceStart - segmentStart),
    })
    segmentStart = segmentEnd
  }
  return cutSegments
}

function getSegmentsLength(segments: TranscriptSegment[]): number {
  return segments.reduce((length, segment) => length + segment.text.length, 0)
}

// A marker inside or at the end of a citation link goes after the link.
export function splitTranscriptByLinksAndNoteMarkers(
  segments: TranscriptSegment[],
  linkRanges: TranscriptLinkRange[],
  noteMarkers: TranscriptNoteMarker[]
): MarkedTranscriptPart[] {
  const parts = splitTranscriptByLinks(
    cutSegmentsAtPositions(
      segments,
      noteMarkers.map((noteMarker) => noteMarker.position)
    ),
    linkRanges
  )
  const markedParts: MarkedTranscriptPart[] = []
  let offset = 0
  for (const part of parts) {
    if (part.reportSlug !== null) {
      const partStart = offset
      offset += getSegmentsLength(part.segments)
      markedParts.push({
        ...part,
        noteMarkers: noteMarkers.filter(
          (noteMarker) =>
            noteMarker.position > partStart && noteMarker.position <= offset
        ),
      })
      continue
    }
    let pieceSegments: TranscriptSegment[] = []
    for (const segment of part.segments) {
      offset += segment.text.length
      pieceSegments.push(segment)
      const segmentMarkers = noteMarkers.filter(
        (noteMarker) => noteMarker.position === offset
      )
      if (segmentMarkers.length === 0) continue
      markedParts.push({
        segments: pieceSegments,
        reportSlug: null,
        noteMarkers: segmentMarkers,
      })
      pieceSegments = []
    }
    if (pieceSegments.length > 0) {
      markedParts.push({
        segments: pieceSegments,
        reportSlug: null,
        noteMarkers: [],
      })
    }
  }
  return markedParts
}

function buildAttachedFileLines(
  files: AttachedFileSource[]
): AttachedFileLine[] {
  return buildAttachedFileNotes(
    files.map((file) => ({ ...file, markerCount: 0 }))
  ).map((note) => ({
    url: note.url,
    printedTitle: note.printedTitle,
    fileName: note.fileName,
    failedCheckNoteText: note.failedCheckNoteText,
  }))
}

export function buildReportAttachedFileLines(
  pointers: AttachedFilePointerData[],
  sittingDate: string
): AttachedFileLine[] {
  if (!canListAttachedFiles(sittingDate)) return []
  const filesByUrl = new Map<string, AttachedFileSource>()
  for (const pointer of pointers) {
    if (
      pointer.file === null ||
      pointer.url === null ||
      filesByUrl.has(pointer.url)
    ) {
      continue
    }
    filesByUrl.set(pointer.url, {
      url: pointer.url,
      printed_title: pointer.file.printed_title,
      file_name: pointer.file.file_name,
      failed_check_date: pointer.failed_check_date,
    })
  }
  return buildAttachedFileLines([...filesByUrl.values()])
}

export function buildSittingAttachedFileLines(
  files: SittingAttachedFileData[]
): AttachedFileLine[] {
  return buildAttachedFileLines(
    files.filter(
      (file): file is SittingAttachedFileData & { url: string } =>
        file.url !== null
    )
  )
}
