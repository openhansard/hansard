import type { DivisionData } from '@/api/divisions/getAllDivisions'
import { TableDivisions } from '@/components/divisions/TableDivisions'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { formatParliament } from '@/lib/format'
import { useMemo } from 'react'

interface ListDivisionsByParliamentProps {
  divisions: DivisionData[]
  sectionId?: string
}

interface DivisionGroup {
  parliamentNumber: number
  divisions: DivisionData[]
}

function groupDivisionsByParliament(
  divisions: DivisionData[]
): DivisionGroup[] {
  const groups: DivisionGroup[] = []
  for (const division of divisions) {
    const lastGroup: DivisionGroup | undefined = groups[groups.length - 1]
    if (lastGroup?.parliamentNumber === division.parliament_number) {
      lastGroup.divisions.push(division)
    } else {
      groups.push({
        parliamentNumber: division.parliament_number,
        divisions: [division],
      })
    }
  }
  return groups
}

export function ListDivisionsByParliament({
  divisions,
  sectionId,
}: ListDivisionsByParliamentProps) {
  const groups = useMemo(
    () => groupDivisionsByParliament(divisions),
    [divisions]
  )

  return (
    <div className="space-y-8">
      {groups.map((group) => (
        <div key={group.parliamentNumber} className="space-y-2">
          <HeadingSection
            id={
              sectionId === undefined
                ? `parliament-${group.parliamentNumber}`
                : `${sectionId}-parliament-${group.parliamentNumber}`
            }
            name={formatParliament(group.parliamentNumber)}
            level={sectionId === undefined ? 'h2' : 'h3'}
            headingClassName="font-serif text-lg lg:text-xl"
          />
          <TableDivisions divisions={group.divisions} />
        </div>
      ))}
    </div>
  )
}
