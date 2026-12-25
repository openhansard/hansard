import type {
  BudgetDebateData,
  BudgetHeadSectionData,
  BudgetSupplyBillData,
  BudgetTotalData,
  GetBudgetResponse,
} from '@/api/budgets/getBudget'
import type { GetBudgetHeadResponse } from '@/api/budgets/getBudgetHead'
import { ApiError } from '@/api/client'
import type { GetReportResponse } from '@/api/reports/getReport'
import {
  BUDGET_APPROPRIATION_BILL_HEADING,
  BUDGET_BODY_SLOT,
  BUDGET_DEVELOPMENT_ESTIMATES_DEFINITION,
  BUDGET_DEVELOPMENT_ESTIMATES_LABEL,
  BUDGET_ESTIMATES_LABEL,
  BUDGET_ESTIMATES_SLOT,
  BUDGET_FIRST_SUPPLY_BILL_YEAR,
  BUDGET_HEADS_SLOT,
  BUDGET_HEADS_TEMPLATE,
  BUDGET_HEAD_DOCUMENT_TITLE_TEMPLATE,
  BUDGET_HEAD_SLOT,
  BUDGET_HEAD_TEMPLATE,
  BUDGET_MAIN_ESTIMATES_DEFINITION,
  BUDGET_MAIN_ESTIMATES_LABEL,
  BUDGET_NOT_FOUND_ERROR_CODE,
  BUDGET_PAPER_SLOT,
  BUDGET_PAPER_TEMPLATE,
  BUDGET_PERIOD_SLOT,
  BUDGET_PERIOD_TEMPLATE,
  BUDGET_SUPPLY_BILL_HEADING,
  BUDGET_TITLE_TEMPLATE,
  BUDGET_YEAR_COVERED_TEMPLATE,
  BUDGET_YEAR_SLOT,
} from '@/constants/budgets/constants'
import { getReportLabels } from '@/lib/actTimeline'
import { getNameListSeparator } from '@/lib/format'
import { getSittingYear } from '@/lib/sittingYears'
import { hasApiErrorCode } from '@/lib/utils'

type BudgetSide = BudgetHeadSectionData['side']

const BUDGET_YEAR_PATTERN = /^[1-9]\d{3}$/
// A head is one or two letters, or a number with the zeros the record prints
const BUDGET_HEAD_CODE_PATTERN = /^([A-Za-z]{1,2}|\d{1,4})$/
// NOTE: the record prints one paper with and without a full stop or a space, as "Cmd 32" and "Cmd. 32"
const BUDGET_PAPER_IGNORED_CHARACTERS_PATTERN = /[.\s]/g
const SUPPLY_ACT_CODE_PATTERN = /^SA(\d{4})$/

export function parseBudgetYear(yearText: string): number | undefined {
  return BUDGET_YEAR_PATTERN.test(yearText) ? Number(yearText) : undefined
}

export function parseBudgetHeadCode(codeText: string): string | undefined {
  return BUDGET_HEAD_CODE_PATTERN.test(codeText)
    ? codeText.toLowerCase()
    : undefined
}

// NOTE: a year answer cached before head pages has no head_code
export function getBudgetHeadParams(
  financialYear: number,
  headCode: string | null | undefined
): { year: string; code: string } | undefined {
  if (!headCode) return undefined
  return { year: String(financialYear), code: headCode.toLowerCase() }
}

export function formatBudgetHeadPath(
  financialYear: number,
  headCode: string
): string {
  return `/budgets/${financialYear}/head-${headCode}`
}

// NOTE: false for any other page's path, because a head page is still mounted while the reader leaves it
export function isBudgetHeadPathInOtherCase(
  pathname: string,
  headPath: string
): boolean {
  return pathname !== headPath && pathname.toLowerCase() === headPath
}

export function getBudgetHeadName({
  body_printed,
  head_printed,
}: Pick<GetBudgetHeadResponse, 'body_printed' | 'head_printed'>): string {
  return body_printed ?? formatBudgetHeads([head_printed])
}

export function formatBudgetHeadDocumentTitle(
  head: Pick<
    GetBudgetHeadResponse,
    'body_printed' | 'head_printed' | 'financial_year'
  >
): string {
  return BUDGET_HEAD_DOCUMENT_TITLE_TEMPLATE.replace(
    BUDGET_BODY_SLOT,
    getBudgetHeadName(head)
  )
    .replace(BUDGET_HEAD_SLOT, head.head_printed)
    .replace(BUDGET_YEAR_SLOT, String(head.financial_year))
}

// NOTE: only a main Supply Act has an address of this form, so the address alone names its Budget year. Supplementary and Final Supply Acts have other forms.
export function getSupplyActBudgetYear(ssoCode: string): string | undefined {
  return SUPPLY_ACT_CODE_PATTERN.exec(ssoCode)?.[1]
}

