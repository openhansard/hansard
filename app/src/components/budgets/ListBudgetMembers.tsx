import type { BudgetHeadSpeakerData } from '@/api/budgets/getBudgetHead'
import { ListBudgetEntries } from '@/components/budgets/ListBudgetEntries'
import { RowBudgetEntry } from '@/components/budgets/RowBudgetEntry'
import { TextBudgetSpeakerName } from '@/components/budgets/TextBudgetSpeakerName'
import {
  BUDGET_HEAD_LIST_CLASS_NAME,
  BUDGET_MEMBERS_HEADING,
  BUDGET_MEMBERS_HEADING_ID,
} from '@/constants/budgets/constants'

interface ListBudgetMembersProps {
  members: BudgetHeadSpeakerData[]
}

export function ListBudgetMembers({ members }: ListBudgetMembersProps) {
  if (members.length === 0) return null

  return (
    <ListBudgetEntries
      headingId={BUDGET_MEMBERS_HEADING_ID}
      heading={BUDGET_MEMBERS_HEADING}
      listClassName={BUDGET_HEAD_LIST_CLASS_NAME}
    >
      {members.map((member) => (
        <RowBudgetEntry
          key={`${member.person_id} ${member.name}`}
          title={
            <p>
              <TextBudgetSpeakerName speaker={member} />
            </p>
          }
        />
      ))}
    </ListBudgetEntries>
  )
}
