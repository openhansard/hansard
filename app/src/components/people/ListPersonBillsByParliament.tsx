import { HeadingSection } from '@/components/layout/HeadingSection'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { ListPersonBills } from '@/components/people/ListPersonBills'
import { formatParliament } from '@/lib/format'
import type { PersonBillGroup } from '@/lib/personBills'
import { getPersonBillsAnchorId } from '@/lib/personBills'
import { FileText } from 'lucide-react'

interface ListPersonBillsByParliamentProps {
  groups: PersonBillGroup[]
  personName: string
}

export function ListPersonBillsByParliament({
  groups,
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
        <div key={group.parliamentNumber} className="space-y-2">
          <HeadingSection
            id={getPersonBillsAnchorId(group.parliamentNumber)}
            name={formatParliament(group.parliamentNumber)}
            headingClassName="font-serif text-lg lg:text-xl"
            level="h3"
          />
          <ListPersonBills bills={group.bills} />
        </div>
      ))}
    </div>
  )
}
