import type { ActEntryLinkedBillData } from '@/api/acts/getAct'
import { PopoverLapsed } from '@/components/acts/PopoverLapsed'
import {
  BodyInForce,
  CaptionInForce,
  LinkProposedBill,
  LinkProposedBillUnderTitle,
  RowActEvent,
} from '@/components/acts/RowActEvent'
import { TooltipOtherActs } from '@/components/acts/TooltipOtherActs'
import { ItemDated } from '@/components/layout/ItemDated'
import { LinkExternal } from '@/components/layout/LinkExternal'
import { TextReportSubtitle } from '@/components/reports/TextReportSubtitle'
import {
  READING_LABEL_SEPARATOR,
  SELECT_COMMITTEE_REPORT_LABEL,
} from '@/constants/bills/constants'
import {
  TIMELINE_DATED_HOLLOW_MARKER_CLASS_NAME,
  TIMELINE_LABEL_CLASS_NAME,
  TIMELINE_TITLE_CLASS_NAME,
  VISITED_EMPHASISED_LINK_CLASS_NAME,
} from '@/constants/constants'
import type { ActGroup, ReadingActEvent } from '@/lib/actTimeline'
import {
  getBillGroupHeading,
  getEntryEvent,
  isReadingNamedByTitle,
} from '@/lib/actTimeline'
import { formatSittingDate } from '@/lib/format'
import { getReportHeading } from '@/lib/reportTitle'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { Fragment } from 'react'

// NOTE: phones keep the desktop's two columns, the date beside its readings, so a reading that wraps stays in its own column and a sitting reads as one row. The date column is as wide as the widest date, "12 September 2022". Royce's pick of 20 Dec 2026 (inbox round 178, suggestion 4).
const SUB_ROW_CLASS_NAME =
  'grid grid-cols-[135px_minmax(0,1fr)] items-baseline gap-x-3 gap-y-0.5 py-0.5 text-sm sm:grid-cols-[152px_minmax(0,1fr)] sm:gap-x-4'

const READINGS_CELL_CLASS_NAME =
  'flex flex-wrap items-baseline gap-x-3 max-sm:block max-sm:space-x-3'

interface RowActGroupProps {
  group: ActGroup
  actTitle: string
  isOriginal: boolean
}

interface SubRowReadingProps {
  reading: ReadingActEvent
  billTextUrl: string | null
}

// NOTE: on a phone each reading in a label breaks onto a line as a whole, so "Second reading," sits over "Third reading".
function TextReadingLabel({ label }: { label: string }) {
  const readings = label.split(READING_LABEL_SEPARATOR)
  return readings.map((reading, index) => (
    <Fragment key={reading}>
      {index > 0 && ' '}
      <span className="max-sm:inline-block max-sm:max-w-full max-sm:align-top">
        {index < readings.length - 1
          ? `${reading}${READING_LABEL_SEPARATOR.trim()}`
          : reading}
      </span>
    </Fragment>
  ))
}

function SubRowReading({ reading, billTextUrl }: SubRowReadingProps) {
  if ('selectCommitteeReport' in reading) {
    return (
      <li className={SUB_ROW_CLASS_NAME}>
        <span className="text-muted-foreground tabular-nums">
          <LinkExternal href={reading.selectCommitteeReport.pdf_url}>
            {formatSittingDate(reading.selectCommitteeReport.presentation_date)}
          </LinkExternal>
        </span>
        <span className={TIMELINE_LABEL_CLASS_NAME}>
          {SELECT_COMMITTEE_REPORT_LABEL}
        </span>
      </li>
    )
  }
  const readingDate = formatSittingDate(reading.report.sitting_date)
  return (
    <li className={SUB_ROW_CLASS_NAME}>
      <span className="text-muted-foreground tabular-nums">{readingDate}</span>
      <span className={READINGS_CELL_CLASS_NAME}>
        <Link
          to="/reports/$reportSlug"
          params={{ reportSlug: reading.report.report_slug }}
          aria-label={`${getReportHeading(reading.report)}, ${reading.label}, ${readingDate}`}
          className={cn(
            VISITED_EMPHASISED_LINK_CLASS_NAME,
            TIMELINE_TITLE_CLASS_NAME
          )}
        >
          {isReadingNamedByTitle(reading) ? (
            reading.report.title
          ) : (
            <TextReadingLabel label={reading.label} />
          )}
        </Link>
        {isReadingNamedByTitle(reading) && (
          <TextReportSubtitle subtitle={reading.report.subtitle} />
        )}
        {reading.isNewestReading && (
          <TooltipOtherActs actCount={reading.bill.act_count} />
        )}
        {billTextUrl !== null && (
          <span className="sm:hidden">
            <LinkProposedBill href={billTextUrl} />
          </span>
        )}
      </span>
    </li>
  )
}

