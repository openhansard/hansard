import type { BudgetOfficeHolderData } from '@/api/budgets/getBudgetHead'
import { ListBudgetEntries } from '@/components/budgets/ListBudgetEntries'
import { RowBudgetEntry } from '@/components/budgets/RowBudgetEntry'
import { TextBudgetSpeakerName } from '@/components/budgets/TextBudgetSpeakerName'
import {
  BUDGET_HEAD_LIST_CLASS_NAME,
  BUDGET_OFFICE_HOLDERS_HEADING,
  BUDGET_OFFICE_HOLDERS_HEADING_ID,
} from '@/constants/budgets/constants'

interface ListBudgetOfficeHoldersProps {
  officeHolders: BudgetOfficeHolderData[]
}

export function ListBudgetOfficeHolders({
  officeHolders,
}: ListBudgetOfficeHoldersProps) {
  if (officeHolders.length === 0) return null

  return (
    <ListBudgetEntries
      headingId={BUDGET_OFFICE_HOLDERS_HEADING_ID}
      heading={BUDGET_OFFICE_HOLDERS_HEADING}
      listClassName={BUDGET_HEAD_LIST_CLASS_NAME}
    >
      {officeHolders.map((officeHolder) => (
        <RowBudgetEntry
          key={`${officeHolder.person_id} ${officeHolder.name}`}
          title={
            <p>
              <TextBudgetSpeakerName speaker={officeHolder} />
            </p>
          }
        >
          {officeHolder.office_printed}
        </RowBudgetEntry>
      ))}
    </ListBudgetEntries>
  )
}
