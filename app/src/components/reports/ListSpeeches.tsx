import type {
  GetReportResponse,
  ReportPictureData,
  SpeechData,
  SpeechLinkData,
} from '@/api/reports/getReport'
import { ChartDivisionVotes } from '@/components/reports/ChartDivisionVotes'
import { NoticeHighlighting } from '@/components/reports/NoticeHighlighting'
import { NoticeSpeechLink } from '@/components/reports/NoticeSpeechLink'
import { NoticeTextChange } from '@/components/reports/NoticeTextChange'
import { RowPicture } from '@/components/reports/RowPicture'
import { RowSpeech } from '@/components/reports/RowSpeech'
import {
  SPEECH_LINK_MISSING_NOTICE,
  SPEECH_LINK_MOVED_NOTICE,
  SPEECH_LINK_NOTICE_ID,
} from '@/constants/reports/constants'
import { SpeechKind, SpeechLinkStatus } from '@/constants/reports/enums'
import type { TranscriptNoteMarker } from '@/lib/attachedFiles'
import { buildDivisionNoteText } from '@/lib/divisionNote'
import { buildHighlightPattern } from '@/lib/highlight'
import { isLinkedSpeech } from '@/lib/linkedSpeech'
import { hasPrintedColumns } from '@/lib/printedColumns'
import type { TranscriptLinkRange } from '@/lib/reportLinks'
import { placePictures } from '@/lib/reportPictures'
import { scrollAgainWhenFontsLoad } from '@/lib/scrollAgain'
import { isSameSpeakerAsPrevious } from '@/lib/speakerLabel'
import { hasQuestionPutNote } from '@/lib/transcript'
import { buildSpeechAnchorId } from '@/lib/utils'
import { Fragment, useEffect } from 'react'

interface ListSpeechesProps {
  report: GetReportResponse
  highlightTerms: string[]
  highlightWords: string[]
  highlightQuotedTexts: string[]
  linkRangesByOrdinal: Map<number, TranscriptLinkRange[]>
  noteMarkersByOrdinal: Map<number, TranscriptNoteMarker[]>
}

function getScrollTargetId(speechLink: SpeechLinkData | null): string {
  if (speechLink !== null && speechLink.ordinal !== null) {
    return buildSpeechAnchorId(speechLink.ordinal)
  }
  return window.location.hash.slice(1)
}

function scrollToLinkedSpeech(
  speechLink: SpeechLinkData | null
): (() => void) | undefined {
  const targetId = getScrollTargetId(speechLink)
  if (targetId === '') return
  const speechElement = document.getElementById(targetId)
  if (!speechElement) return
  const noticeElement = document.getElementById(SPEECH_LINK_NOTICE_ID)
  const scrollTargetElement = noticeElement ?? speechElement
  scrollTargetElement.scrollIntoView()
  speechElement.focus({ preventScroll: true })
  return scrollAgainWhenFontsLoad({
    fontsReady: document.fonts.ready,
    getScrollY: () => window.scrollY,
    scroll: () => scrollTargetElement.scrollIntoView(),
  })
}

function getPreviousSpeech(
  speeches: SpeechData[],
  index: number
): SpeechData | undefined {
  for (let previousIndex = index - 1; previousIndex >= 0; previousIndex--) {
    const previousSpeech = speeches[previousIndex]
    if (
      previousSpeech.kind !== SpeechKind.CHAMBER_EVENT &&
      previousSpeech.kind !== SpeechKind.EDITORIAL_NOTE
    ) {
      return previousSpeech
    }
  }
  return undefined
}

