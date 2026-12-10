import { AnalyticsEvent } from '@/constants/analytics/enums'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import {
  REPORT_MATCHES_EMPTY_SENTENCE,
  REPORT_MATCHES_LINK_LABEL,
} from '@/constants/search/constants'
import { SearchTab } from '@/constants/search/enums'
import { countEvent } from '@/lib/analytics'
import { Link } from '@tanstack/react-router'

function followReportMatchesLink() {
  countEvent(AnalyticsEvent.SEARCH_REPORT_MATCHES_LINK)
}

// Copies TextSearchNote's markup. It keeps every word and filter, and drops the sort so the panel opens at relevance
export function TextReportMatchesLink() {
  return (
    <p className="text-muted-foreground text-center text-sm">
      {REPORT_MATCHES_EMPTY_SENTENCE}{' '}
      <Link
        to="/search"
        search={(previous) => ({
          ...previous,
          tab: SearchTab.REPORTS,
          sort: undefined,
        })}
        onClick={followReportMatchesLink}
        className={UNDERLINED_LINK_CLASS_NAME}
      >
        {REPORT_MATCHES_LINK_LABEL}
      </Link>
    </p>
  )
}
