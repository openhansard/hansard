import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { Button } from '@/components/ui/button'
import { Link } from '@tanstack/react-router'
import { ChevronLeft, SearchX } from 'lucide-react'

export function NoticeNotFoundReport() {
  return (
    <NoticeEmpty
      icon={SearchX}
      title="Report not found"
      description="No report has this address."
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
