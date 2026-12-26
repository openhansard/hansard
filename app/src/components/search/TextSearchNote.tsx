import type { SearchNoteLinkSearch } from '@/components/search/LinkSearchNote'
import { LinkSearchNote } from '@/components/search/LinkSearchNote'
import { AnalyticsEvent } from '@/constants/analytics/enums'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { countEvent } from '@/lib/analytics'
import { Link } from '@tanstack/react-router'

function followNotePageLink() {
  countEvent(AnalyticsEvent.SEARCH_NOTE_LINK)
}

type TextSearchNoteProps = { linkLabel: string } & (
  | {
      linkSearch: SearchNoteLinkSearch
      linkActCode?: never
      linkBudgetYear?: never
    }
  | { linkActCode: string; linkSearch?: never; linkBudgetYear?: never }
  | { linkBudgetYear: number; linkSearch?: never; linkActCode?: never }
)

export function TextSearchNote({
  linkLabel,
  linkSearch,
  linkActCode,
  linkBudgetYear,
}: TextSearchNoteProps) {
  function renderLink() {
    if (linkActCode !== undefined) {
      return (
        <Link
          to="/acts/$ssoCode"
          params={{ ssoCode: linkActCode }}
          onClick={followNotePageLink}
          className={UNDERLINED_LINK_CLASS_NAME}
        >
          {linkLabel}
        </Link>
      )
    }
    if (linkBudgetYear !== undefined) {
      return (
        <Link
          to="/budgets/$year"
          params={{ year: String(linkBudgetYear) }}
          onClick={followNotePageLink}
          className={UNDERLINED_LINK_CLASS_NAME}
        >
          {linkLabel}
        </Link>
      )
    }
    return <LinkSearchNote linkLabel={linkLabel} linkSearch={linkSearch} />
  }

  return <p className="text-muted-foreground text-sm">{renderLink()}</p>
}
