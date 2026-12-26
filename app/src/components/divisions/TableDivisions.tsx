import type { DivisionData } from '@/api/divisions/getAllDivisions'
import { SheetDivisionVotes } from '@/components/divisions/SheetDivisionVotes'
import { TableVotes } from '@/components/divisions/TableVotes'
import {
  groupDivisionsByReport,
  type DivisionTableRow,
} from '@/lib/divisionRows'
import { useMemo } from 'react'

interface TableDivisionsProps {
  divisions: DivisionData[]
}

const COUNT_HEADS = [
  { label: 'Ayes', narrowClassName: 'w-10', wideClassName: 'w-10' },
  { label: 'Noes', narrowClassName: 'w-14', wideClassName: 'w-14' },
  {
    label: 'Abstentions',
    narrowLabel: 'Abst.',
    narrowClassName: 'w-14',
    wideClassName: 'w-26',
  },
]

function renderLabel({ division, label }: DivisionTableRow) {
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

export function TableDivisions({ divisions }: TableDivisionsProps) {
  const groups = useMemo(
    () =>
      groupDivisionsByReport(divisions).map(({ rows }) => ({
        report: rows[0].division,
        rows: rows.map((row) => ({
          key: row.division.id,
          label: renderLabel(row),
          counts: [
            row.division.ayes,
            row.division.noes,
            row.division.abstentions,
          ],
        })),
      })),
    [divisions]
  )

  return <TableVotes groups={groups} countHeads={COUNT_HEADS} />
}
