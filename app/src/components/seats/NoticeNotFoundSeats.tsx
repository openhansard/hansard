import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { Button } from '@/components/ui/button'
import { Link } from '@tanstack/react-router'
import { ChevronLeft, SearchX } from 'lucide-react'

export function NoticeNotFoundSeats() {
  return (
    <NoticeEmpty
      icon={SearchX}
      title="Page not found"
      description="No page has this address. Check it for a typo, or start again from the home page."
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
