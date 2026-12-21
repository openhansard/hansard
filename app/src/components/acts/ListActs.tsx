import type { ActSummaryData } from '@/api/acts/getAllActs'
import { NoticeCountActs } from '@/components/acts/NoticeCountActs'
import { Badge } from '@/components/ui/badge'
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
}

// NOTE: an old Act's status sits in a tag after its title, as on its own page, so the title reads as the Act's name. On a phone it is hidden, because the list sits under its status tab.
function TitleAct({ act }: { act: ActSummaryData }) {
  const link = (
    <Link
      to="/acts/$ssoCode"
      params={{ ssoCode: act.sso_code }}
      className={ENTITY_LINK_CLASS_NAME}
    >
      {act.title}
    </Link>
  )
  if (act.repeal_status === null) return link
  return (
    <div className="flex flex-wrap items-center gap-x-2 gap-y-1">
      {link}
      <Badge variant="tag-quiet" className="max-sm:hidden">
        {act.repeal_status}
      </Badge>
    </div>
  )
}

export function ListActs({ items, repealedCount }: ListActsProps) {
  return (
    <div className="space-y-2">
      <NoticeCountActs count={items.length} repealedCount={repealedCount} />
      <ul>
        {items.map(({ act, isCodeMatch, isTitleShared }) => (
          <li
            key={act.sso_code}
            className="border-separator border-b py-2 last:border-b-0"
          >
            <TitleAct act={act} />
            {(isCodeMatch || isTitleShared) && (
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
