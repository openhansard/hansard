import { ReportType } from '@/constants/reports/enums'
import { SearchTab } from '@/constants/search/enums'

export function getBillSearch(typedText: string) {
  const words = typedText.trim()
  if (words === '') return undefined
  return { q: words, tab: SearchTab.REPORTS, type: ReportType.BILL }
}
