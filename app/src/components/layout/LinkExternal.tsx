import { UNDERLINED_LINK_CLASS_NAME } from '@/constants/constants'
import { ExternalLink } from 'lucide-react'
import type { ReactNode } from 'react'

interface LinkExternalProps {
  href: string
  children: ReactNode
}

export function LinkExternal({ href, children }: LinkExternalProps) {
  return (
    <a
      href={href}
      className={UNDERLINED_LINK_CLASS_NAME}
      target="_blank"
      rel="noreferrer"
    >
      {children}
      <ExternalLink
        aria-hidden="true"
        className="ml-1 inline size-3 align-[-1px]"
      />
      <span className="sr-only"> (opens in a new tab)</span>
    </a>
  )
}
