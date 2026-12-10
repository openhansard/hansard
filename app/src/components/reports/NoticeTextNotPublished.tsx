import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { FileText } from 'lucide-react'

export function NoticeTextNotPublished() {
  return (
    <NoticeEmpty
      icon={FileText}
      title="Published without text"
      description="Parliament's site publishes these reports from 10 September 2012 onwards without text."
    />
  )
}
