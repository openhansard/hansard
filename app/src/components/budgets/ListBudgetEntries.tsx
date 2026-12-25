import { HeadingSection } from '@/components/layout/HeadingSection'
import {
  BUDGET_HEADING_CLASS_NAME,
  BUDGET_LIST_CLASS_NAME,
} from '@/constants/budgets/constants'
import { cn } from '@/lib/utils'
import type { ReactNode } from 'react'

interface ListBudgetEntriesProps {
  headingId: string
  heading: string
  headingContent?: ReactNode
  children: ReactNode
}

export function ListBudgetEntries({
  headingId,
  heading,
  headingContent,
  children,
}: ListBudgetEntriesProps) {
  return (
    <section aria-labelledby={headingId} className="space-y-2">
      <HeadingSection
        id={headingId}
        name={heading}
        headingClassName={BUDGET_HEADING_CLASS_NAME}
      >
        {headingContent}
      </HeadingSection>
      <ul className={cn(BUDGET_LIST_CLASS_NAME, 'text-sm leading-6')}>
        {children}
      </ul>
    </section>
  )
}