export function getReportBudgetYear({
  budget_financial_year,
}: Pick<GetReportResponse, 'budget_financial_year'>): string | undefined {
  return budget_financial_year?.toString()
}

export function formatBudgetTitle(year: number | string): string {
  return BUDGET_TITLE_TEMPLATE.replace(BUDGET_YEAR_SLOT, String(year))
}

export function getFirstDebateOfEachDate(
  debates: BudgetDebateData[]
): BudgetDebateData[] {
  return debates.filter(
    (debate, index) =>
      debates.findIndex(
        (candidate) => candidate.sitting_date === debate.sitting_date
      ) === index
  )
}

export function formatBudgetHeads(heads: string[]): string {
  const template =
    heads.length === 1 ? BUDGET_HEAD_TEMPLATE : BUDGET_HEADS_TEMPLATE
  const list = heads
    .map((head, index) => `${getNameListSeparator(index, heads.length)}${head}`)
    .join('')
  return template.replace(BUDGET_HEADS_SLOT, list)
}

export function getBudgetEstimatesLabel(side: BudgetSide): string {
  if (side === 'MAIN') return BUDGET_MAIN_ESTIMATES_LABEL
  if (side === 'DEVELOPMENT') return BUDGET_DEVELOPMENT_ESTIMATES_LABEL
  return BUDGET_ESTIMATES_LABEL
}

// NOTE: plain Estimates means different lists in different years, so it takes no definition
export function getBudgetEstimatesDefinition(
  side: BudgetSide
): string | undefined {
  if (side === 'MAIN') return BUDGET_MAIN_ESTIMATES_DEFINITION
  if (side === 'DEVELOPMENT') return BUDGET_DEVELOPMENT_ESTIMATES_DEFINITION
  return undefined
}

export function getBudgetBillHeading(financialYear: number): string {
  return financialYear < BUDGET_FIRST_SUPPLY_BILL_YEAR
    ? BUDGET_APPROPRIATION_BILL_HEADING
    : BUDGET_SUPPLY_BILL_HEADING
}

// NOTE: the record names no reading for some reports, so their rows show the printed title
export function getBudgetReadingLabels(
  readings: BudgetSupplyBillData[]
): string[] {
  const labels = getReportLabels(readings)
  return readings.map((reading, index) =>
    reading.stages.length === 0 ? reading.title : labels[index]
  )
}

// Where the record prints no period and the Budget began the year before, a
// line says which year it covers.
export function getBudgetPeriodFacts({
  financial_year,
  period_printed,
  first_sitting_date,
}: Pick<
  GetBudgetResponse,
  'financial_year' | 'period_printed' | 'first_sitting_date'
>): string[] {
  if (period_printed !== null) {
    return [BUDGET_PERIOD_TEMPLATE.replace(BUDGET_PERIOD_SLOT, period_printed)]
  }
  if (getSittingYear(first_sitting_date) >= financial_year) return []
  return [
    BUDGET_YEAR_COVERED_TEMPLATE.replace(
      BUDGET_YEAR_SLOT,
      String(financial_year)
    ),
  ]
}

// One line for each paper the totals print, shown as first printed. A paper
// that holds only the Development Estimates says so, and any other is the
// Estimates paper.
export function formatBudgetPapers(totals: BudgetTotalData[]): string[] {
  const paperKeyToPaperAndSides = new Map<
    string,
    { paper: string; sides: BudgetTotalData['side'][] }
  >()
  for (const { paper_printed, side } of totals) {
    if (paper_printed === null) continue
    const paperKey = paper_printed.replace(
      BUDGET_PAPER_IGNORED_CHARACTERS_PATTERN,
      ''
    )
    const paperAndSides = paperKeyToPaperAndSides.get(paperKey) ?? {
      paper: paper_printed,
      sides: [],
    }
    paperAndSides.sides.push(side)
    paperKeyToPaperAndSides.set(paperKey, paperAndSides)
  }
  return [...paperKeyToPaperAndSides.values()].map(({ paper, sides }) => {
    const isDevelopmentOnly = sides.every((side) => side === 'DEVELOPMENT')
    return BUDGET_PAPER_TEMPLATE.replace(
      BUDGET_ESTIMATES_SLOT,
      isDevelopmentOnly
        ? BUDGET_DEVELOPMENT_ESTIMATES_LABEL
        : BUDGET_ESTIMATES_LABEL
    ).replace(BUDGET_PAPER_SLOT, paper)
  })
}

export function isBudgetNotFoundError(error: Error | null): boolean {
  if (!(error instanceof ApiError)) return false
  return hasApiErrorCode(error.body, BUDGET_NOT_FOUND_ERROR_CODE)
}
