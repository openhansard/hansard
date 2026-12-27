export const OFFICIAL_RECORD_SEARCH_URL = 'https://sprs.parl.gov.sg/search/'

export const SOURCE_CODE_URL = 'https://github.com/openhansard/hansard'

export const OWNER_SITE_URL = 'https://fancybinary.sg/'

export const API_DOCS_URL = '/api/docs'

export const REPORT_ERROR_FORM_URL = `${SOURCE_CODE_URL}/issues/new?template=report-an-error.yml`

export const CONTACT_EMAIL = import.meta.env.VITE_CONTACT_EMAIL ?? ''

export const ANALYTICS_URL = import.meta.env.VITE_ANALYTICS_URL ?? ''

export const HTTP_NO_CONTENT = 204

export const HTTP_NOT_FOUND = 404

export const HTTP_SERVER_ERROR_MIN = 500

export const HTTP_SERVICE_UNAVAILABLE = 503

export const HTTP_GATEWAY_TIMEOUT = 504

export const SPEECH_SEARCH_PARAM = 's'

export const QUERY_SEARCH_PARAM = 'q'

export const NUMBER_LOCALE = 'en-SG'

export const FILTER_ALL = 'all'

export const PHONE_MEDIA_QUERY = '(width < 32rem)'

export const LEGISLATIVE_ASSEMBLY_PARLIAMENT_NUMBER = 0

export const LEGISLATIVE_ASSEMBLY_LABEL = 'Legislative Assembly'

export const ASSEMBLY_OPTION_PREFIX = 'assembly-'

export const TEXT_NOT_IN_ARCHIVE_LABEL = 'Text not in this archive'

export const OFFICE_DATES_NOTE =
  'Not start or end dates: They are the first and last sittings where attendance lists show this office.'

export const ABSENCE_DEFINITION =
  'The attendance list marks the member as absent for a sitting. Leave and official duties are two of many reasons for absence.'

export const RECORDED_VOTE_LABEL = 'Recorded vote'

export const RECORDED_VOTE_OFFICIAL_NOTE = 'Parliament calls this a division.'

export const DIVISION_DEFINITION =
  "A vote where each MP's choice is noted by name. If an MP disagrees with the announced result, they can call for a counted vote with the support of at least four other MPs. A counted vote is required for changes to the Constitution."

export const QUESTION_PUT_AGREED_LINE = 'Question put, and agreed to.'

export const QUESTION_PUT_AGREED_DEFINITION =
  'The person running the sitting asked MPs to decide, and they agreed by voice. There was no count, so there is no list of how each MP voted. Some MPs may have disagreed. Today, an MP who disagrees can have that noted by name.'

export const SITTING_MP_DEFINITION =
  "A Member of Parliament who currently holds a seat in Singapore's 15th Parliament. This Parliament first met on 5 September 2025."

export const BACKDATED_DEFINITION =
  'The law takes effect from a date earlier than the day its Bill, the proposed law, was first read in Parliament.'

export const REVISED_EDITION_DEFINITION =
  'A new copy of an Act with every change made to it up to then written into the text.'

export const QUESTION_DEFINITION =
  "Reports in each Parliament that list this person as asking a question. One report can hold several questions answered together, and it counts once for each member listed. A question printed in more than one report counts only once. If another member reads out an absent member's question, it still counts for the absent member, and the question's page says who read it out. Ministers answer questions, and the Speaker and Deputy Speakers run sittings, so members in those roles ask few or none."

export const DEFAULT_QUERY_RETRY_COUNT = 3

export const SEARCH_BUSY_RETRY_COUNT = 1

export const SITE_NAME = 'Open Hansard'
export const HOME_DOCUMENT_TITLE =
  'Open Hansard: search Singapore Parliament speeches and debates'

export const DOCUMENT_TITLE_SEPARATOR = ' · '

export const PAGE_TITLE_CLASS_NAME =
  'font-serif text-2xl font-semibold break-words outline-hidden lg:text-3xl'

export const SOURCE_NAME = 'Parliament of Singapore, Official Report'

export const SECTION_HEADING_ROW_CLASS_NAME = 'border-separator border-b pb-1'

export const SECTION_HEADING_CLASS_NAME = 'font-serif text-xl lg:text-2xl'

export const FIRST_PAGE = 1

