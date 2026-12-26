import type { DivisionData } from '@/api/divisions/getAllDivisions'
import { SheetDivisionVotes } from '@/components/divisions/SheetDivisionVotes'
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
import { NARROW_DIVISIONS_MEDIA_QUERY } from '@/constants/divisions/constants'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import {
  groupDivisionsByReport,
  type DivisionReportGroup,
  type DivisionTableRow,
} from '@/lib/divisionRows'
import { formatSittingDate } from '@/lib/format'
import { buildSpeechAnchorId, cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { useMemo } from 'react'

interface TableDivisionsProps {
  divisions: DivisionData[]
}

const HEAD_CLASS_NAME = 'h-auto py-1.5 pr-3 pl-0'
const COUNT_HEAD_CLASS_NAME = 'h-auto px-0 py-1.5 text-right'
const CELL_CLASS_NAME = 'py-1.5 pr-3 pl-0 align-top whitespace-normal'
const COUNT_CELL_CLASS_NAME = 'px-0 py-1.5 text-right align-top tabular-nums'

function renderTitle(division: DivisionData) {
  if (division.report_slug === null) return division.report_title
  return (
    <Link
      to="/reports/$reportSlug"
      params={{ reportSlug: division.report_slug }}
      hash={
        division.speech_ordinal === null
          ? undefined
          : buildSpeechAnchorId(division.speech_ordinal)
      }
      hashScrollIntoView={false}
      className={VISITED_EMPHASISED_LINK_CLASS_NAME}
    >
      {division.report_title}
    </Link>
  )
}

function renderLabel({ division, label }: DivisionTableRow) {
  if (
    !division.is_names_listed ||
    division.report_slug === null ||
    division.division_number === null
  ) {
    return label
  }
  return (
    <SheetDivisionVotes
      division={division}
      reportSlug={division.report_slug}
      divisionNumber={division.division_number}
      label={label}
    />
  )
}

function renderCounts(division: DivisionData) {
  return [division.ayes, division.noes, division.abstentions].map(
    (count, countIndex) => (
      <TableCell key={countIndex} className={COUNT_CELL_CLASS_NAME}>
        {count?.toLocaleString(NUMBER_LOCALE)}
      </TableCell>
    )
  )
}

function renderNarrowGroup(group: DivisionReportGroup) {
  return group.rows.map((row, rowIndex) => (
    <TableRow key={row.division.id}>
      <TableHead
        scope="row"
        className={cn(CELL_CLASS_NAME, 'text-foreground font-normal')}
      >
        {rowIndex === 0 && (
          <>
            {renderTitle(row.division)}
            <span className="text-muted-foreground block">
              {formatSittingDate(row.division.sitting_date)}
            </span>
          </>
        )}
        {renderLabel(row)}
      </TableHead>
      {renderCounts(row.division)}
    </TableRow>
  ))
}

function renderWideGroup(group: DivisionReportGroup) {
  return group.rows.map((row, rowIndex) => (
    <TableRow key={row.division.id}>
      {rowIndex === 0 && (
        <>
          <TableCell
            rowSpan={group.rows.length}
            className={cn(
              CELL_CLASS_NAME,
              'text-muted-foreground tabular-nums'
            )}
          >
            {formatSittingDate(row.division.sitting_date)}
          </TableCell>
          <TableHead
            scope="rowgroup"
            rowSpan={group.rows.length}
            className={cn(CELL_CLASS_NAME, 'h-auto')}
          >
            {renderTitle(row.division)}
          </TableHead>
        </>
      )}
      <TableCell className={CELL_CLASS_NAME}>{renderLabel(row)}</TableCell>
      {renderCounts(row.division)}
    </TableRow>
  ))
}

export function TableDivisions({ divisions }: TableDivisionsProps) {
  const { isMatching: isNarrow } = useMediaQuery(NARROW_DIVISIONS_MEDIA_QUERY)
  const groups = useMemo(() => groupDivisionsByReport(divisions), [divisions])

  return (
    <Table className="table-fixed">
      <TableHeader className="bg-transparent">
        <TableRow>
          {isNarrow ? (
            <TableHead scope="col" className={HEAD_CLASS_NAME}>
              <span className="sr-only">Report</span>
            </TableHead>
          ) : (
            <>
              <TableHead scope="col" className={cn(HEAD_CLASS_NAME, 'w-38')}>
                Date
              </TableHead>
              <TableHead scope="col" className={HEAD_CLASS_NAME}>
                Report
              </TableHead>
              <TableHead scope="col" className={cn(HEAD_CLASS_NAME, 'w-48')}>
                Vote
              </TableHead>
            </>
          )}
          <TableHead scope="col" className={cn(COUNT_HEAD_CLASS_NAME, 'w-10')}>
            Ayes
          </TableHead>
          <TableHead scope="col" className={cn(COUNT_HEAD_CLASS_NAME, 'w-14')}>
            Noes
          </TableHead>
          <TableHead
            scope="col"
            className={cn(COUNT_HEAD_CLASS_NAME, isNarrow ? 'w-14' : 'w-26')}
          >
            {isNarrow ? (
              <>
                <span aria-hidden="true">Abst.</span>
                <span className="sr-only">Abstentions</span>
              </>
            ) : (
              'Abstentions'
            )}
          </TableHead>
        </TableRow>
      </TableHeader>
      <TableBody>
        {groups.map(isNarrow ? renderNarrowGroup : renderWideGroup)}
      </TableBody>
    </Table>
  )
}
