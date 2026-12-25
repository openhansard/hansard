import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { Button } from '@/components/ui/button'
import { POLICIES_REMOVAL_SECTION_ID } from '@/constants/about/constants'
import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { Link } from '@tanstack/react-router'
import { ChevronLeft, SearchX } from 'lucide-react'

export function NoticeRemovedReport() {
  return (
    <NoticeEmpty
      icon={SearchX}
      title="Report removed"
      description={
        <>
          This report is no longer on Open Hansard. This does not affect
          Parliament&apos;s Official Report. See{' '}
          <Link
            to="/about/policies"
            hash={POLICIES_REMOVAL_SECTION_ID}
            className={UNDERLINED_LINK_CLASS_NAME}
          >
            Removing a report
          </Link>
          .
        </>
      }
      level="h1"
      action={
        <Button variant="outline" asChild>
          <Link to="/">
            <ChevronLeft />
            Back to home
          </Link>
        </Button>
      }
    />
  )
}
