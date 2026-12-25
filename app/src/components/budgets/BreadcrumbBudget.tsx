import { SkeletonInline } from '@/components/layout/SkeletonInline'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { Link } from '@tanstack/react-router'
import { ChevronLeft } from 'lucide-react'

interface BreadcrumbBudgetProps {
  name: string | undefined
}

export function BreadcrumbBudget({ name }: BreadcrumbBudgetProps) {
  return (
    <Breadcrumb>
      <BreadcrumbList>
        <BreadcrumbItem>
          <BreadcrumbLink
            asChild
            className="max-sm:text-link max-sm:-my-1.5 max-sm:inline-flex max-sm:items-center max-sm:gap-1 max-sm:py-3 max-sm:font-medium"
          >
            <Link to="/">
              <ChevronLeft aria-hidden="true" className="size-4 sm:hidden" />
              Home
            </Link>
          </BreadcrumbLink>
        </BreadcrumbItem>
        <BreadcrumbSeparator className="max-sm:hidden" />
        <BreadcrumbItem className="max-sm:hidden">
          <BreadcrumbPage>
            {name ?? <SkeletonInline className="h-4 w-24" />}
          </BreadcrumbPage>
        </BreadcrumbItem>
      </BreadcrumbList>
    </Breadcrumb>
  )
}
