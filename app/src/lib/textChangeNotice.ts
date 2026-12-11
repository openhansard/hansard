import { TEXT_CHANGE_NOTICE_PREFIX } from '@/constants/reports/constants'
import { formatSittingDate } from '@/lib/format'

export function buildTextChangeNoticeText(foundDate: string): string {
  return `${TEXT_CHANGE_NOTICE_PREFIX} ${formatSittingDate(foundDate)}.`
}
