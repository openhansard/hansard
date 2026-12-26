import { AnalyticsEvent } from '@/constants/analytics/enums'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { SEARCH_WORDS_INPUT_ID } from '@/constants/search/constants'
import { countEvent } from '@/lib/analytics'
import { Link } from '@tanstack/react-router'

function followNoteLink() {
  countEvent(AnalyticsEvent.SEARCH_NOTE_LINK)
  document.getElementById(SEARCH_WORDS_INPUT_ID)?.focus()
}

export interface SearchNoteLinkSearch {
  q: string
  from?: string
  to?: string
  person?: number
  act?: string
}

interface LinkSearchNoteProps {
  linkLabel: string
  linkSearch: SearchNoteLinkSearch
}

export function LinkSearchNote({ linkLabel, linkSearch }: LinkSearchNoteProps) {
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
