import type { LegislativeAssemblyData } from '@/api/parliaments/getAllParliaments'
import { HeadingSection } from '@/components/layout/HeadingSection'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { ListPutForwardRuns } from '@/components/people/ListPutForwardRuns'
import { TextPutForwardScopeNote } from '@/components/people/TextPutForwardScopeNote'
import {
  PUT_FORWARD_EMPTY_DESCRIPTION,
  PUT_FORWARD_EMPTY_TITLE,
  PUT_FORWARD_NAME_SLOT,
} from '@/constants/putForward/constants'
import { formatMembershipParliament } from '@/lib/format'
import { getOfficeChartColumnKey } from '@/lib/officeChart'
import type { PutForwardParliamentGroup } from '@/lib/personPutForward'
import { getPutForwardAnchorId } from '@/lib/personPutForward'
import { FileText } from 'lucide-react'

interface ListPersonPutForwardByParliamentProps {
  groups: PutForwardParliamentGroup[]
  legislativeAssemblies: LegislativeAssemblyData[]
  personName: string
}

export function ListPersonPutForwardByParliament({
  groups,
  legislativeAssemblies,
  personName,
}: ListPersonPutForwardByParliamentProps) {
  function renderGroups() {
    if (groups.length === 0) {
      return (
        <NoticeEmpty
          icon={FileText}
          title={PUT_FORWARD_EMPTY_TITLE}
          description={PUT_FORWARD_EMPTY_DESCRIPTION.replace(
            PUT_FORWARD_NAME_SLOT,
            personName
          )}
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
              id={getPutForwardAnchorId(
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
            <ListPutForwardRuns runs={group.runs} />
          </div>
        ))}
      </div>
    )
  }

  return (
    <div className="space-y-4">
      <TextPutForwardScopeNote />
      {renderGroups()}
    </div>
  )
}
