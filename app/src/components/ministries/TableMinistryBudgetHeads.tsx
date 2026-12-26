import type { MinistryBudgetHeadData } from '@/api/offices/getMinistry'
import { TextBudgetDebateLinks } from '@/components/budgets/TextBudgetDebateLinks'
import {
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableHeader,
  TableRow,
} from '@/components/ui/table'
import { BUDGET_DEVELOPMENT_ESTIMATES_LABEL } from '@/constants/budgets/constants'
import { VISITED_EMPHASISED_LINK_CLASS_NAME } from '@/constants/constants'
import {
  NARROW_TABLE_MEDIA_QUERY,
  TABLE_CELL_CLASS_NAME,
  TABLE_HEAD_CLASS_NAME,
} from '@/constants/tables/constants'
import { useMediaQuery } from '@/hooks/useMediaQuery'
import {
  formatBudgetHeads,
  formatBudgetTitle,
  getFirstDebateOfEachDate,
} from '@/lib/budget'
import { formatSittingDate } from '@/lib/format'
import {
  getMinistryBudgetYears,
  getUnprintedJoinedMinistryName,
  isDevelopmentHead,
  type MinistryBudgetYear,
} from '@/lib/ministryBudget'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { ReactNode } from 'react'

interface TableMinistryBudgetHeadsProps {
  budgetHeads: MinistryBudgetHeadData[]
}

interface BudgetYearRow {
  key: string
  cells: ReactNode
}

function getHeadLabel({ head_code }: MinistryBudgetHeadData): string | null {
  return head_code === null ? null : formatBudgetHeads([head_code])
}

function getHeadName(budgetHead: MinistryBudgetHeadData): string | null {
  return budgetHead.body_printed ?? getHeadLabel(budgetHead)
}

function getRowName(budgetHead: MinistryBudgetHeadData): string {
  return [
    getHeadName(budgetHead),
    getHeadLabel(budgetHead),
    formatBudgetTitle(budgetHead.financial_year),
  ]
    .filter(Boolean)
    .join(', ')
}

function renderHeadLink(budgetHead: MinistryBudgetHeadData) {
  return (
    <Link
      to="/reports/$reportSlug"
      params={{ reportSlug: budgetHead.debates[0].report_slug }}
      aria-label={getRowName(budgetHead)}
      className={VISITED_EMPHASISED_LINK_CLASS_NAME}
    >
      {getHeadName(budgetHead)}
    </Link>
  )
}

// The name already opens a head's only day, so its date is plain text
function renderDates(budgetHead: MinistryBudgetHeadData) {
  if (getFirstDebateOfEachDate(budgetHead.debates).length === 1) {
    return formatSittingDate(budgetHead.debates[0].sitting_date)
  }
  return (
    <TextBudgetDebateLinks
      debates={budgetHead.debates}
      rowName={getRowName(budgetHead)}
    />
  )
}

export function TableMinistryBudgetHeads({
  budgetHeads,
}: TableMinistryBudgetHeadsProps) {
  const { isMatching: isNarrow } = useMediaQuery(NARROW_TABLE_MEDIA_QUERY)

  function buildLabelRow(label: string): BudgetYearRow {
    return {
      key: label,
      cells: (
        <TableCell
          colSpan={isNarrow ? 1 : 2}
          className={cn(TABLE_CELL_CLASS_NAME, 'text-muted-foreground')}
        >
          {label}
        </TableCell>
      ),
    }
  }

  function buildHeadRow(budgetHead: MinistryBudgetHeadData): BudgetYearRow {
    return {
      key: budgetHead.debates[0].report_slug,
      cells: (
        <>
          <TableHead
            scope="row"
            className={cn(TABLE_CELL_CLASS_NAME, 'h-auto font-normal')}
          >
            {renderHeadLink(budgetHead)}
            {isNarrow && (
              <span className="block">{renderDates(budgetHead)}</span>
            )}
          </TableHead>
          {!isNarrow && (
            <TableCell
              className={cn(
                TABLE_CELL_CLASS_NAME,
                'text-muted-foreground tabular-nums'
              )}
            >
              {renderDates(budgetHead)}
            </TableCell>
          )}
        </>
      ),
    }
  }

  function renderBudgetYear(budgetYear: MinistryBudgetYear) {
    const joinedMinistryName = getUnprintedJoinedMinistryName(budgetYear)
    const developmentHeads = budgetYear.budgetHeads.filter(isDevelopmentHead)
    const otherHeads = budgetYear.budgetHeads.filter(
      (budgetHead) => !isDevelopmentHead(budgetHead)
    )
    const rows = [
      ...(isNarrow && joinedMinistryName !== null
        ? [buildLabelRow(joinedMinistryName)]
        : []),
      ...otherHeads.map(buildHeadRow),
      ...(developmentHeads.length > 0
        ? [buildLabelRow(BUDGET_DEVELOPMENT_ESTIMATES_LABEL)]
        : []),
      ...developmentHeads.map(buildHeadRow),
    ]
    return rows.map((row, rowIndex) => (
      <TableRow key={`${budgetYear.financialYear}-${row.key}`}>
        {rowIndex === 0 && (
          <TableCell
            rowSpan={rows.length}
            className={cn(TABLE_CELL_CLASS_NAME, 'tabular-nums')}
          >
            {budgetYear.financialYear}
            {!isNarrow && joinedMinistryName !== null && (
              <span className="text-muted-foreground block">
                {joinedMinistryName}
              </span>
            )}
          </TableCell>
        )}
        {row.cells}
      </TableRow>
    ))
  }

  return (
    <Table className="table-fixed">
      <TableHeader className="bg-transparent">
        <TableRow>
          <TableHead
            scope="col"
            className={cn(TABLE_HEAD_CLASS_NAME, isNarrow ? 'w-16' : 'w-60')}
          >
            Budget
          </TableHead>
          <TableHead scope="col" className={TABLE_HEAD_CLASS_NAME}>
            Debate
          </TableHead>
          {!isNarrow && (
            <TableHead
              scope="col"
              className={cn(TABLE_HEAD_CLASS_NAME, 'w-80')}
            >
              Date
            </TableHead>
          )}
        </TableRow>
      </TableHeader>
      <TableBody>
        {getMinistryBudgetYears(budgetHeads).map(renderBudgetYear)}
      </TableBody>
    </Table>
  )
}
