import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { Button } from '@/components/ui/button'
import {
  NOTICE_NOT_FOUND_MINISTRY_DESCRIPTION,
  NOTICE_NOT_FOUND_MINISTRY_TITLE,
} from '@/constants/ministries/constants'
import { Link } from '@tanstack/react-router'
import { SearchX } from 'lucide-react'

export function NoticeNotFoundMinistry() {
  return (
    <NoticeEmpty
      icon={SearchX}
      title={NOTICE_NOT_FOUND_MINISTRY_TITLE}
      description={NOTICE_NOT_FOUND_MINISTRY_DESCRIPTION}
      action={
        <Button variant="outline" asChild>
          <Link to="/">Back to home</Link>
        </Button>
      }
    />
  )
}
