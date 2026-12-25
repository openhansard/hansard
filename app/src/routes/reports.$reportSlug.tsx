import { ApiError } from '@/api/client'
import type {
  GetReportResponse,
  ReferencedReportData,
} from '@/api/reports/getReport'
import { useGetReport } from '@/api/reports/getReport'
import { useGetReportAttachedFiles } from '@/api/reports/getReportAttachedFiles'
import { useGetReportLinks } from '@/api/reports/getReportLinks'
import { useGetReportMatchedWords } from '@/api/reports/getReportMatchedWords'
import { ListAttachedFiles } from '@/components/layout/ListAttachedFiles'
import { TextSource } from '@/components/layout/TextSource'
import { ListReportNeighbours } from '@/components/reports/ListReportNeighbours'
import { ListSpeeches } from '@/components/reports/ListSpeeches'
import { NoticeErrorReport } from '@/components/reports/NoticeErrorReport'
import { NoticeNotFoundReport } from '@/components/reports/NoticeNotFoundReport'
import { NoticeReferencedReport } from '@/components/reports/NoticeReferencedReport'
import { NoticeRemovedReport } from '@/components/reports/NoticeRemovedReport'
import { NoticeTextNotPublished } from '@/components/reports/NoticeTextNotPublished'
import { NoticeTextUnavailable } from '@/components/reports/NoticeTextUnavailable'
import { SectionReportHeader } from '@/components/reports/SectionReportHeader'
import { SectionWhoSpoke } from '@/components/reports/SectionWhoSpoke'
import { SkeletonReport } from '@/components/reports/SkeletonReport'
import { SkeletonReportEnd } from '@/components/reports/SkeletonReportEnd'
import { TextReportProblem } from '@/components/reports/TextReportProblem'
import { ATTACHED_FILES_HEADING } from '@/constants/constants'
import {
  HTTP_GONE,
  REFERENCED_WRITTEN_ANSWER_LABEL,
  REFERENCING_ORAL_ANSWER_LABEL,
  SPEECH_ANCHOR_MAX_LENGTH,
} from '@/constants/reports/constants'
import { SEARCH_WORDS_MAX_LENGTH } from '@/constants/search/constants'
import { useDocumentTitle } from '@/hooks/useDocumentTitle'
import type { TranscriptNoteMarker } from '@/lib/attachedFiles'
import {
  buildReportAttachedFileNotes,
  canListAttachedFiles,
} from '@/lib/attachedFiles'
import { formatSittingDate } from '@/lib/format'
import { parseHighlightTerms } from '@/lib/highlight'
import type { TranscriptLinkRange } from '@/lib/reportLinks'
import {
  formatReportLinkLabel,
  getReportHeaderLinks,
  placeReportLinks,
} from '@/lib/reportLinks'
import { formatReportPageTitle } from '@/lib/reportTitle'
import { listenForReturnToPlace } from '@/lib/returnToPlace'
import { isNotFoundError, isTextPublished } from '@/lib/utils'
import { getWhoSpokeEntries, isWhoSpokeShown } from '@/lib/whoSpoke'
import { createFileRoute } from '@tanstack/react-router'
import { useEffect } from 'react'
import { z } from 'zod'

const reportSearchSchema = z.object({
  hl: z.string().max(SEARCH_WORDS_MAX_LENGTH).optional().catch(undefined),
  s: z.coerce.number().int().min(0).optional().catch(undefined),
  q: z
    .union([z.string(), z.number()])
    .transform(String)
    .pipe(z.string().max(SPEECH_ANCHOR_MAX_LENGTH))
    .optional()
    .catch(undefined),
})

function isReportTextUnavailable(report: GetReportResponse) {
  return (
    !report.is_text_available &&
    isTextPublished(report.report_type, report.sitting_date)
  )
}

function getRelatedReportSlugs(report: GetReportResponse): string[] {
  return [report.referenced_written_answer, report.referencing_oral_answer]
    .filter((relatedReport) => relatedReport !== null)
    .map((relatedReport) => relatedReport.report_slug)
}

function getRelatedReportOutsideHeader(
  relatedReport: ReferencedReportData | null,
  headerReportSlugs: Set<string>
): ReferencedReportData | null {
  return relatedReport !== null &&
    headerReportSlugs.has(relatedReport.report_slug)
    ? null
    : relatedReport
}

function renderBody(
  report: GetReportResponse,
  highlightTerms: string[],
  highlightWords: string[],
  highlightQuotedTexts: string[],
  linkRangesByOrdinal: Map<number, TranscriptLinkRange[]>,
  noteMarkersByOrdinal: Map<number, TranscriptNoteMarker[]>
) {
  if (isReportTextUnavailable(report)) {
    return (
      <NoticeTextUnavailable officialRecordUrl={report.official_record_url} />
    )
  }
  if (!report.is_text_available) return <NoticeTextNotPublished />
  return (
    <ListSpeeches
      report={report}
      highlightTerms={highlightTerms}
      highlightWords={highlightWords}
      highlightQuotedTexts={highlightQuotedTexts}
      linkRangesByOrdinal={linkRangesByOrdinal}
      noteMarkersByOrdinal={noteMarkersByOrdinal}
    />
  )
}

