import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { Button } from '@/components/ui/button'
import { SEARCH_BILLS_LABEL } from '@/constants/acts/constants'
import { ActStatus } from '@/constants/acts/enums'
import { getBillSearch } from '@/lib/billSearch'
import { formatCount } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { SearchX } from 'lucide-react'

interface NoticeCountActsProps {
  count: number
  typedTitle: string
  repealedCount?: number
}

// NOTE: one status region holds the count or the empty notice, so a screen reader hears the change when the typed words stop matching. The count is for screen readers only, because the tabs show it.
// NOTE: the list opens on current Acts, so when the typed words match only repealed ones the notice says so and links to them, rather than reading as if we hold no such Act.
export function NoticeCountActs({
  count,
  typedTitle,
  repealedCount,
}: NoticeCountActsProps) {
  const billSearch = getBillSearch(typedTitle)

  function renderEmpty() {
    if (repealedCount !== undefined && repealedCount > 0) {
      return (
        <NoticeEmpty
          icon={SearchX}
          title="No current Acts match"
          description={`${formatCount(repealedCount, 'Act no longer in force matches', 'Acts no longer in force match')}.`}
          action={
            <Button variant="outline" asChild>
              <Link
                to="/acts"
                search={(previous) => ({
                  ...previous,
                  status: ActStatus.REPEALED,
                })}
                resetScroll={false}
              >
                Show Acts no longer in force
              </Link>
            </Button>
          }
        />
      )
    }
    return (
      <NoticeEmpty
        icon={SearchX}
        title="No Acts match"
        description="Try fewer words, a different spelling, or the code. Acts passed but not yet in force are not listed here."
        action={
          billSearch && (
            <Button variant="outline" asChild>
              <Link to="/search" search={billSearch}>
                {SEARCH_BILLS_LABEL}
              </Link>
            </Button>
          )
        }
      />
    )
  }

  return (
    <div role="status">
      {count === 0 ? (
        renderEmpty()
      ) : (
        <p className="sr-only">{formatCount(count, 'Act', 'Acts')}</p>
      )}
    </div>
  )
}
