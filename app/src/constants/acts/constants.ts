import { ActEventKind, ActStatus } from '@/constants/acts/enums'

export const ACT_NOT_FOUND_ERROR_CODE = 'act.not_found'

export const ACT_TITLE_SUFFIX = 'Bills and debates in Parliament'

export const ACT_SOURCE_NAME = 'Singapore Statutes Online'

export const OTHER_ACTS_TOOLTIP_DELAY_MS = 0

export const ORIGINAL_LABEL = 'Original'

export const IN_FORCE_LABEL = 'In force'

export const BACKDATED_LABEL = 'backdated'

export const REVISED_EDITION_LABEL = 'Revised edition'

export const PROPOSED_BILL_LABEL = 'Bill'

export const ALL_EVENTS_TAB = 'all'

export const ALL_EVENTS_LABEL = 'All events'

export const SEARCH_ACT_REPORTS_LABEL = 'Search the reports on this Act'

export const SEARCH_BILLS_LABEL = 'Search Bills for these words'

export const ACT_STATUS_LABELS: Record<ActStatus, string> = {
  [ActStatus.CURRENT]: 'Current',
  [ActStatus.REPEALED]: 'No longer in force',
}

export const REPEALED_ACTS_NOTE =
  "Some older laws are missing here, mostly because the archive has no Bill for them. Laws that stopped being in force after 23 December 2026 aren't listed."

export const ACT_EVENT_KIND_LABELS: Record<ActEventKind, string> = {
  [ActEventKind.READING]: 'Readings',
  [ActEventKind.IN_FORCE]: IN_FORCE_LABEL,
  [ActEventKind.REVISED_EDITION]: 'Revised editions',
}

// NOTE: addresses saved before the tabs name the old two-way filter, "legislation" covered In force and revised editions together. It opens In force, the tab nearest to it.
export const LEGACY_LEGISLATION_KIND = 'legislation'
