import { BadgeBudgetDebate } from '@/components/people/BadgeBudgetDebate'
import { VISITED_EMPHASISED_LINK_CLASS_NAME } from '@/constants/constants'
import type { MemberTimelineBill } from '@/lib/memberTimeline'
import {
  formatPersonBillDates,
  formatPersonBillParagraphCount,
  isEveryPersonBillReportBudgetDebate,
} from '@/lib/memberTimeline'
import { Link } from '@tanstack/react-router'

interface ListPersonBillsProps {
  bills: MemberTimelineBill[]
}

export function ListPersonBills({ bills }: ListPersonBillsProps) {
  return (
    <ul>
      {bills.map(({ bill, firstReport }) => (
        <li
          key={bill.bill_key}
          className="border-separator flex flex-col gap-1 border-b py-3 last:border-b-0"
        >
          <Link
            to="/reports/$reportSlug"
            params={{ reportSlug: firstReport.report_slug }}
            className={VISITED_EMPHASISED_LINK_CLASS_NAME}
          >
            {bill.title}
          </Link>
          <span className="text-muted-foreground flex flex-wrap items-center gap-x-3 gap-y-1 text-sm">
            <span>{formatPersonBillDates(bill.reports)}</span>
            <span>{formatPersonBillParagraphCount(bill)}</span>
            {isEveryPersonBillReportBudgetDebate(bill) && <BadgeBudgetDebate />}
          </span>
        </li>
      ))}
    </ul>
  )
}
