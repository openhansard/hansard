import type {
  DatePrecision,
  PersonNameSpellingKind,
} from '@/constants/people/enums'

export interface PartyAffiliationSourceReportData {
  report_slug: string
  sitting_date: string
}

export interface PartyAffiliationData {
  party: string
  started_on: string
  started_on_precision: DatePrecision
  is_started_on_upper_bound: boolean
  event: string
  source_url: string | null
  source_report: PartyAffiliationSourceReportData | null
}

export interface PersonNameSpellingData {
  spelling: string
  kind: PersonNameSpellingKind
  note: string
}

export interface SpellingNoteSegment {
  text: string
  url?: string
}

export interface PartyNote {
  number: number
  partyAffiliations: PartyAffiliationData[]
}

export interface HandAliasSource {
  url: string
  title: string
}

export interface HandAliasNote {
  sittingDate: string
  printedName: string
  sources: HandAliasSource[]
  question?: HandAliasQuestion
}

export interface HandAliasQuestion {
  reportSlug: string
  identification: string
}

export interface SeatNote {
  parliamentNumber: number
  vacatedOn: string
  status: string
  event: string
  sourceReportSlug: string
}

export interface AssemblyNote {
  id: string
  number: number
  text: string
  rowKeys: string[]
}
