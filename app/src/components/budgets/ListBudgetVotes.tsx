import type { BudgetVoteData } from '@/api/budgets/getBudgetHead'
import { ListBudgetEntries } from '@/components/budgets/ListBudgetEntries'
import { RowBudgetEntry } from '@/components/budgets/RowBudgetEntry'
import { TextBudgetEstimatesLabel } from '@/components/budgets/TextBudgetEstimatesLabel'
import {
  BUDGET_HEAD_LIST_CLASS_NAME,
  BUDGET_HEAD_SLOT,
  BUDGET_MISPRINTED_FIGURE_NOTE,
  BUDGET_SUMS_HEADING,
  BUDGET_SUM_HEADING,
  BUDGET_VOTES_HEADING_ID,
  BUDGET_WRONG_HEAD_TEMPLATE,
  BUDGET_ZERO_HEAD_PRINTED,
  BUDGET_ZERO_HEAD_TEXT,
} from '@/constants/budgets/constants'

interface ListBudgetVotesProps {
  votes: BudgetVoteData[]
}

export function ListBudgetVotes({ votes }: ListBudgetVotesProps) {
  if (votes.length === 0) return null

  return (
    <ListBudgetEntries
      headingId={BUDGET_VOTES_HEADING_ID}
      heading={votes.length === 1 ? BUDGET_SUM_HEADING : BUDGET_SUMS_HEADING}
      listClassName={BUDGET_HEAD_LIST_CLASS_NAME}
    >
      {votes.map((vote) => (
        <RowBudgetEntry
          key={`${vote.side} ${vote.amount_printed}`}
          title={
            <p>
              <TextBudgetEstimatesLabel side={vote.side} />
            </p>
          }
        >
          <p>{vote.amount_printed}</p>
          {vote.is_figure_misprinted && <p>{BUDGET_MISPRINTED_FIGURE_NOTE}</p>}
          {vote.head_printed !== null && (
            <p>
              {BUDGET_WRONG_HEAD_TEMPLATE.replace(
                BUDGET_HEAD_SLOT,
                vote.head_printed === BUDGET_ZERO_HEAD_PRINTED
                  ? BUDGET_ZERO_HEAD_TEXT
                  : vote.head_printed
              )}
            </p>
          )}
        </RowBudgetEntry>
      ))}
    </ListBudgetEntries>
  )
}
