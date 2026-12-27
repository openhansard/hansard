import { SkeletonInline } from '@/components/layout/SkeletonInline'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { formatBudgetTitle } from '@/lib/budget'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { ChevronLeft } from 'lucide-react'

const PHONE_BACK_LINK_CLASS_NAME =
  'max-sm:text-link max-sm:-my-1.5 max-sm:inline-flex max-sm:items-center max-sm:gap-1 max-sm:py-3 max-sm:font-medium'

interface BreadcrumbBudgetProps {
  name: string | undefined
  year?: number
}

// A year page goes back to Sittings. A head page passes its year, which then sits
// between Sittings and the name and is where a phone goes back to.
export function BreadcrumbBudget({ name, year }: BreadcrumbBudgetProps) {
  const chevron = (
    <ChevronLeft aria-hidden="true" className="size-4 sm:hidden" />
  )
  return (
    <Breadcrumb>
      <BreadcrumbList>
        <BreadcrumbItem className="max-sm:hidden">
          <BreadcrumbLink asChild>
            <Link to="/">Home</Link>
          </BreadcrumbLink>
        </BreadcrumbItem>
        <BreadcrumbSeparator className="max-sm:hidden" />
        <BreadcrumbItem className={cn(year !== undefined && 'max-sm:hidden')}>
          <BreadcrumbLink
            asChild
            className={cn(year === undefined && PHONE_BACK_LINK_CLASS_NAME)}
          >
            <Link to="/sittings">
              {year === undefined && chevron}
              Sittings
            </Link>
          </BreadcrumbLink>
        </BreadcrumbItem>
        <BreadcrumbSeparator className="max-sm:hidden" />
        {year !== undefined && (
          <>
            <BreadcrumbItem>
              <BreadcrumbLink asChild className={PHONE_BACK_LINK_CLASS_NAME}>
                <Link to="/budgets/$year" params={{ year: String(year) }}>
                  {chevron}
                  {formatBudgetTitle(year)}
                </Link>
              </BreadcrumbLink>
            </BreadcrumbItem>
            <BreadcrumbSeparator className="max-sm:hidden" />
          </>
        )}
        <BreadcrumbItem className="max-sm:hidden">
          <BreadcrumbPage>
            {name ?? <SkeletonInline className="h-4 w-24" />}
          </BreadcrumbPage>
        </BreadcrumbItem>
      </BreadcrumbList>
    </Breadcrumb>
  )
}
