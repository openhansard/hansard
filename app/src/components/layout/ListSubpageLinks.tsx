import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { countListSubpageLinkClick } from '@/lib/analytics'
import { Link } from '@tanstack/react-router'

interface SubpageLink {
  label: string
  to: string
}

export function ListSubpageLinks({ links }: { links: readonly SubpageLink[] }) {
  return (
    <p
      onClick={countListSubpageLinkClick}
      className="text-muted-foreground flex flex-wrap gap-x-5 gap-y-1 text-sm print:hidden"
    >
      {links.map((link) => (
        <Link key={link.to} to={link.to} className={UNDERLINED_LINK_CLASS_NAME}>
          {link.label}
        </Link>
      ))}
    </p>
  )
}
