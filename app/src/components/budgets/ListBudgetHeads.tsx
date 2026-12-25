import type {
  BudgetHeadData,
  BudgetHeadSectionData,
  BudgetVoteOnAccountData,
} from '@/api/budgets/getBudget'
import { ListBudgetEntries } from '@/components/budgets/ListBudgetEntries'
import { RowBudgetEntry } from '@/components/budgets/RowBudgetEntry'
import { TextBudgetDebateLinks } from '@/components/budgets/TextBudgetDebateLinks'
import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import {
  BUDGET_COMMITTEE_DEFINITION,
  BUDGET_COMMITTEE_HEADING,
  BUDGET_COMMITTEE_HEADING_IDS,
  BUDGET_DATE_SLOT,
  BUDGET_DEVELOPMENT_ESTIMATES_LABEL,
  BUDGET_ESTIMATES_LABEL,
  BUDGET_VOTE_ON_ACCOUNT_DEFINITION,
  BUDGET_VOTE_ON_ACCOUNT_LABEL,
  BUDGET_WITHOUT_DEBATE_TEMPLATE,
} from '@/constants/budgets/constants'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { formatBudgetHeads, getBudgetHeadParams } from '@/lib/budget'
import { Link } from '@tanstack/react-router'

interface ListBudgetHeadsProps {
  sections: BudgetHeadSectionData[]
  voteOnAccount: BudgetVoteOnAccountData | null
  financialYear: number
}

function RowBudgetHead({
  head,
  financialYear,
}: {
  head: BudgetHeadData
  financialYear: number
}) {
  const headLabel =
    head.head_printed === null ? null : formatBudgetHeads([head.head_printed])
  const rowName = [head.body_printed, headLabel].filter(Boolean).join(', ')
  const headName = head.body_printed ?? headLabel
  const headParams = getBudgetHeadParams(financialYear, head.head_code)

  return (
    <RowBudgetEntry
      title={
        <p>
          {headParams === undefined ? (
            headName
          ) : (
            <Link
              to="/budgets/$year/head-{$code}"
              params={headParams}
              aria-label={rowName}
              className={UNDERLINED_LINK_CLASS_NAME}
            >
              {headName}
            </Link>
          )}
        </p>
      }
    >
      {head.body_printed !== null && headLabel !== null && `${headLabel}, `}
      <TextBudgetDebateLinks debates={head.debates} rowName={rowName} />
    </RowBudgetEntry>
  )
}

function RowVoteOnAccount({
  voteOnAccount,
}: {
  voteOnAccount: BudgetVoteOnAccountData
}) {
  return (
    <RowBudgetEntry
      title={
        <p>
          <PopoverDefinition
            definition={BUDGET_VOTE_ON_ACCOUNT_DEFINITION}
            className={DEFINED_TERM_CLASS_NAME}
          >
            {BUDGET_VOTE_ON_ACCOUNT_LABEL}
          </PopoverDefinition>
        </p>
      }
    >
      <TextBudgetDebateLinks
        debates={voteOnAccount.reports}
        rowName={BUDGET_VOTE_ON_ACCOUNT_LABEL}
      />
    </RowBudgetEntry>
  )
}

export function ListBudgetHeads({
  sections,
  voteOnAccount,
  financialYear,
}: ListBudgetHeadsProps) {
  // A year still sitting can hold its vote on account before any head debate
  const shownSections: BudgetHeadSectionData[] =
    sections.length === 0 && voteOnAccount !== null
      ? [{ side: null, heads: [], unnamed: [] }]
      : sections
  const [beforeDate, afterDate] =
    BUDGET_WITHOUT_DEBATE_TEMPLATE.split(BUDGET_DATE_SLOT)

  return shownSections.map((section, sectionIndex) => {
    // Beside the Development Estimates, the other list is plain Estimates
    const estimatesLabel =
      section.side === 'DEVELOPMENT'
        ? BUDGET_DEVELOPMENT_ESTIMATES_LABEL
        : BUDGET_ESTIMATES_LABEL
    const sideSuffix = shownSections.length > 1 ? `, ${estimatesLabel}` : ''
    return (
      <ListBudgetEntries
        key={section.side}
        headingId={BUDGET_COMMITTEE_HEADING_IDS[sectionIndex]}
        heading={`${BUDGET_COMMITTEE_HEADING}${sideSuffix}`}
        headingContent={
          sectionIndex === 0 ? (
            <>
              <PopoverDefinition
                definition={BUDGET_COMMITTEE_DEFINITION}
                className={DEFINED_TERM_CLASS_NAME}
              >
                {BUDGET_COMMITTEE_HEADING}
              </PopoverDefinition>
              {sideSuffix}
            </>
          ) : undefined
        }
      >
        {sectionIndex === 0 && voteOnAccount !== null && (
          <RowVoteOnAccount voteOnAccount={voteOnAccount} />
        )}
        {section.heads.map((head) => (
          <RowBudgetHead
            key={head.debates[0].report_slug}
            head={head}
            financialYear={financialYear}
          />
        ))}
        {section.unnamed.map((unnamed) => {
          const headsLabel = formatBudgetHeads(unnamed.heads_printed)
          return (
            <RowBudgetEntry
              key={unnamed.report_slug}
              title={<p>{headsLabel}</p>}
            >
              {beforeDate}
              <TextBudgetDebateLinks debates={[unnamed]} rowName={headsLabel} />
              {afterDate}
            </RowBudgetEntry>
          )
        })}
      </ListBudgetEntries>
    )
  })
}
