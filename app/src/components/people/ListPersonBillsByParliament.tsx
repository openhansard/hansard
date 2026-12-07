import type { LegislativeAssemblyData } from '@/api/parliaments/getAllParliaments'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { ListPersonBills } from '@/components/people/ListPersonBills'
import { formatMembershipParliament } from '@/lib/format'
import { getOfficeChartColumnKey } from '@/lib/officeChart'
import type { PersonBillGroup } from '@/lib/personBills'
import { getPersonBillsAnchorId } from '@/lib/personBills'
import { FileText } from 'lucide-react'

interface ListPersonBillsByParliamentProps {
  groups: PersonBillGroup[]
  legislativeAssemblies: LegislativeAssemblyData[]
  personName: string
}

export function ListPersonBillsByParliament({
  groups,
  legislativeAssemblies,
  personName,
}: ListPersonBillsByParliamentProps) {
  if (groups.length === 0) {
    return (
      <NoticeEmpty
        icon={FileText}
        title="No Bills found"
        description={`The archive has no Bills that ${personName} spoke on.`}
        level="h3"
      />
    )
  }

  return (
    <div className="space-y-8">
      {groups.map((group) => (
        <div
          key={getOfficeChartColumnKey(
            group.parliamentNumber,
            group.legislativeAssemblyElectionYear
          )}
          className="space-y-2"
        >
          <HeadingSection
            id={getPersonBillsAnchorId(
              group.parliamentNumber,
              group.legislativeAssemblyElectionYear
            )}
            name={formatMembershipParliament(
              {
                parliament_number: group.parliamentNumber,
                legislative_assembly_election_year:
                  group.legislativeAssemblyElectionYear,
              },
              legislativeAssemblies
            )}
            headingClassName="font-serif text-lg lg:text-xl"
            level="h3"
          />
          <ListPersonBills bills={group.bills} />
        </div>
      ))}
    </div>
  )
}
