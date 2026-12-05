import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from '@/components/ui/popover'
import { LINK_CLASS_NAME } from '@/constants/constants'
import { Link } from '@tanstack/react-router'
import type { ReactNode } from 'react'

interface TermsLink {
  label: string
  hash: string
}

interface PopoverDefinitionProps {
  children: ReactNode
  definition: string
  termsLink?: TermsLink
  footer?: ReactNode
}

export const DEFINED_TERM_CLASS_NAME =
  'decoration-muted-foreground underline decoration-dotted underline-offset-4'

export function PopoverDefinition({
  children,
  definition,
  termsLink,
  footer,
}: PopoverDefinitionProps) {
  return (
    <Popover>
      <PopoverTrigger asChild>
        <button
          type="button"
          className="focus-visible:outline-ring inline-flex cursor-pointer rounded-sm text-left outline-hidden focus-visible:outline-1 focus-visible:outline-offset-2 focus-visible:outline-solid"
        >
          {children}
          <span className="sr-only">, what this means</span>
        </button>
      </PopoverTrigger>
      <PopoverContent align="start" className="w-72 space-y-2 text-sm">
        <p>{definition}</p>
        {termsLink && (
          <Link
            to="/about/coverage"
            hash={termsLink.hash}
            className={LINK_CLASS_NAME}
          >
            {termsLink.label}
          </Link>
        )}
        {footer}
      </PopoverContent>
    </Popover>
  )
}
