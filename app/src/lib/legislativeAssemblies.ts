import type { LegislativeAssemblyData } from '@/api/parliaments/getAllParliaments'
import { ASSEMBLY_OPTION_PREFIX } from '@/constants/constants'

export function findLegislativeAssembly(
  legislativeAssemblies: LegislativeAssemblyData[],
  electionYear: number
): LegislativeAssemblyData | undefined {
  return legislativeAssemblies.find(
    (legislativeAssembly) => legislativeAssembly.election_year === electionYear
  )
}

export function findLegislativeAssemblyByDate(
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

export function formatLegislativeAssemblyOption(electionYear: number): string {
  return `${ASSEMBLY_OPTION_PREFIX}${electionYear}`
}

export function parseLegislativeAssemblyOption(
  optionValue: string
): number | undefined {
  if (!optionValue.startsWith(ASSEMBLY_OPTION_PREFIX)) return undefined
  const electionYear = Number(optionValue.slice(ASSEMBLY_OPTION_PREFIX.length))
  return Number.isInteger(electionYear) ? electionYear : undefined
}
