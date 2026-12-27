import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { MINISTRIES_TITLE } from '@/constants/ministries/constants'
import { Link } from '@tanstack/react-router'
import { ChevronLeft } from 'lucide-react'
import type { ReactNode } from 'react'

interface BreadcrumbMinistryProps {
  name: ReactNode
}

export function BreadcrumbMinistry({ name }: BreadcrumbMinistryProps) {
  return (
    <Breadcrumb>
      <BreadcrumbList>
        <BreadcrumbItem className="max-sm:hidden">
          <BreadcrumbLink asChild>
            <Link to="/">Home</Link>
          </BreadcrumbLink>
        </BreadcrumbItem>
        <BreadcrumbSeparator className="max-sm:hidden" />
        <BreadcrumbItem className="max-sm:hidden">
          <BreadcrumbLink asChild>
            <Link to="/people">People</Link>
          </BreadcrumbLink>
        </BreadcrumbItem>
        <BreadcrumbSeparator className="max-sm:hidden" />
        <BreadcrumbItem>
          <BreadcrumbLink
            asChild
            className="max-sm:text-link max-sm:-my-1.5 max-sm:inline-flex max-sm:items-center max-sm:gap-1 max-sm:py-3 max-sm:font-medium"
          >
            <Link to="/ministries">
              <ChevronLeft aria-hidden="true" className="size-4 sm:hidden" />
              {MINISTRIES_TITLE}
            </Link>
          </BreadcrumbLink>
        </BreadcrumbItem>
        <BreadcrumbSeparator className="max-sm:hidden" />
        <BreadcrumbItem className="max-sm:hidden">
          <BreadcrumbPage>{name}</BreadcrumbPage>
        </BreadcrumbItem>
      </BreadcrumbList>
    </Breadcrumb>
  )
}
