import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { SearchX } from 'lucide-react'

export function NoticeSearchPersonNotFound() {
  return (
    <div role="status">
      <NoticeEmpty
        icon={SearchX}
        title="No person matches this address"
        description="Check the address, or find the person in the list of people."
        level="h3"
      />
    </div>
  )
}
