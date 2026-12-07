import type { LegislativeAssemblyData } from '@/api/parliaments/getAllParliaments'

export function findLegislativeAssembly(
  legislativeAssemblies: LegislativeAssemblyData[],
  electionYear: number
): LegislativeAssemblyData | undefined {
  return legislativeAssemblies.find(
    (legislativeAssembly) => legislativeAssembly.election_year === electionYear
  )
}

export function getLegislativeAssemblyByDate(
  legislativeAssemblies: LegislativeAssemblyData[],
  sittingDate: string
): LegislativeAssemblyData | undefined {
  return legislativeAssemblies.find(
    (legislativeAssembly) =>
      legislativeAssembly.first_sitting_date <= sittingDate &&
      sittingDate <= legislativeAssembly.last_sitting_date
  )
}

export function findLegislativeAssemblyByDateRange(
  legislativeAssemblies: LegislativeAssemblyData[],
  from: string | undefined,
  to: string | undefined
): LegislativeAssemblyData | undefined {
  return legislativeAssemblies.find(
    (legislativeAssembly) =>
      legislativeAssembly.first_sitting_date === from &&
      legislativeAssembly.last_sitting_date === to
  )
}
