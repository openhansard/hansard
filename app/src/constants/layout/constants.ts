// The paths under an item are the pages whose breadcrumb goes through it and
// whose address doesn't start with its own.
export const NAV_ITEMS = [
  { label: 'Search', to: '/search', pathsUnder: [] },
  {
    label: 'Sittings',
    to: '/sittings',
    pathsUnder: ['/divisions', '/budgets', '/reports'],
  },
  {
    label: 'People',
    to: '/people',
    pathsUnder: ['/ministries', '/organisations', '/seats'],
  },
  { label: 'Acts', to: '/acts', pathsUnder: [] },
  { label: 'About', to: '/about', pathsUnder: ['/support'] },
] as const

// The lists that hang from another list, linked under its page title.
export const SITTINGS_SUBPAGE_LINKS = [
  { label: 'Recorded votes', to: '/divisions' },
  { label: 'Budgets', to: '/budgets' },
] as const

export const PEOPLE_SUBPAGE_LINKS = [
  { label: 'Ministries', to: '/ministries' },
  { label: 'Seats', to: '/seats' },
] as const

export const MINISTRIES_SUBPAGE_LINKS = [
  { label: 'Organisations', to: '/organisations' },
] as const

export const JUMP_TO_TOP_SCREEN_COUNT = 2

export const JUMP_TO_TOP_UPWARD_TRAVEL_PX = 100

export const JUMP_TO_TOP_EVENT = 'jumptotop'

export const JUMP_TO_TOP_PHONE_LIFT_CLASS_NAME =
  'bottom-[calc(env(safe-area-inset-bottom,0px)_+_4.5rem)]'

export const UNTIL_FOUND_HIDDEN_VALUE = 'until-found'

export const BEFORE_MATCH_EVENT = 'beforematch'
