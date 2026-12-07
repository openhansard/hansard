import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { getRunAnchorId } from '@/lib/sittingsByYear'
import { Link } from '@tanstack/react-router'
import { ChevronLeft } from 'lucide-react'
import type { ReactNode } from 'react'

const SITTINGS_LABEL = 'Sittings'

interface SittingsLinkTarget {
  parliamentNumber: number
  legislativeAssemblyElectionYear: number | null
  year: number
}

interface BreadcrumbSittingProps {
  target: SittingsLinkTarget | undefined
  name: ReactNode
}

// The Sittings link opens the sitting's Parliament or Assembly term and year,
// so it needs the sitting. Until it loads, the link is a span with the link's class.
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
                search={
                  target.legislativeAssemblyElectionYear === null
                    ? { parliament: target.parliamentNumber }
                    : { assembly: target.legislativeAssemblyElectionYear }
                }
                hash={
                  target.legislativeAssemblyElectionYear === null
                    ? String(target.year)
                    : getRunAnchorId(
                        target.year,
                        target.parliamentNumber,
                        target.legislativeAssemblyElectionYear
                      )
                }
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
