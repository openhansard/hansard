import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import { TextAttachedFileNoteMarkers } from '@/components/layout/TextAttachedFileNoteMarkers'
import { TextHighlightSegments } from '@/components/reports/TextHighlighted'
import { TRANSCRIPT_APPEARANCE_CLASS_NAME } from '@/constants/appearance/constants'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { TRANSCRIPT_FOOTNOTE_CLASS_NAME } from '@/constants/reports/constants'
import {
  TranscriptSegmentKind,
  TranscriptStyle,
} from '@/constants/reports/enums'
import { useLostCharacterNotes } from '@/hooks/useLostCharacterNotes'
import type { TranscriptNoteMarker } from '@/lib/attachedFiles'
import { splitTranscriptByLinksAndNoteMarkers } from '@/lib/attachedFiles'
import { splitPiecesByHighlight } from '@/lib/highlight'
import type { TranscriptLinkRange } from '@/lib/reportLinks'
import type { TranscriptSegment } from '@/lib/transcript'
import { parseTranscriptInline } from '@/lib/transcript'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { ReactNode } from 'react'
import { Fragment } from 'react'

interface TextTranscriptProps {
  transcript: string
  reportSlug?: string
  label?: ReactNode
  transcriptStyle: TranscriptStyle
  highlightPattern?: RegExp
  trailing?: ReactNode
  definition?: string
  linkRanges?: TranscriptLinkRange[]
  noteMarkers?: TranscriptNoteMarker[]
}

export function TextTranscript({
  transcript,
  reportSlug,
  label,
  transcriptStyle,
  highlightPattern,
  trailing,
  definition,
  linkRanges = [],
  noteMarkers = [],
}: TextTranscriptProps) {
  const { getLostCharacterNotesBySegment } = useLostCharacterNotes(
    reportSlug,
    transcript
  )
  const segments = parseTranscriptInline(transcript)

  const isSizedByAppearance =
    transcriptStyle === TranscriptStyle.BODY ||
    transcriptStyle === TranscriptStyle.QUOTED ||
    transcriptStyle === TranscriptStyle.STAGE_DIRECTION

  const parts = splitTranscriptByLinksAndNoteMarkers(
    segments,
    linkRanges,
    noteMarkers
  )
  const partSegments = parts.flatMap((part) => part.segments)
  const highlightSegments = splitPiecesByHighlight(
    partSegments.map((segment) => segment.text),
    highlightPattern
  )
  const segmentToHighlightSegments = new Map(
    partSegments.map((segment, index) => [segment, highlightSegments[index]])
  )
  const lostCharacterNotesBySegment = getLostCharacterNotesBySegment(
    partSegments.map((segment) => segment.text)
  )
  const segmentToLostCharacterNotes = new Map(
    partSegments.map((segment, index) => [
      segment,
      lostCharacterNotesBySegment?.[index],
    ])
  )

  function renderSegment(segment: TranscriptSegment, index: number) {
    const text = (
      <TextHighlightSegments
        segments={segmentToHighlightSegments.get(segment) ?? []}
        lostCharacterNotes={segmentToLostCharacterNotes.get(segment)}
      />
    )
    if (segment.kind === TranscriptSegmentKind.BOLD) {
      return <strong key={index}>{text}</strong>
    }
    if (segment.kind === TranscriptSegmentKind.ITALIC) {
      return <em key={index}>{text}</em>
    }
    return <span key={index}>{text}</span>
  }

  const transcriptText = parts.map((part, partIndex) => {
    const partText = part.segments.map(renderSegment)
    const partMarkers = (
      <TextAttachedFileNoteMarkers markers={part.noteMarkers} />
    )
    if (part.reportSlug === null) {
      return (
        <Fragment key={partIndex}>
          {partText}
          {partMarkers}
        </Fragment>
      )
    }
    return (
      <Fragment key={partIndex}>
        <Link
          to="/reports/$reportSlug"
          params={{ reportSlug: part.reportSlug }}
          className={cn(UNDERLINED_LINK_CLASS_NAME, 'visited:text-visited')}
        >
          {partText}
        </Link>
        {partMarkers}
      </Fragment>
    )
  })

  const content = (
    <>
      {label}
      {definition === undefined ? (
        transcriptText
      ) : (
        <PopoverDefinition definition={definition}>
          <span className={DEFINED_TERM_CLASS_NAME}>{transcriptText}</span>
        </PopoverDefinition>
      )}
      {trailing}
    </>
  )

  if (transcriptStyle === TranscriptStyle.HEADING) {
    return (
      <h3 className="flow-root font-serif text-lg leading-7 font-semibold">
        {content}
      </h3>
    )
  }
  return (
    <p
      className={cn(
        'flow-root font-serif',
        transcriptStyle === TranscriptStyle.MUTED &&
          'text-muted-foreground text-sm leading-7 italic in-data-[text-size=large]:text-lg in-data-[text-size=large]:leading-8 in-data-[text-size=small]:text-xs in-data-[text-size=small]:leading-6',
        transcriptStyle === TranscriptStyle.STAGE_DIRECTION &&
          'text-muted-foreground pl-12 text-base leading-7 italic',
        transcriptStyle === TranscriptStyle.FOOTNOTE &&
          TRANSCRIPT_FOOTNOTE_CLASS_NAME,
        transcriptStyle === TranscriptStyle.BODY && 'text-base leading-7',
        transcriptStyle === TranscriptStyle.QUOTED &&
          'border-separator border-l-2 pl-4 text-base leading-7',
        isSizedByAppearance && TRANSCRIPT_APPEARANCE_CLASS_NAME
      )}
    >
      {content}
    </p>
  )
}
