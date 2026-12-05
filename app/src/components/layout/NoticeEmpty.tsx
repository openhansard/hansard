import { HeadingNotice } from '@/components/layout/HeadingNotice'
import type { LucideIcon } from 'lucide-react'
import type { ReactNode } from 'react'

interface NoticeEmptyProps {
  icon: LucideIcon
  title: string
  description?: ReactNode
  action?: ReactNode
  level?: 'h1' | 'h2' | 'h3'
}

export function NoticeEmpty({
  icon: Icon,
  title,
  description,
  action,
  level,
}: NoticeEmptyProps) {
  return (
    <div className="flex w-full flex-col items-center justify-center gap-12 py-24">
      <div className="flex flex-col items-center justify-center gap-3 text-center">
        <Icon size={40} aria-hidden="true" className="text-muted-foreground" />
        <HeadingNotice title={title} level={level} />
        {description && (
          <p className="text-muted-foreground max-w-100 text-sm">
            {description}
          </p>
        )}
      </div>
      {action}
    </div>
  )
}
