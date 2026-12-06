import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { SearchX } from 'lucide-react'

interface NoticeSearchMinistryNotFoundProps {
  ministry: string
}

export function NoticeSearchMinistryNotFound({
  ministry,
}: NoticeSearchMinistryNotFoundProps) {
  return (
    <div role="status">
      <NoticeEmpty
        icon={SearchX}
        title={`No ministry has the address ${ministry}`}
        description="Check the address, or find the ministry in the list of ministries."
        level="h3"
      />
    </div>
  )
}
