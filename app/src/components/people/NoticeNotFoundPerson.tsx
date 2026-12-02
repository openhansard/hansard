import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { Button } from '@/components/ui/button'
import { Link } from '@tanstack/react-router'
import { ChevronLeft, SearchX } from 'lucide-react'

export function NoticeNotFoundPerson() {
  return (
    <NoticeEmpty
      icon={SearchX}
      title="Person not found"
      description="No person page has this address. Addresses can change when the archive corrects a person's identity."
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
