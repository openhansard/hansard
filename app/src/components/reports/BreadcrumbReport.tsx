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
import type { SittingsLinkTarget } from '@/lib/sittingsByYear'
import { buildSittingsLink } from '@/lib/sittingsByYear'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { ChevronLeft } from 'lucide-react'
import type { ReactNode } from 'react'

const SITTINGS_LABEL = 'Sittings'

interface BreadcrumbReportProps {
  sittingDate: string | undefined
  sittingsTarget: SittingsLinkTarget | undefined
  loadingDate?: ReactNode
}

// The Sittings and sitting links are spans with the link's class until the
// report's sitting is known.
export function BreadcrumbReport({
  sittingDate,
  sittingsTarget,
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
        <BreadcrumbItem className="max-sm:hidden">
          <BreadcrumbLink asChild>
            {sittingsTarget === undefined ? (
              <span>{SITTINGS_LABEL}</span>
            ) : (
              <Link {...buildSittingsLink(sittingsTarget)}>
                {SITTINGS_LABEL}
              </Link>
            )}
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
