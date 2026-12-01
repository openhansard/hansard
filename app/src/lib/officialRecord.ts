import { OFFICIAL_RECORD_SEARCH_URL } from '@/constants/constants'
import { format, parseISO } from 'date-fns'

// Parliament's site shows a sitting from 10 September 2012 on through a newer
// report page, and its own search picks the page by this date.
const NEWER_REPORT_FIRST_SITTING_DATE = '2012-09-10'
const OLDER_REPORT_PATH = '#/report'
const NEWER_REPORT_PATH = '#/fullreport'
const SITTING_DATE_PARAM_FORMAT = 'dd-MM-yyyy'

export function buildSittingRecordUrl(sittingDate: string): string {
  const reportPath =
    sittingDate >= NEWER_REPORT_FIRST_SITTING_DATE
      ? NEWER_REPORT_PATH
      : OLDER_REPORT_PATH
  const sittingDateParam = format(
    parseISO(sittingDate),
    SITTING_DATE_PARAM_FORMAT
  )
  return `${OFFICIAL_RECORD_SEARCH_URL}${reportPath}?sittingdate=${sittingDateParam}`
}
