import type { ActSummaryData } from '@/api/acts/getAllActs'
import { NoticeCountActs } from '@/components/acts/NoticeCountActs'
import { ENTITY_LINK_CLASS_NAME } from '@/constants/constants'
import { Link } from '@tanstack/react-router'

export interface ActListItem {
  act: ActSummaryData
  isCodeMatch: boolean
  isTitleShared: boolean
}

interface ListActsProps {
  items: ActListItem[]
  repealedCount?: number
  note?: string
}

export function ListActs({ items, repealedCount, note }: ListActsProps) {
  return (
    <div className="space-y-2">
      <NoticeCountActs count={items.length} repealedCount={repealedCount} />
      <ul>
        {items.map(({ act, isCodeMatch, isTitleShared }) => (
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
            {(isCodeMatch || isTitleShared) && (
              <p className="text-muted-foreground text-sm">
                Code {act.sso_code}
              </p>
            )}
          </li>
        ))}
        {note && (
          <li className="border-separator border-b py-2 last:border-b-0">
            <p className="text-muted-foreground text-sm">{note}</p>
          </li>
        )}
      </ul>
    </div>
  )
}
