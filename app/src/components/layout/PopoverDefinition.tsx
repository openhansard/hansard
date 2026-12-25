import {
  Popover,
  PopoverContent,
  PopoverTrigger,
} from '@/components/ui/popover'
import { LINK_CLASS_NAME } from '@/constants/constants'
import { POPOVER_COLLISION_PADDING } from '@/constants/reports/constants'
import { cn } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import type { ReactNode } from 'react'

interface TermsLink {
  label: string
  hash: string
}

interface DefinitionHeading {
  title: string
  note: string
}

interface PopoverDefinitionProps {
  children: ReactNode
  definition: string
  heading?: DefinitionHeading
  termsLink?: TermsLink
  footer?: ReactNode
  lead?: ReactNode
  className?: string
}

export const DEFINED_TERM_CLASS_NAME =
  'decoration-muted-foreground underline decoration-dotted underline-offset-4'

export function PopoverDefinition({
  children,
  definition,
  heading,
  termsLink,
  footer,
  lead,
  className,
}: PopoverDefinitionProps) {
  return (
    <Popover>
      <PopoverTrigger asChild>
        <button
          type="button"
          className={cn(
            'focus-visible:outline-ring inline-flex cursor-pointer rounded-sm text-left outline-hidden focus-visible:outline-1 focus-visible:outline-offset-2 focus-visible:outline-solid',
            className
          )}
        >
          {children}
          {/* NOTE: unselectable, so a reader who copies the passage doesn't copy this label. */}
          <span className="sr-only select-none">, what this means</span>
        </button>
      </PopoverTrigger>
      <PopoverContent
        align="start"
        hideWhenDetached
        collisionPadding={lead ? POPOVER_COLLISION_PADDING : undefined}
        className={cn(
          'w-72 space-y-2 text-sm',
          // A long list of links scrolls inside the panel
          lead &&
            'max-h-(--radix-popover-content-available-height) overflow-y-auto'
        )}
      >
        {lead}
        {heading && (
          <div>
            <p className="font-medium">{heading.title}</p>
            <p className="text-muted-foreground">{heading.note}</p>
          </div>
        )}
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
