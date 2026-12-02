import type { ReportBillActData } from '@/api/reports/getReport'
import { ENTITY_LINK_CLASS_NAME } from '@/constants/constants'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'

interface ListTimelineActsProps {
  acts: ReportBillActData[]
}

export function ListTimelineActs({ acts }: ListTimelineActsProps) {
  return (
    <ul className="px-1 pb-1">
      {acts.map((act) => (
        <li
          key={act.sso_code}
          className="border-separator border-b text-sm last:border-b-0"
        >
          <Link
            to="/acts/$ssoCode"
            params={{ ssoCode: act.sso_code }}
            className={cn(
              ENTITY_LINK_CLASS_NAME,
              'block px-3 py-2 break-words'
            )}
          >
            {act.title}
          </Link>
        </li>
      ))}
    </ul>
  )
}
