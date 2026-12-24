import type { ReactNode } from 'react'

interface RowBudgetEntryProps {
  title: ReactNode
  children: ReactNode
}

export function RowBudgetEntry({ title, children }: RowBudgetEntryProps) {
  return (
    <li className="break-inside-avoid pb-2">
      {title}
      <p className="text-muted-foreground text-xs">{children}</p>
    </li>
  )
}
