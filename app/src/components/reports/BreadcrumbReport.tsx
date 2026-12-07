import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { REPORT_HEADER_TRAIL_CLASS_NAME } from '@/constants/reports/constants'
import { formatSittingDate } from '@/lib/format'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { ChevronLeft } from 'lucide-react'
import type { ReactNode } from 'react'

interface BreadcrumbReportProps {
  sittingDate: string | undefined
  loadingDate?: ReactNode
}

// The sitting link is a span with the link's class until the report's
// sitting date is known.
export function BreadcrumbReport({
  sittingDate,
  loadingDate,
}: BreadcrumbReportProps) {
  const chevron = (
    <ChevronLeft aria-hidden="true" className="size-4 sm:hidden" />
  )
  return (
    <Breadcrumb className={cn(REPORT_HEADER_TRAIL_CLASS_NAME, 'print:hidden')}>
      <BreadcrumbList>
        <BreadcrumbItem className="max-sm:hidden">
          <BreadcrumbLink asChild>
            <Link to="/">Home</Link>
          </BreadcrumbLink>
        </BreadcrumbItem>
        <BreadcrumbSeparator className="max-sm:hidden" />
        <BreadcrumbItem>
          <BreadcrumbLink
            asChild
            className="max-sm:text-link max-sm:-my-1.5 max-sm:inline-flex max-sm:items-center max-sm:gap-1 max-sm:py-3 max-sm:font-medium"
          >
            {sittingDate === undefined ? (
              <span>
                {chevron}
                {loadingDate}
              </span>
            ) : (
              <Link to="/sittings/$sittingDate" params={{ sittingDate }}>
                {chevron}
                {formatSittingDate(sittingDate)}
              </Link>
            )}
          </BreadcrumbLink>
        </BreadcrumbItem>
        <BreadcrumbSeparator className="max-sm:hidden" />
        <BreadcrumbItem className="max-sm:hidden">
          <BreadcrumbPage>Report</BreadcrumbPage>
        </BreadcrumbItem>
      </BreadcrumbList>
    </Breadcrumb>
  )
}
