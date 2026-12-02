import { ButtonCopyLink } from '@/components/layout/ButtonCopyLink'
import { replaceAddressWithLink } from '@/lib/address'
import { scrollAgainWhenFontsLoad } from '@/lib/scrollAgain'
import { cn } from '@/lib/utils'
import { useLocation } from '@tanstack/react-router'
import type { ReactNode } from 'react'
import { useEffect, useRef } from 'react'

interface HeadingSectionProps {
  id: string
  name: string
  level?: 'h2' | 'h3'
  className?: string
  headingClassName?: string
  children?: ReactNode
}

// The Copy link button shows on hover or keyboard focus where the main pointer
// is a mouse or trackpad. Phones and tablets never show it, because a button
// after every heading clutters a small screen.
export function HeadingSection({
  id,
  name,
  level = 'h2',
  className,
  headingClassName,
  children = name,
}: HeadingSectionProps) {
  const Heading = level
  const headingRef = useRef<HTMLHeadingElement>(null)
  const pagePath = useLocation({
    select: (location) => `${location.pathname}${location.searchStr}`,
  })

  useEffect(
    function scrollToLinkedSectionOnMount() {
      const heading = headingRef.current
      if (heading === null || window.location.hash !== `#${id}`) return
      heading.scrollIntoView()
      heading.focus({ preventScroll: true })
      return scrollAgainWhenFontsLoad({
        fontsReady: document.fonts.ready,
        getScrollY: () => window.scrollY,
        scroll: () => heading.scrollIntoView(),
      })
    },
    [id]
  )

  return (
    <div className={cn('group/heading flex items-center gap-2', className)}>
      <Heading
        ref={headingRef}
        id={id}
        tabIndex={-1}
        className={cn('min-w-0 scroll-mt-4 outline-hidden', headingClassName)}
      >
        {children}
      </Heading>
      <div className="-my-1 hidden opacity-0 transition-opacity duration-150 group-focus-within/heading:opacity-100 group-hover/heading:opacity-100 print:hidden pointer-fine:flex">
        <ButtonCopyLink
          path={`${pagePath}#${id}`}
          label={`Copy link to ${name}`}
          onCopy={replaceAddressWithLink}
        />
      </div>
    </div>
  )
}