// NOTE: on a phone the Bill link sits at the end of the oldest reading row, the First reading, so the entry spends no line of its own on it. Royce's pick of 20 Dec 2026 (inbox round 177, draft 4).
function getBillTextUrlOnReadings(
  readings: ReadingActEvent[],
  billTextUrl: string | null | undefined
): string | null {
  const oldestReading = readings[readings.length - 1]
  return billTextUrl != null &&
    oldestReading !== undefined &&
    'report' in oldestReading
    ? billTextUrl
    : null
}

function ListSubRowReadings({
  readings,
  billTextUrl,
}: {
  readings: ReadingActEvent[]
  billTextUrl: string | null
}) {
  return (
    <ol className="mt-1 basis-full">
      {readings.map((reading, index) => (
        <SubRowReading
          key={
            'report' in reading
              ? reading.report.report_slug
              : `select-committee-${reading.selectCommitteeReport.parliament_report_id}`
          }
          reading={reading}
          billTextUrl={index === readings.length - 1 ? billTextUrl : null}
        />
      ))}
    </ol>
  )
}

// NOTE: we hold no In force date for this Bill's law, so its last reading's date and name stand where an In force line has its own. The rest of the row is an entry's row.
function RowBillGroup({
  bill,
  isLapsed,
  readings,
}: {
  bill: ActEntryLinkedBillData
  isLapsed: boolean
  readings: ReadingActEvent[]
}) {
  const { date, label } = getBillGroupHeading(readings)
  const billTextUrlOnReadings = getBillTextUrlOnReadings(
    readings,
    bill.bill_text_url
  )
  return (
    <ItemDated
      markerClassName={TIMELINE_DATED_HOLLOW_MARKER_CLASS_NAME}
      date={formatSittingDate(date)}
      caption={label}
    >
      <span className={TIMELINE_TITLE_CLASS_NAME}>{bill.title}</span>
      {isLapsed && <PopoverLapsed />}
      {bill.bill_text_url !== null && (
        <LinkProposedBillUnderTitle
          href={bill.bill_text_url}
          isOnReadingsOnPhones={billTextUrlOnReadings !== null}
        />
      )}
      <ListSubRowReadings
        readings={readings}
        billTextUrl={billTextUrlOnReadings}
      />
    </ItemDated>
  )
}

// NOTE: an entry with readings shows them under its In force line, newest first, so a reader sees how the Bill became the law. An entry with none is a plain row.
export function RowActGroup({ group, actTitle, isOriginal }: RowActGroupProps) {
  if (group.entry === null) {
    return (
      <RowBillGroup
        bill={group.bill}
        isLapsed={group.isLapsed}
        readings={group.readings}
      />
    )
  }
  const { entry, readings } = group
  if (readings.length === 0) {
    return (
      <RowActEvent
        event={getEntryEvent(entry)}
        actTitle={actTitle}
        isOriginal={isOriginal}
      />
    )
  }
  const billTextUrlOnReadings = getBillTextUrlOnReadings(
    readings,
    entry.bill?.bill_text_url
  )
  return (
    <ItemDated
      markerClassName={TIMELINE_DATED_HOLLOW_MARKER_CLASS_NAME}
      date={
        entry.commencement_date !== null &&
        formatSittingDate(entry.commencement_date)
      }
      caption={<CaptionInForce entry={entry} />}
    >
      <BodyInForce
        entry={entry}
        isOriginal={isOriginal}
        isBillLinkOnReadingsOnPhones={billTextUrlOnReadings !== null}
      />
      <ListSubRowReadings
        readings={readings}
        billTextUrl={billTextUrlOnReadings}
      />
    </ItemDated>
  )
}