export const Route = createFileRoute('/reports/$reportSlug')({
  validateSearch: reportSearchSchema,
  component: function PageReport() {
    const { reportSlug } = Route.useParams()
    const { hl, s, q } = Route.useSearch()
    const {
      data,
      isLoading,
      isError,
      isLoadingError,
      error,
      refetch,
      isRefetching,
    } = useGetReport({ report_slug: reportSlug, s, q })
    const highlightTerms = parseHighlightTerms(hl ?? '')
    const { data: matchedWordsResponse } = useGetReportMatchedWords({
      report_slug: reportSlug,
      q: highlightTerms.join(' '),
    })
    const {
      data: linksResponse,
      isLoading: isLoadingLinks,
      failureCount: linksFailureCount,
    } = useGetReportLinks({ report_slug: reportSlug })
    const { data: attachedFilesResponse, isLoading: isLoadingAttachedFiles } =
      useGetReportAttachedFiles({ report_slug: reportSlug })
    useEffect(listenForReturnToPlace, [])
    useDocumentTitle(
      data &&
        `${formatReportPageTitle(data)}, ${formatSittingDate(data.sitting_date)}`
    )

    function retryReport() {
      void refetch()
    }

    if (isLoading) return <SkeletonReport />
    if (isLoadingError && isNotFoundError(error)) {
      return <NoticeNotFoundReport />
    }
    // A takedown must hide a report already on screen, so a 410 wins over cached data.
    if (isError && error instanceof ApiError && error.status === HTTP_GONE) {
      return <NoticeRemovedReport />
    }
    if (isLoadingError || !data) {
      return (
        <NoticeErrorReport onRetry={retryReport} isRetrying={isRefetching} />
      )
    }
    // A failed links read retries for several seconds, so the report waits only for the first attempt.
    if (isLoadingLinks && linksFailureCount === 0) return <SkeletonReport />

    const headerLinks = getReportHeaderLinks(
      linksResponse?.links ?? [],
      data.report_type
    )
    const headerReportSlugs = new Set(
      headerLinks.map((headerLink) => headerLink.report_slug)
    )
    const reportLinkPlacement = placeReportLinks(
      linksResponse?.links ?? [],
      data.speeches,
      getRelatedReportSlugs(data)
    )
    const relatedWrittenAnswer = getRelatedReportOutsideHeader(
      data.referenced_written_answer,
      headerReportSlugs
    )
    const relatedOralAnswer = getRelatedReportOutsideHeader(
      data.referencing_oral_answer,
      headerReportSlugs
    )
    const linksBelowReport = reportLinkPlacement.linksBelowReport.filter(
      (link) => !headerReportSlugs.has(link.report_slug)
    )
    const hasRelatedReportLines =
      relatedWrittenAnswer !== null ||
      relatedOralAnswer !== null ||
      linksBelowReport.length > 0
    const attachedFileNotes = buildReportAttachedFileNotes(
      attachedFilesResponse?.pointers ?? [],
      data.speeches,
      data.sitting_date
    )
    const isWaitingForAttachedFiles =
      isLoadingAttachedFiles && canListAttachedFiles(data.sitting_date)

    const body = renderBody(
      data,
      highlightTerms,
      matchedWordsResponse?.words ?? [],
      // NOTE: this response is cached for an hour, so just after a release one can arrive without this field; the page then marks no quoted text
      matchedWordsResponse?.quoted_texts ?? [],
      reportLinkPlacement.rangesByOrdinal,
      attachedFileNotes.markersByOrdinal
    )
    const whoSpokeEntries = getWhoSpokeEntries(data.speeches)
    const hasWhoSpoke = isWhoSpokeShown(data, whoSpokeEntries)

    return (
      <div className="space-y-8">
        <div className="space-y-6">
          <SectionReportHeader
            report={data}
            officialRecordUrl={
              isReportTextUnavailable(data) ? null : data.official_record_url
            }
            headerLinks={headerLinks}
          />
          {hasWhoSpoke ? (
            <SectionWhoSpoke
              key={data.report_slug}
              entries={whoSpokeEntries}
              reportSlug={data.report_slug}
            >
              {body}
            </SectionWhoSpoke>
          ) : (
            body
          )}
        </div>
        {isLoadingLinks || isWaitingForAttachedFiles ? (
          <SkeletonReportEnd sittingDate={data.sitting_date} />
        ) : (
          <>
            {hasRelatedReportLines && (
              <div className="space-y-1">
                {relatedWrittenAnswer !== null && (
                  <NoticeReferencedReport
                    label={REFERENCED_WRITTEN_ANSWER_LABEL}
                    report={relatedWrittenAnswer}
                  />
                )}
                {relatedOralAnswer !== null && (
                  <NoticeReferencedReport
                    label={REFERENCING_ORAL_ANSWER_LABEL}
                    report={relatedOralAnswer}
                  />
                )}
                {linksBelowReport.map((link) => (
                  <NoticeReferencedReport
                    key={link.report_slug}
                    label={formatReportLinkLabel(link)}
                    report={link}
                  />
                ))}
              </div>
            )}
            {attachedFileNotes.notes.length > 0 && (
              <div>
                <h2 className="text-muted-foreground pb-1 text-sm font-medium">
                  {ATTACHED_FILES_HEADING}
                </h2>
                <ListAttachedFiles notes={attachedFileNotes.notes} />
              </div>
            )}
            <ListReportNeighbours
              sittingDate={data.sitting_date}
              previousReport={data.previous_report}
              nextReport={data.next_report}
            />
            <div className="border-separator space-y-1 border-t pt-4">
              <TextSource
                sittingDate={data.sitting_date}
                officialRecordUrl={null}
              />
              <TextReportProblem title={data.title} />
            </div>
          </>
        )}
      </div>
    )
  },
})
