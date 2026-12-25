import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { ReactNode } from 'react'

interface LinkBudgetReportProps {
  reportSlug: string
  label?: string
  search?: { s: number; q: string }
  className?: string
  children: ReactNode
}

export function LinkBudgetReport({
  reportSlug,
  label,
  search,
  className,
  children,
}: LinkBudgetReportProps) {
  return (
    <Link
      to="/reports/$reportSlug"
      params={{ reportSlug }}
      search={search}
      aria-label={label}
      className={cn(
        UNDERLINED_LINK_CLASS_NAME,
        'visited:text-visited',
        className
      )}
    >
      {children}
    </Link>
  )
}
