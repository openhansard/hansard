import type { BudgetDebateData, BudgetTotalData } from '@/api/budgets/getBudget'

export interface BudgetHeadSpeakerData {
  person_id: number | null
  person_slug: string
  name: string
}

export interface BudgetSubjectData {
  title: string
  report_slug: string
  speech_ordinal: number
  anchor: string
}

export interface BudgetSubjectRaiserData extends BudgetHeadSpeakerData {
  subjects: BudgetSubjectData[]
}

export interface BudgetOfficeHolderData extends BudgetHeadSpeakerData {
  office_printed: string
}

export interface BudgetVoteData {
  side: BudgetTotalData['side']
  amount_printed: string
  head_printed: string | null
  is_figure_misprinted: boolean
}

export interface BudgetHeadMinistryData {
  slug: string
  name: string
}

export interface GetBudgetHeadResponse {
  financial_year: number
  head_code: string
  head_printed: string
  body_printed: string | null
  ministries: BudgetHeadMinistryData[]
  debates: BudgetDebateData[]
  subject_raisers: BudgetSubjectRaiserData[]
  office_holders: BudgetOfficeHolderData[]
  members: BudgetHeadSpeakerData[]
  votes: BudgetVoteData[]
}
