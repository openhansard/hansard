import type { ActEntryBillData, ActEntryData } from '@/api/acts/getAct'
import {
  BodyInForce,
  CaptionInForce,
  ItemDated,
  LinkProposedBill,
  RowActEvent,
} from '@/components/acts/RowActEvent'
import { TooltipOtherActs } from '@/components/acts/TooltipOtherActs'
import { LinkExternal } from '@/components/layout/LinkExternal'
import { SELECT_COMMITTEE_REPORT_LABEL } from '@/constants/bills/constants'
import {
  TIMELINE_DATED_HOLLOW_MARKER_CLASS_NAME,
  TIMELINE_LABEL_CLASS_NAME,
  TIMELINE_TITLE_CLASS_NAME,
  VISITED_EMPHASISED_LINK_CLASS_NAME,
} from '@/constants/constants'
import type { ReadingActEvent } from '@/lib/actTimeline'
import { getBillReadingsNewestFirst, getEntryEvent } from '@/lib/actTimeline'
import { formatSittingDate } from '@/lib/format'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

const SUB_ROW_CLASS_NAME =
  'flex flex-wrap items-baseline gap-x-3 gap-y-0.5 py-0.5 text-sm sm:grid sm:grid-cols-[152px_minmax(0,1fr)] sm:gap-x-4'

interface RowActGroupProps {
  group: { entry: ActEntryData; readings: ReadingActEvent[] }
  actTitle: string
  isOriginal: boolean
}

function SubRowReading({ reading }: { reading: ReadingActEvent }) {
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
      <span className="flex flex-wrap items-baseline gap-x-3">
        <Link
          to="/reports/$reportSlug"
          params={{ reportSlug: reading.report.report_slug }}
          aria-label={`${reading.report.title}, ${reading.label}, ${readingDate}`}
          className={cn(
            VISITED_EMPHASISED_LINK_CLASS_NAME,
            TIMELINE_TITLE_CLASS_NAME
          )}
        >
          {reading.label}
        </Link>
        {reading.isNewestReading && (
          <TooltipOtherActs actCount={reading.bill.act_count} />
        )}
      </span>
    </li>
  )
}

function ListSubRowReadings({ readings }: { readings: ReadingActEvent[] }) {
  return (
    <ol className="mt-1 basis-full">
      {readings.map((reading) => (
        <SubRowReading
          key={
            'report' in reading
              ? reading.report.report_slug
              : `select-committee-${reading.selectCommitteeReport.parliament_report_id}`
          }
          reading={reading}
        />
      ))}
    </ol>
  )
}

// NOTE: an entry with readings shows them under its In force line, newest first, so a reader sees how the Bill became the law. An entry with none is a plain row.
export function RowActGroup({ group, actTitle, isOriginal }: RowActGroupProps) {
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
  return (
    <ItemDated
      markerClassName={TIMELINE_DATED_HOLLOW_MARKER_CLASS_NAME}
      date={
        entry.commencement_date !== null &&
        formatSittingDate(entry.commencement_date)
      }
      caption={<CaptionInForce entry={entry} />}
    >
      <BodyInForce entry={entry} isOriginal={isOriginal} />
      <ListSubRowReadings readings={readings} />
    </ItemDated>
  )
}

// NOTE: an Act off the statute book has no history entries, so each of its Bills is a row like an entry with readings: the Bill's title, then its readings newest first.
export function RowActBill({ bill }: { bill: ActEntryBillData }) {
  return (
    <ItemDated
      markerClassName={TIMELINE_DATED_HOLLOW_MARKER_CLASS_NAME}
      date={null}
      caption={null}
    >
      <span className={TIMELINE_TITLE_CLASS_NAME}>{bill.title}</span>
      {bill.bill_text_url !== null && (
        <span className="basis-full">
          <LinkProposedBill href={bill.bill_text_url} />
        </span>
      )}
      <ListSubRowReadings readings={getBillReadingsNewestFirst(bill)} />
    </ItemDated>
  )
}
