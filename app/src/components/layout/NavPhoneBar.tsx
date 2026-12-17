import { useIsPinned } from '@/hooks/useIsPinned'
import { cn } from '@/lib/utils'
import type { ReactNode } from 'react'

interface NavPhoneBarProps {
  label: string
  children: ReactNode
}

export function NavPhoneBar({ label, children }: NavPhoneBarProps) {
  const { pinnableRef, isPinned } = useIsPinned<HTMLElement>()

  return (
    <nav
      aria-label={label}
      ref={pinnableRef}
      className={cn(
        'bg-background sticky top-0 z-10 -mx-5 mb-2 border-b px-5 py-3 sm:mx-0 sm:px-0 md:hidden',
        isPinned ? 'border-separator' : 'border-transparent'
      )}
    >
      {children}
    </nav>
  )
}
