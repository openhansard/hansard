export interface SittingChamberTitleData {
  report_slug: string
  title: string
}

export interface SittingData {
  sitting_date: string
  parliament_number: number
  legislative_assembly_election_year: number | null
  volume_number: number
  sitting_number: number | null
  session_number: number | null
  report_count: number
  written_answer_count: number
  written_statement_count: number
  chamber_titles: SittingChamberTitleData[]
}

export interface GetAllSittingsResponse {
  sittings: SittingData[]
}
