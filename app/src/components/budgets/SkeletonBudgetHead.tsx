import { SkeletonBudgetSection } from '@/components/budgets/SkeletonBudget'
import { SkeletonInline } from '@/components/layout/SkeletonInline'
import {
  BUDGET_FIRST_SUBJECTS_YEAR,
  BUDGET_HEAD_LIST_CLASS_NAME,
  BUDGET_MEMBERS_HEADING,
  BUDGET_OFFICE_HOLDERS_HEADING,
  BUDGET_SUBJECT_RAISERS_HEADING,
} from '@/constants/budgets/constants'

// A recent head has about 16 MPs with subjects, 6 office holders and 2 sums. An older head lists about 5 Members who spoke
const RAISER_ROW_COUNT = 15
const MEMBER_ROW_COUNT = 5
const OFFICE_HOLDER_ROW_COUNT = 6
const VOTE_ROW_COUNT = 2

interface SkeletonBudgetHeadProps {
  financialYear: number
}

export function SkeletonBudgetHead({ financialYear }: SkeletonBudgetHeadProps) {
  return (
    <div className="space-y-8">
      {financialYear >= BUDGET_FIRST_SUBJECTS_YEAR ? (
        <SkeletonBudgetSection
          heading={BUDGET_SUBJECT_RAISERS_HEADING}
          rowCount={RAISER_ROW_COUNT}
          listClassName={BUDGET_HEAD_LIST_CLASS_NAME}
        />
      ) : (
        <SkeletonBudgetSection
          heading={BUDGET_MEMBERS_HEADING}
          rowCount={MEMBER_ROW_COUNT}
          listClassName={BUDGET_HEAD_LIST_CLASS_NAME}
          hasDetail={false}
        />
      )}
      <SkeletonBudgetSection
        heading={BUDGET_OFFICE_HOLDERS_HEADING}
        rowCount={OFFICE_HOLDER_ROW_COUNT}
        listClassName={BUDGET_HEAD_LIST_CLASS_NAME}
      />
      <SkeletonBudgetSection
        heading={<SkeletonInline className="h-4 w-24" />}
        rowCount={VOTE_ROW_COUNT}
        listClassName={BUDGET_HEAD_LIST_CLASS_NAME}
      />
    </div>
  )
}
