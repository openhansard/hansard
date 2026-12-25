import { AnalyticsEvent } from '@/constants/analytics/enums'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { SEARCH_WORDS_INPUT_ID } from '@/constants/search/constants'
import { countEvent } from '@/lib/analytics'
import { Link } from '@tanstack/react-router'

function followNoteLink() {
  countEvent(AnalyticsEvent.SEARCH_NOTE_LINK)
  document.getElementById(SEARCH_WORDS_INPUT_ID)?.focus()
}

function followNotePageLink() {
  countEvent(AnalyticsEvent.SEARCH_NOTE_LINK)
}

interface SearchNoteLinkSearch {
  q: string
  from?: string
  to?: string
  person?: number
  act?: string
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
    return (
      <Link
        to="/search"
        search={(previous) => ({ ...previous, ...linkSearch })}
        onClick={followNoteLink}
        className={UNDERLINED_LINK_CLASS_NAME}
      >
        {linkLabel}
      </Link>
    )
  }

  return <p className="text-muted-foreground text-sm">{renderLink()}</p>
}