export const SEARCH_STALE_TIME = 5 * 60 * 1000

export const COVERAGE_STALE_TIME_MILLISECONDS = 60 * 60 * 1000

// NOTE: the API and the browser hold each list for an hour, so asking again sooner gets the same answer. Asking on every visit built a long list such as People two more times, once as the request began and once as it ended. Keeping a list an hour after its page closes also lets Back restore the reader's place. After the default five minutes the list is dropped, the page first renders its skeleton, and Back lands near the top.
export const LIST_CACHE_TIME_MILLISECONDS = 60 * 60 * 1000

export const LINK_CLASS_NAME =
  'text-link outline-hidden hover:underline focus-visible:underline focus-visible:decoration-ring'

export const UNDERLINED_LINK_CLASS_NAME =
  'text-link outline-hidden hover:underline underline underline-offset-4 focus-visible:underline focus-visible:decoration-ring'

export const ENTITY_LINK_CLASS_NAME =
  'text-link font-semibold outline-hidden hover:underline focus-visible:underline focus-visible:decoration-ring'

export const VISITED_LINK_CLASS_NAME =
  'text-link visited:text-visited outline-hidden hover:underline focus-visible:underline focus-visible:decoration-ring'

export const VISITED_EMPHASISED_LINK_CLASS_NAME =
  'text-link visited:text-visited font-medium outline-hidden hover:underline focus-visible:underline focus-visible:decoration-ring'

export const SMALL_LINK_CLASS_NAME =
  'text-link text-sm outline-hidden hover:underline focus-visible:underline focus-visible:decoration-ring'

export const FOLD_SUMMARY_CLASS_NAME =
  'focus-visible:outline-ring flex cursor-pointer list-none items-center gap-2 rounded-sm outline-hidden focus-visible:outline-1 focus-visible:outline-offset-2 focus-visible:outline-solid [&::-webkit-details-marker]:hidden'

export const FOLD_CHEVRON_CLASS_NAME =
  'text-muted-foreground size-4 shrink-0 transition-transform duration-200 group-open:rotate-180'

// NOTE: a browser treats a hover or click on a label as one on its control, so the labels of the popover filters take no pointer events. They still name their controls.
export const POPOVER_FILTER_LABEL_CLASS_NAME = 'pointer-events-none'

export const NOTES_HEADING = 'Notes'

export const NOTES_HEADING_ID = 'notes'

export const FOOTNOTE_BACK_LINK_NAME = 'Back to text'

export const MARK_CLASS_NAME =
  'bg-highlight text-highlight-foreground rounded-xs px-0.5 font-semibold'

// NOTE: an Act's events and the site's changes sit on a rail with no dividers between them, two of the exceptions to "Records are rows" in STYLE.md. The date and its caption are in a column left of the rail, so the rail sits 176px in on a wide screen and at the edge on a phone. A grey marker is a revised edition or a patch, drawn in the separator colour so it reads quieter than the rows beside it.
export const TIMELINE_DATED_ITEM_CLASS_NAME =
  'before:bg-border relative grid grid-cols-[11px_minmax(0,1fr)] gap-x-2.5 py-2 [--marker-top:20px] [--rail-x:0px] before:absolute before:inset-y-0 before:left-[calc(var(--rail-x)+5px)] before:w-px first:before:top-(--marker-top) last:before:bottom-[calc(100%-var(--marker-top))] after:absolute after:rounded-full sm:grid-cols-[160px_11px_minmax(0,1fr)] sm:gap-x-4 sm:[--rail-x:176px]'

export const TIMELINE_DATED_FILLED_MARKER_CLASS_NAME =
  'after:bg-border after:top-[calc(var(--marker-top)-4.5px)] after:left-[calc(var(--rail-x)+1px)] after:size-[9px]'

export const TIMELINE_DATED_HOLLOW_MARKER_CLASS_NAME =
  'after:border-border after:bg-background after:top-[calc(var(--marker-top)-3.5px)] after:left-[calc(var(--rail-x)+2px)] after:size-[7px] after:border'

export const TIMELINE_DATED_GREY_MARKER_CLASS_NAME =
  'after:bg-separator after:top-[calc(var(--marker-top)-4.5px)] after:left-[calc(var(--rail-x)+1px)] after:size-[9px]'

