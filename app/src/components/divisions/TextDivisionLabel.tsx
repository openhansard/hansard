import type { DivisionData } from '@/api/divisions/getAllDivisions'
import { SheetDivisionVotes } from '@/components/divisions/SheetDivisionVotes'

interface TextDivisionLabelProps {
  division: DivisionData
  label: string
}

export function TextDivisionLabel({ division, label }: TextDivisionLabelProps) {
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
