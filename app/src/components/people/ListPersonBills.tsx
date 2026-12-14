import { VISITED_LINK_CLASS_NAME } from '@/constants/constants'
import type { MemberTimelineBill } from '@/lib/memberTimeline'
import { formatPersonBillDates } from '@/lib/memberTimeline'
import { Link } from '@tanstack/react-router'

interface ListPersonBillsProps {
  bills: MemberTimelineBill[]
}

export function ListPersonBills({ bills }: ListPersonBillsProps) {
  return (
    <ol className="list-disc space-y-2 pl-5 text-sm">
      {bills.map(({ bill, firstReport }) => (
        <li key={bill.bill_key}>
          <Link
            to="/reports/$reportSlug"
            params={{ reportSlug: firstReport.report_slug }}
            className={VISITED_LINK_CLASS_NAME}
          >
            {bill.title}
          </Link>
          <span className="text-muted-foreground ml-3">
            {formatPersonBillDates(bill.reports)}
          </span>
        </li>
      ))}
    </ol>
  )
}
