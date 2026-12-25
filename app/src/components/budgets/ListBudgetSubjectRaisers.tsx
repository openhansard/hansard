import type { BudgetSubjectRaiserData } from '@/api/budgets/getBudgetHead'
import { LinkBudgetReport } from '@/components/budgets/LinkBudgetReport'
import { ListBudgetEntries } from '@/components/budgets/ListBudgetEntries'
import { RowBudgetEntry } from '@/components/budgets/RowBudgetEntry'
import { TextBudgetSpeakerName } from '@/components/budgets/TextBudgetSpeakerName'
import {
  BUDGET_HEAD_LIST_CLASS_NAME,
  BUDGET_SUBJECT_RAISERS_HEADING,
  BUDGET_SUBJECT_RAISERS_HEADING_ID,
} from '@/constants/budgets/constants'

interface ListBudgetSubjectRaisersProps {
  raisers: BudgetSubjectRaiserData[]
}

export function ListBudgetSubjectRaisers({
  raisers,
}: ListBudgetSubjectRaisersProps) {
  if (raisers.length === 0) return null

  return (
    <ListBudgetEntries
      headingId={BUDGET_SUBJECT_RAISERS_HEADING_ID}
      heading={BUDGET_SUBJECT_RAISERS_HEADING}
      listClassName={BUDGET_HEAD_LIST_CLASS_NAME}
    >
      {raisers.map((raiser) => (
        <RowBudgetEntry
          key={`${raiser.person_id} ${raiser.name}`}
          title={
            <p>
              <TextBudgetSpeakerName speaker={raiser} />
            </p>
          }
        >
          <ul>
            {raiser.subjects.map((subject) => (
              <li key={`${subject.report_slug} ${subject.speech_ordinal}`}>
                <LinkBudgetReport
                  reportSlug={subject.report_slug}
                  search={{ s: subject.speech_ordinal, q: subject.anchor }}
                  className="block py-1"
                >
                  {subject.title}
                </LinkBudgetReport>
              </li>
            ))}
          </ul>
        </RowBudgetEntry>
      ))}
    </ListBudgetEntries>
  )
}
