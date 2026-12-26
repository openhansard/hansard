import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import {
  NUMBER_LOCALE,
  VISITED_EMPHASISED_LINK_CLASS_NAME,
} from '@/constants/constants'
import {
  NARROW_TABLE_MEDIA_QUERY,
  TABLE_CELL_CLASS_NAME,
  TABLE_HEAD_CLASS_NAME,
} from '@/constants/tables/constants'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import { formatSittingDate } from '@/lib/format'
import { buildSpeechAnchorId, cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { ReactNode } from 'react'

interface VoteTableReport {
  sitting_date: string
  report_slug: string | null
  report_title: string | null
  speech_ordinal: number | null
}

interface VoteTableRow {
  key: number
  label: ReactNode
  cells: ReactNode[]
}

export interface VoteTableGroup {
  report: VoteTableReport
  rows: VoteTableRow[]
}

interface VoteTableColumn {
  label: string
  // Shorter word for a phone, where the whole one stays for screen readers
  narrowLabel?: string
  narrowClassName: string
  wideClassName: string
  // A column of words lines up on the left, where counts line up on the right
  className?: string
}

interface TableVotesProps {
  groups: VoteTableGroup[]
  columns: VoteTableColumn[]
}

const COUNT_HEAD_CLASS_NAME = 'h-auto px-0 py-1.5 text-right'
const COUNT_CELL_CLASS_NAME = 'px-0 py-1.5 text-right align-top tabular-nums'

function renderTitle(report: VoteTableReport) {
  if (report.report_slug === null) return report.report_title
  return (
    <Link
      to="/reports/$reportSlug"
      params={{ reportSlug: report.report_slug }}
      hash={
        report.speech_ordinal === null
          ? undefined
          : buildSpeechAnchorId(report.speech_ordinal)
      }
      hashScrollIntoView={false}
      className={VISITED_EMPHASISED_LINK_CLASS_NAME}
    >
      {report.report_title}
    </Link>
  )
}

export function TableVotes({ groups, columns }: TableVotesProps) {
  const { isMatching: isNarrow } = useMediaQuery(NARROW_TABLE_MEDIA_QUERY)

  function renderCells(row: VoteTableRow) {
    return row.cells.map((cell, cellIndex) => (
      <TableCell
        key={columns[cellIndex].label}
        className={cn(COUNT_CELL_CLASS_NAME, columns[cellIndex].className)}
      >
        {typeof cell === 'number' ? cell.toLocaleString(NUMBER_LOCALE) : cell}
      </TableCell>
    ))
  }

  function renderNarrowGroup({ report, rows }: VoteTableGroup) {
    return rows.map((row, rowIndex) => (
      <TableRow key={row.key}>
        <TableHead
          scope="row"
          className={cn(TABLE_CELL_CLASS_NAME, 'text-foreground font-normal')}
        >
          {rowIndex === 0 && (
            <>
              {renderTitle(report)}
              <span className="text-muted-foreground block">
                {formatSittingDate(report.sitting_date)}
              </span>
            </>
          )}
          {row.label}
        </TableHead>
        {renderCells(row)}
      </TableRow>
    ))
  }

  function renderWideGroup({ report, rows }: VoteTableGroup) {
    return rows.map((row, rowIndex) => (
      <TableRow key={row.key}>
        {rowIndex === 0 && (
          <>
            <TableCell
              rowSpan={rows.length}
              className={cn(
                TABLE_CELL_CLASS_NAME,
                'text-muted-foreground tabular-nums'
              )}
            >
              {formatSittingDate(report.sitting_date)}
            </TableCell>
            <TableHead
              scope="rowgroup"
              rowSpan={rows.length}
              className={cn(TABLE_CELL_CLASS_NAME, 'h-auto')}
            >
              {renderTitle(report)}
            </TableHead>
          </>
        )}
        <TableCell className={TABLE_CELL_CLASS_NAME}>{row.label}</TableCell>
        {renderCells(row)}
      </TableRow>
    ))
  }

  function renderColumnHead(column: VoteTableColumn) {
    return (
      <TableHead
        key={column.label}
        scope="col"
        className={cn(
          COUNT_HEAD_CLASS_NAME,
          isNarrow ? column.narrowClassName : column.wideClassName,
          column.className
        )}
      >
        {isNarrow && column.narrowLabel !== undefined ? (
          <>
            <span aria-hidden="true">{column.narrowLabel}</span>
            <span className="sr-only">{column.label}</span>
          </>
        ) : (
          column.label
        )}
      </TableHead>
    )
  }

  return (
    <Table className="table-fixed">
      <TableHeader className="bg-transparent">
        <TableRow>
          {isNarrow ? (
            <TableHead scope="col" className={TABLE_HEAD_CLASS_NAME}>
              <span className="sr-only">Report</span>
            </TableHead>
          ) : (
            <>
              <TableHead
                scope="col"
                className={cn(TABLE_HEAD_CLASS_NAME, 'w-38')}
              >
                Date
              </TableHead>
              <TableHead scope="col" className={TABLE_HEAD_CLASS_NAME}>
                Report
              </TableHead>
              <TableHead
                scope="col"
                className={cn(TABLE_HEAD_CLASS_NAME, 'w-48')}
              >
                Vote
              </TableHead>
            </>
          )}
          {columns.map(renderColumnHead)}
        </TableRow>
      </TableHeader>
      <TableBody>
        {groups.map(isNarrow ? renderNarrowGroup : renderWideGroup)}
      </TableBody>
    </Table>
  )
}
