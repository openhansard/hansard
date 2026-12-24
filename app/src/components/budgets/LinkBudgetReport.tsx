import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { ReactNode } from 'react'

interface LinkBudgetReportProps {
  reportSlug: string
  label?: string
  children: ReactNode
}

export function LinkBudgetReport({
  reportSlug,
  label,
  children,
}: LinkBudgetReportProps) {
  return (
    <Link
      to="/reports/$reportSlug"
      params={{ reportSlug }}
      aria-label={label}
      className={cn(UNDERLINED_LINK_CLASS_NAME, 'visited:text-visited')}
    >
      {children}
    </Link>
  )
}
