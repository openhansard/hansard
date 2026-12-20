import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { formatCount } from '@/lib/utils'
import { SearchX } from 'lucide-react'

interface NoticeCountActsProps {
  count: number
}

// NOTE: one status region holds the count or the empty notice, so a screen reader hears the change when the typed words stop matching. The count is for screen readers only, because the tabs show it.
export function NoticeCountActs({ count }: NoticeCountActsProps) {
  return (
    <div role="status">
      {count === 0 ? (
        <NoticeEmpty
          icon={SearchX}
          title="No Acts match"
          description="Try fewer words, a different spelling, or the code. Acts passed but not yet in force are not listed here."
        />
      ) : (
        <p className="sr-only">{formatCount(count, 'Act', 'Acts')}</p>
      )}
    </div>
  )
}