export function ListSpeeches({
  report,
  highlightTerms,
  highlightWords,
  highlightQuotedTexts,
  linkRangesByOrdinal,
  noteMarkersByOrdinal,
}: ListSpeechesProps) {
  useEffect(
    function scrollToSpeechOnLoad() {
      return scrollToLinkedSpeech(report.speech_link)
    },
    [report.speech_link]
  )
  const isSpeechLinkMissing =
    report.speech_link?.status === SpeechLinkStatus.MISSING
  const movedSpeechOrdinal =
    report.speech_link?.status === SpeechLinkStatus.MOVED
      ? report.speech_link.ordinal
      : null
  const highlightPattern = buildHighlightPattern(
    highlightWords,
    highlightQuotedTexts
  )
  const hasColumnMarkers = hasPrintedColumns(report.speeches)
  const picturePlacement = placePictures(report.pictures ?? [], report.speeches)
  const firstDivisionOrdinal = Math.min(
    ...report.divisions.map((division) => division.count_line_ordinal)
  )

  const voteCountOrdinals = new Set(
    [
      ...report.divisions,
      ...report.division_notes,
      ...(report.divisions_without_names ?? []),
    ].map((vote) => vote.count_line_ordinal)
  )

  function renderPictures(pictures: ReportPictureData[] | undefined) {
    return pictures?.map((picture) => (
      <RowPicture
        key={picture.picture_index}
        reportSlug={report.report_slug}
        picture={picture}
        hasColumnMarkers={hasColumnMarkers}
      />
    ))
  }

  return (
    <section aria-labelledby="speeches-heading">
      <h2 id="speeches-heading" className="sr-only">
        Speeches
      </h2>
      {report.text_change_found_date !== null && (
        <NoticeTextChange foundDate={report.text_change_found_date} />
      )}
      {highlightTerms.length > 0 && (
        <NoticeHighlighting
          reportSlug={report.report_slug}
          terms={highlightTerms}
        />
      )}
      {isSpeechLinkMissing && (
        <NoticeSpeechLink message={SPEECH_LINK_MISSING_NOTICE} />
      )}
      {renderPictures(picturePlacement.beforeFirstRow)}
      {report.speeches.map((speech, index) => {
        const divisionNote = report.division_notes.find(
          (note) => note.count_line_ordinal === speech.ordinal
        )
        const division = report.divisions.find(
          (candidate) => candidate.count_line_ordinal === speech.ordinal
        )
        return (
          <Fragment key={speech.ordinal}>
            {speech.ordinal === movedSpeechOrdinal && (
              <NoticeSpeechLink message={SPEECH_LINK_MOVED_NOTICE} />
            )}
            <RowSpeech
              speech={speech}
              isContinuation={isSameSpeakerAsPrevious(
                speech,
                getPreviousSpeech(report.speeches, index)
              )}
              isLinkedTarget={isLinkedSpeech(
                speech.ordinal,
                report.speech_link,
                window.location.hash
              )}
              previousSpeechKind={
                index > 0 ? report.speeches[index - 1].kind : null
              }
              reportSlug={report.report_slug}
              reportTitle={report.title}
              reportSubtitle={report.subtitle}
              sittingDate={report.sitting_date}
              volumeNumber={report.volume_number}
              parliamentNumber={report.parliament_number}
              officialRecordUrl={report.official_record_url}
              hasColumnMarkers={hasColumnMarkers}
              highlightPattern={highlightPattern}
              divisionNoteText={
                divisionNote &&
                buildDivisionNoteText(divisionNote, report.speeches)
              }
              isQuestionPutNoteShown={hasQuestionPutNote(
                speech,
                report.speeches[index - 1]?.ordinal,
                voteCountOrdinals
              )}
              linkRanges={linkRangesByOrdinal.get(speech.ordinal)}
              noteMarkers={noteMarkersByOrdinal.get(speech.ordinal)}
            />
            {division && (
              <ChartDivisionVotes
                key={`${report.report_slug}-${division.count_line_ordinal}`}
                division={division}
                reportType={report.report_type}
                hasColumnMarkers={hasColumnMarkers}
                hasDivisionsLink={
                  division.count_line_ordinal === firstDivisionOrdinal
                }
              />
            )}
            {renderPictures(picturePlacement.afterOrdinal.get(speech.ordinal))}
          </Fragment>
        )
      })}
      {renderPictures(picturePlacement.afterLastRow)}
    </section>
  )
}