export const TIMELINE_LABEL_CLASS_NAME = 'text-muted-foreground text-sm'

export const TIMELINE_TITLE_CLASS_NAME = 'min-w-0 break-words'

export const CHART_GRID_CLASS_NAME =
  'grid grid-cols-[11rem_12.5rem_minmax(0,1fr)] @max-[480px]:grid-cols-[12rem_minmax(0,1fr)]'

export const CHART_LANE_CLASS_NAME = `${CHART_GRID_CLASS_NAME} border-separator border-t py-0.5`

// On a phone two columns fill the space beside the names, or three where they
// fit, so the chart opens with no column cut and no count missing a digit.
export const CHART_FRAME_CLASS_NAME =
  'max-w-[calc(23.5rem+var(--column-count)*5rem)] min-w-[min(55rem,calc(23.5rem+var(--column-count)*5rem))] @max-[480px]:[--visible-columns:2] @min-[360px]:@max-[480px]:[--visible-columns:3] @max-[480px]:max-w-[calc(12rem+var(--column-count)*5rem)] @max-[480px]:min-w-[calc(12rem+var(--column-count)*(100cqw-12rem)/var(--visible-columns))]'

// On a phone the names stay in view while the bars scroll. They sit above
// ChartRecordBar's z-10 on a bar with a note.
export const CHART_PINNED_CLASS_NAME =
  '@max-[480px]:bg-background @max-[480px]:sticky @max-[480px]:left-0 @max-[480px]:z-20'

// The padding scrolls a bar the keyboard reaches clear of the pinned names.
// The margins undo it for the names, so reaching one doesn't move the bars.
export const CHART_SCROLLER_CLASS_NAME =
  '@container overflow-x-auto max-[32rem]:scroll-pl-48'

export const CHART_PINNED_SCROLL_CLASS_NAME =
  '@max-[480px]:-scroll-ml-48 @max-[480px]:scroll-mr-48'

export const CHART_PINNED_CONTROLS_CLASS_NAME =
  '@max-[480px]:[&_:is(a,button)]:-scroll-ml-48 @max-[480px]:[&_:is(a,button)]:scroll-mr-48'

export const CHART_LANE_NAME_CLASS_NAME = `col-1 row-[1/span_var(--row-count)] pr-2 text-sm leading-5 font-semibold @max-[480px]:sticky @max-[480px]:left-0 @max-[480px]:col-span-full @max-[480px]:row-auto @max-[480px]:justify-self-start ${CHART_PINNED_CONTROLS_CLASS_NAME}`

export const CHART_LANE_ROW_LABEL_CLASS_NAME = `col-2 pr-2 text-[13px] leading-5 @max-[480px]:col-1 @max-[480px]:pr-1.5 @max-[480px]:text-xs ${CHART_PINNED_CLASS_NAME} ${CHART_PINNED_CONTROLS_CLASS_NAME}`

export const CHART_TRACK_CLASS_NAME = 'relative col-3 @max-[480px]:col-2'

export const LOWEST_PERSON_ID = 1

export const MOUSE_POINTER_TYPE = 'mouse'

export const TOUCH_POINTER_TYPE = 'touch'

export const PEN_POINTER_TYPE = 'pen'

export const HOVER_SELECTOR = ':hover'

export const FOCUS_VISIBLE_SELECTOR = ':focus-visible'

export const TAB_KEY = 'Tab'

export const ARROW_DOWN_KEY = 'ArrowDown'

export const RANGE_SEPARATOR = ' to '

export const ATTACHED_FILES_HEADING = 'Attached files'

export const ATTACHED_FILES_HEADING_ID = 'attached-files'

export const ATTACHED_FILE_NOTE_MARKER_NAME = 'attached file'

// NOTE: Royce ruled on 5 Dec 2026 that the attached file lists start at the sitting of 10 September 2012. The API still serves the files and pointers before it.
export const ATTACHED_FILES_FIRST_SITTING = '2012-09-10'

export const ATTACHED_FILE_FAILED_CHECK_NOTE_TEXT =
  "This file wasn't available on Parliament's site when checked on"

export const ATTACHED_FILE_FAILED_CHECK_MARK_LABEL = 'dead link'

export const ATTACHED_FILE_FAILED_CHECK_TOOLTIP_DELAY_MS = 500
