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
import type { ReactNode } from 'react'

const SITTINGS_LABEL = 'Sittings'

interface SittingsLinkTarget {
  parliamentNumber: number
  year: number
}

interface BreadcrumbSittingProps {
  target: SittingsLinkTarget | undefined
  name: ReactNode
}

// The Sittings link opens the sitting's Parliament and year, so it needs the
// sitting. Until it loads, the link is a span with the link's class.
export function BreadcrumbSitting({ target, name }: BreadcrumbSittingProps) {
  const label = (
    <>
      <ChevronLeft aria-hidden="true" className="size-4 sm:hidden" />
      {SITTINGS_LABEL}
    </>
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
        <BreadcrumbItem>
          <BreadcrumbLink
            asChild
            className="max-sm:text-link max-sm:-my-1.5 max-sm:inline-flex max-sm:items-center max-sm:gap-1 max-sm:py-3 max-sm:font-medium"
          >
            {target === undefined ? (
              <span>{label}</span>
            ) : (
              <Link
                to="/sittings"
                search={{ parliament: target.parliamentNumber }}
                hash={String(target.year)}
              >
                {label}
              </Link>
            )}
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
