import type { ActSummaryData } from '@/api/acts/getAllActs'
import { NoticeCountActs } from '@/components/acts/NoticeCountActs'
import { ENTITY_LINK_CLASS_NAME } from '@/constants/constants'
import { Link } from '@tanstack/react-router'

export interface ActListItem {
  act: ActSummaryData
  isCodeMatch: boolean
}

interface ListActsProps {
  items: ActListItem[]
}

export function ListActs({ items }: ListActsProps) {
  return (
    <div className="space-y-2">
      <NoticeCountActs count={items.length} />
      <ul>
        {items.map(({ act, isCodeMatch }) => (
          <li
            key={act.sso_code}
            className="border-separator border-b py-2 last:border-b-0"
          >
            <Link
              to="/acts/$ssoCode"
              params={{ ssoCode: act.sso_code }}
              className={ENTITY_LINK_CLASS_NAME}
            >
              {act.title}
            </Link>
            {isCodeMatch && (
              <p className="text-muted-foreground text-sm">
                Code {act.sso_code}
              </p>
            )}
          </li>
        ))}
      </ul>
    </div>
  )
}
