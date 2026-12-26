import type { DivisionData } from '@/api/divisions/getAllDivisions'
import { TableVotes } from '@/components/divisions/TableVotes'
import { TextDivisionLabel } from '@/components/divisions/TextDivisionLabel'
import { groupDivisionsByReport } from '@/lib/divisionRows'
import { useMemo } from 'react'

interface TableDivisionsProps {
  divisions: DivisionData[]
}

const COLUMNS = [
  { label: 'Ayes', narrowClassName: 'w-10', wideClassName: 'w-10' },
  { label: 'Noes', narrowClassName: 'w-14', wideClassName: 'w-14' },
  {
    label: 'Abstentions',
    narrowLabel: 'Abst.',
    narrowClassName: 'w-14',
    wideClassName: 'w-26',
  },
]

export function TableDivisions({ divisions }: TableDivisionsProps) {
  const groups = useMemo(
    () =>
      groupDivisionsByReport(divisions).map(({ rows }) => ({
        report: rows[0].division,
        rows: rows.map((row) => ({
          key: row.division.id,
          label: (
            <TextDivisionLabel division={row.division} label={row.label} />
          ),
          cells: [
            row.division.ayes,
            row.division.noes,
            row.division.abstentions,
          ],
        })),
      })),
    [divisions]
  )

  return <TableVotes groups={groups} columns={COLUMNS} />
}
