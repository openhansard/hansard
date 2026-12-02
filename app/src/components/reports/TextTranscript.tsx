import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import { TextHighlighted } from '@/components/reports/TextHighlighted'
import { TRANSCRIPT_APPEARANCE_CLASS_NAME } from '@/constants/appearance/constants'
import { TRANSCRIPT_FOOTNOTE_CLASS_NAME } from '@/constants/reports/constants'
import {
  TranscriptSegmentKind,
  TranscriptStyle,
} from '@/constants/reports/enums'
import { parseTranscriptInline } from '@/lib/transcript'
import { cn } from '@/lib/utils'
import type { ReactNode } from 'react'

interface TextTranscriptProps {
  transcript: string
  label?: ReactNode
  transcriptStyle: TranscriptStyle
  highlightPattern?: RegExp
  trailing?: ReactNode
  definition?: string
}

export function TextTranscript({
  transcript,
  label,
  transcriptStyle,
  highlightPattern,
  trailing,
  definition,
}: TextTranscriptProps) {
  const segments = parseTranscriptInline(transcript)

  const isSizedByAppearance =
    transcriptStyle === TranscriptStyle.BODY ||
    transcriptStyle === TranscriptStyle.QUOTED ||
    transcriptStyle === TranscriptStyle.STAGE_DIRECTION

  const transcriptText = segments.map((segment, index) => {
    const text = (
      <TextHighlighted text={segment.text} pattern={highlightPattern} />
    )
    if (segment.kind === TranscriptSegmentKind.BOLD) {
      return <strong key={index}>{text}</strong>
    }
    if (segment.kind === TranscriptSegmentKind.ITALIC) {
      return <em key={index}>{text}</em>
    }
    return <span key={index}>{text}</span>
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
