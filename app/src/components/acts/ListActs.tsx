import type { ActSummaryData } from '@/api/acts/getAllActs'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { ENTITY_LINK_CLASS_NAME, NUMBER_LOCALE } from '@/constants/constants'
import { Link } from '@tanstack/react-router'
import { SearchX } from 'lucide-react'

export interface ActListItem {
  act: ActSummaryData
  isCodeMatch: boolean
}

interface ListActsProps {
  items: ActListItem[]
}

// NOTE: one status region holds the count or the empty notice, so a screen reader hears the change when the typed words stop matching.
export function ListActs({ items }: ListActsProps) {
  return (
    <div className="space-y-2">
      <div role="status">
        {items.length === 0 ? (
          <NoticeEmpty
            icon={SearchX}
            title="No Acts match"
            description="Try fewer words, a different spelling or the short code."
          />
        ) : (
          <p className="text-muted-foreground text-sm">
            {items.length.toLocaleString(NUMBER_LOCALE)}{' '}
            {items.length === 1 ? 'Act' : 'Acts'}
          </p>
        )}
      </div>
      <ul>
        {items.map(({ act, isCodeMatch }) => (
          <li
            key={act.sso_code}
            className="border-separator border-b py-3 last:border-b-0"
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
