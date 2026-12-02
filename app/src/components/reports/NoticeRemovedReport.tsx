import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { Button } from '@/components/ui/button'
import { Link } from '@tanstack/react-router'
import { ChevronLeft, SearchX } from 'lucide-react'

export function NoticeRemovedReport() {
  return (
    <NoticeEmpty
      icon={SearchX}
      title="Report removed"
      description="This report is no longer on this site."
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
