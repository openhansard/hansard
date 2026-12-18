import type { SpeechData } from '@/api/reports/getReport'
import { HoverCardPerson } from '@/components/people/HoverCardPerson'
import { ActionBarSpeechCopy } from '@/components/reports/ActionBarSpeechCopy'
import { PopoverInferredCredit } from '@/components/reports/PopoverInferredCredit'
import { PopoverSpeechActions } from '@/components/reports/PopoverSpeechActions'
import { TextTranscript } from '@/components/reports/TextTranscript'
import { TooltipColumnNote } from '@/components/reports/TooltipColumnNote'
import { COLUMN_MARKER_APPEARANCE_CLASS_NAME } from '@/constants/appearance/constants'
import {
  ENTITY_LINK_CLASS_NAME,
  QUESTION_PUT_AGREED_DEFINITION,
} from '@/constants/constants'
import {
  SPEAKER_NOT_RECORDED_LABEL,
  UNLABELLED_CREDIT_SENTENCES,
} from '@/constants/reports/constants'
import {
  SpeakerLabelSource,
  SpeechKind,
  TranscriptStyle,
} from '@/constants/reports/enums'
import type { TranscriptNoteMarker } from '@/lib/attachedFiles'
import { buildSpeechCitation } from '@/lib/citation'
import type { TranscriptLinkRange } from '@/lib/reportLinks'
import {
  buildInferredCreditSentences,
  getSpeakerLabelSource,
} from '@/lib/speakerLabel'
import { isQuestionPutAgreedLine } from '@/lib/transcript'
import { buildPersonSlug, buildSpeechAnchorId, cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface RowSpeechProps {
  speech: SpeechData
  isContinuation: boolean
  isLinkedTarget: boolean
  previousSpeechKind: SpeechKind | null
  reportSlug: string
  reportTitle: string
  sittingDate: string
  volumeNumber: number
  parliamentNumber: number
  officialRecordUrl: string
  hasColumnMarkers: boolean
  highlightPattern?: RegExp
  divisionNoteText?: string
  linkRanges?: TranscriptLinkRange[]
  noteMarkers?: TranscriptNoteMarker[]
}

function getTranscriptStyle(speech: SpeechData): TranscriptStyle {
  switch (speech.kind) {
    case SpeechKind.SPEECH:
      return TranscriptStyle.BODY
    case SpeechKind.PROCEDURAL:
    case SpeechKind.CHAMBER_EVENT:
      return TranscriptStyle.STAGE_DIRECTION
    case SpeechKind.EDITORIAL_NOTE:
      return TranscriptStyle.FOOTNOTE
    case SpeechKind.DOCUMENT_TEXT:
      return TranscriptStyle.QUOTED
    case SpeechKind.HEADING:
      return TranscriptStyle.HEADING
    default:
      return speech.speaker_label === ''
        ? TranscriptStyle.MUTED
        : TranscriptStyle.BODY
  }
}

function isStageDirection(kind: SpeechKind | null): boolean {
  return kind === SpeechKind.PROCEDURAL || kind === SpeechKind.CHAMBER_EVENT
}

function getRowMarginClass(
  speech: SpeechData,
  previousSpeechKind: SpeechKind | null,
  isContinuation: boolean
): string {
  if (isStageDirection(previousSpeechKind)) {
    if (isStageDirection(speech.kind)) return 'mt-4 sm:mt-1'
    if (speech.kind === SpeechKind.DOCUMENT_TEXT) return 'mt-4 sm:mt-2'
  }
  return isContinuation ? 'mt-4 sm:mt-3' : 'mt-6'
}

export function RowSpeech({
  speech,
  isContinuation,
  isLinkedTarget,
  previousSpeechKind,
  reportSlug,
  reportTitle,
  sittingDate,
  volumeNumber,
  parliamentNumber,
  officialRecordUrl,
  hasColumnMarkers,
  highlightPattern,
  divisionNoteText,
  linkRanges,
  noteMarkers,
}: RowSpeechProps) {
  const speakerLabelSource = getSpeakerLabelSource(
    speech.speaker_label,
    speech.kind,
    speech.person_id
  )
  const isCreditedWithoutLabel =
    speakerLabelSource === SpeakerLabelSource.CREDITED_WITHOUT_LABEL
  const shownSpeakerName = isCreditedWithoutLabel
    ? speech.person_name
    : speech.speaker_label

  const citation =
    speakerLabelSource === SpeakerLabelSource.PRINTED
      ? buildSpeechCitation(
          sittingDate,
          volumeNumber,
          parliamentNumber,
          speech.column_start,
          speech.speaker_label,
          speech.person_name
        )
      : undefined

  const speechActionContext = {
    reportSlug,
    reportTitle,
    ordinal: speech.ordinal,
    anchor: speech.anchor,
    officialRecordUrl,
    citation,
    speakerLabel: speech.speaker_label,
    transcript: speech.transcript,
    sittingDate,
  }

  const languageNote =
    speech.language_note === null ? undefined : (
      <>
        (<em>{speech.language_note}</em>)
      </>
    )
  const spacedLanguageNote =
    languageNote === undefined ? undefined : <> {languageNote}</>

  function renderSpeakerLabel() {
    if (speakerLabelSource === SpeakerLabelSource.NOT_RECORDED) {
      return (
        <>
          <span className="text-muted-foreground font-semibold">
            {SPEAKER_NOT_RECORDED_LABEL}
          </span>
          {spacedLanguageNote}
          {': '}
        </>
      )
    }
    if (speakerLabelSource === SpeakerLabelSource.NONE) {
      return languageNote === undefined ? undefined : (
        <>
          {languageNote}
          {': '}
        </>
      )
    }
    if (isContinuation) {
      if (spacedLanguageNote !== undefined) {
        return (
          <>
            <span
              className={cn(
                isLinkedTarget && 'font-semibold',
                !isLinkedTarget && 'sr-only'
              )}
            >
              {shownSpeakerName}, continued
            </span>
            {spacedLanguageNote}
            {': '}
          </>
        )
      }
      return (
        <span
          className={cn(
            isLinkedTarget && 'font-semibold',
            !isLinkedTarget && 'sr-only'
          )}
        >
          {shownSpeakerName}, continued:{' '}
        </span>
      )
    }
    if (speech.person_id === null) {
      return (
        <>
          <span className="font-semibold">{speech.speaker_label}</span>
          {spacedLanguageNote}
          {': '}
        </>
      )
    }
    return (
      <>
        <HoverCardPerson
          personId={speech.person_id}
          personSlug={speech.person_slug}
          sittingDate={sittingDate}
          parliamentNumber={parliamentNumber}
          printedSeat={null}
        >
          <Link
            to="/people/$personSlug"
            params={{
              personSlug: buildPersonSlug(speech.person_id, speech.person_slug),
            }}
            className={ENTITY_LINK_CLASS_NAME}
          >
            {shownSpeakerName}
          </Link>
        </HoverCardPerson>
        {isCreditedWithoutLabel && (
          <PopoverInferredCredit sentences={UNLABELLED_CREDIT_SENTENCES} />
        )}
        {speech.is_shared_role_credit && (
          <PopoverInferredCredit
            sentences={buildInferredCreditSentences(speech.speaker_label)}
          />
        )}
        {spacedLanguageNote}
        {': '}
      </>
    )
  }

  function renderColumnMarker(columnStart: number) {
    if (speech.column_note !== null) {
      return (
        <TooltipColumnNote
          columnStart={columnStart}
          columnNote={speech.column_note}
          columnSuggested={speech.column_suggested}
        />
      )
    }
    return (
      <span
        className={cn(
          'text-muted-foreground text-xs leading-7 tabular-nums',
          COLUMN_MARKER_APPEARANCE_CLASS_NAME
        )}
      >
        col {columnStart}
      </span>
    )
  }

  return (
    <article
      id={buildSpeechAnchorId(speech.ordinal)}
      tabIndex={-1}
      className={cn(
        'group focus-visible:outline-ring flex scroll-mt-24 flex-col rounded-sm outline-hidden first-of-type:mt-0 focus-visible:outline-1 focus-visible:outline-offset-2 focus-visible:outline-solid sm:flex-row sm:gap-2',
        getRowMarginClass(speech, previousSpeechKind, isContinuation)
      )}
    >
      {hasColumnMarkers && (
        <div className="hidden in-data-[columns=show]:block sm:w-16 sm:shrink-0 sm:text-right">
          {typeof speech.column_start === 'number' &&
            renderColumnMarker(speech.column_start)}
        </div>
      )}
      <div
        className={cn(
          'in-data-[picked]:bg-accent in-data-[picked]:animate-linked-speech-fade max-w-[70ch] min-w-0 rounded-sm in-data-[picked]:transition-none in-data-[width=wide]:max-w-none sm:flex-1',
          isLinkedTarget && 'bg-accent animate-linked-speech-fade'
        )}
      >
        <TextTranscript
          transcript={speech.transcript}
          reportSlug={reportSlug}
          label={renderSpeakerLabel()}
          transcriptStyle={getTranscriptStyle(speech)}
          highlightPattern={highlightPattern}
          trailing={<PopoverSpeechActions {...speechActionContext} />}
          definition={
            divisionNoteText ??
            (speech.kind === SpeechKind.PROCEDURAL &&
            isQuestionPutAgreedLine(speech.transcript)
              ? QUESTION_PUT_AGREED_DEFINITION
              : undefined)
          }
          linkRanges={linkRanges}
          noteMarkers={noteMarkers}
        />
      </div>
      <ActionBarSpeechCopy {...speechActionContext} />
    </article>
  )
}
