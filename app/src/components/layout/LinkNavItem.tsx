import type { NAV_ITEMS } from '@/constants/layout/constants'
import { isPathWithin } from '@/lib/navigationPath'
import { Link, useLocation } from '@tanstack/react-router'

interface LinkNavItemProps {
  item: (typeof NAV_ITEMS)[number]
  className: string
  onClick?: () => void
}

// The router marks an item on its own page and on addresses that start with
// it. This gives the same mark on the other pages under the item.
export function LinkNavItem({ item, className, onClick }: LinkNavItemProps) {
  const isUnderItem = useLocation({
    select: (location) => isPathWithin(location.pathname, item.pathsUnder),
  })
  return (
    <Link
      to={item.to}
      onClick={onClick}
      className={className}
      data-status={isUnderItem ? 'active' : undefined}
      aria-current={isUnderItem ? 'page' : undefined}
    >
      {item.label}
    </Link>
  )
}
