import { ActEventKind, ActsIndexTab } from '@/constants/acts/enums'

export const ACT_NOT_FOUND_ERROR_CODE = 'act.not_found'

export const ACT_TITLE_SUFFIX = 'Bills and debates in Parliament'

export const ACT_SOURCE_NAME = 'Singapore Statutes Online'

export const ORIGINAL_LABEL = 'Original'

export const IN_FORCE_LABEL = 'In force'

export const BACKDATED_LABEL = 'backdated'

export const ACT_EVENT_KIND_LABELS: Record<ActEventKind, string> = {
  [ActEventKind.READING]: 'Readings',
  [ActEventKind.LEGISLATION]: 'Legislation',
}

export const ACT_EVENT_KIND_SEPARATOR = ','

export const CONSTITUTION_SSO_CODE = 'CONS1963'

export const ACT_TITLE_YEAR_PATTERN = /\b(\d{4})$/

export const ACTS_INDEX_TAB_LABELS: Record<ActsIndexTab, string> = {
  [ActsIndexTab.A_TO_Z]: 'A to Z',
  [ActsIndexTab.BY_YEAR]: 'By year',
}
