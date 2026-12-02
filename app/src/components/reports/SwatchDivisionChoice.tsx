import { DivisionVoteChoice } from '@/constants/divisions/enums'
import { cn } from '@/lib/utils'
import type { ComponentProps } from 'react'

interface SwatchDivisionChoiceProps extends ComponentProps<'span'> {
  choice: DivisionVoteChoice
}

function getChoiceClassName(choice: DivisionVoteChoice): string {
  switch (choice) {
    case DivisionVoteChoice.AYE:
      return 'bg-chart-bar'
    case DivisionVoteChoice.NO:
      return 'bg-vote-no'
    default:
      return 'bg-card border-muted-foreground border-[1.5px]'
  }
}

export function SwatchDivisionChoice({
  choice,
  className,
  ...props
}: SwatchDivisionChoiceProps) {
  return (
    <span
      className={cn(
        'box-border block size-2 shrink-0 rounded-xs',
        getChoiceClassName(choice),
        className
      )}
      {...props}
    />
  )
}
