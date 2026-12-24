import type {
  LegislativeAssemblyData,
  ParliamentData,
} from '@/api/parliaments/getAllParliaments'
import { SelectContent, SelectGroup, SelectItem } from '@/components/ui/select'
import {
  FILTER_ALL,
  LEGISLATIVE_ASSEMBLY_LABEL,
  LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER,
} from '@/constants/constants'
import {
  formatLegislativeAssembly,
  formatParliament,
  formatParliamentOption,
} from '@/lib/format'
import { formatLegislativeAssemblyOption } from '@/lib/legislativeAssemblies'
import type { ReactNode } from 'react'

interface SelectContentParliamentProps {
  parliaments: ParliamentData[]
  parliamentNumbers: number[]
  legislativeAssemblies: LegislativeAssemblyData[]
  children?: ReactNode
}

export function SelectContentParliament({
  parliaments,
  parliamentNumbers,
  legislativeAssemblies,
  children,
}: SelectContentParliamentProps) {
  const numberedParliaments = parliamentNumbers
    .filter(
      (parliamentNumber) =>
        parliamentNumber !== LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER
    )
    .sort((first, second) => second - first)
  // NOTE: a chosen term stays listed when the other filters rule the Assembly out, so its group stays with it
  const isLegislativeAssemblyListed =
    parliamentNumbers.includes(LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER) ||
    legislativeAssemblies.length > 0
  const newestFirstAssemblies = [...legislativeAssemblies].sort(
    (first, second) => second.election_year - first.election_year
  )

  function renderParliament(parliamentNumber: number) {
    const parliament = parliaments.find(
      (candidate) => candidate.parliament_number === parliamentNumber
    )
    return (
      <SelectItem key={parliamentNumber} value={String(parliamentNumber)}>
        {parliament === undefined
          ? formatParliament(parliamentNumber)
          : formatParliamentOption(parliament)}
      </SelectItem>
    )
  }

  return (
    <SelectContent>
      <SelectItem value={FILTER_ALL}>All Parliaments</SelectItem>
      {children}
      {numberedParliaments.map(renderParliament)}
      {isLegislativeAssemblyListed && (
        <SelectGroup aria-label={LEGISLATIVE_ASSEMBLY_LABEL}>
          {renderParliament(LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER)}
          {newestFirstAssemblies.map((legislativeAssembly) => (
            <SelectItem
              key={legislativeAssembly.election_year}
              value={formatLegislativeAssemblyOption(
                legislativeAssembly.election_year
              )}
              className="pl-6"
            >
              {formatLegislativeAssembly(legislativeAssembly)}
            </SelectItem>
          ))}
        </SelectGroup>
      )}
    </SelectContent>
  )
}
