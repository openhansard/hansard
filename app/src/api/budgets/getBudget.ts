import type { BillStage } from '@/constants/bills/enums'

export interface BudgetStatementData {
  title: string
  reports: BudgetDebateData[]
}

export interface BudgetVoteOnAccountData {
  reports: BudgetDebateData[]
}

export interface BudgetDebateData {
  report_slug: string
  sitting_date: string
}

export interface BudgetHeadData {
  head_code: string | null
  body_printed: string | null
  head_printed: string | null
  debates: BudgetDebateData[]
}

export interface BudgetUnnamedHeadsData {
  report_slug: string
  heads_printed: string[]
  sitting_date: string
}

export interface BudgetHeadSectionData {
  side: 'MAIN' | 'DEVELOPMENT' | null
  heads: BudgetHeadData[]
  unnamed: BudgetUnnamedHeadsData[]
}

export interface BudgetTotalData {
  side: 'MAIN' | 'DEVELOPMENT' | null
  amount_printed: string
  paper_printed: string | null
  report_slug: string
  wording_printed: string | null
}

export interface BudgetSupplyBillData {
  report_slug: string
  title: string
  stages: BillStage[]
  sitting_date: string
}

export interface GetBudgetResponse {
  financial_year: number
  period_printed: string | null
  first_sitting_date: string
  previous_financial_year: number | null
  next_financial_year: number | null
  statements: BudgetStatementData[]
  vote_on_account: BudgetVoteOnAccountData | null
  head_sections: BudgetHeadSectionData[]
  totals: BudgetTotalData[]
  supply_bill: BudgetSupplyBillData[]
  statement_in_bill_reading: BudgetDebateData | null
}
