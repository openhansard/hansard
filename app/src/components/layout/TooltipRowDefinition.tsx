import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import type { MouseEvent } from 'react'
import { useState } from 'react'

interface TooltipRowDefinitionProps {
  term: string
  definition: string
}

export function TooltipRowDefinition({
  term,
  definition,
}: TooltipRowDefinitionProps) {
  const [isOpen, setIsOpen] = useState<boolean>(false)

  function openOnClick(event: MouseEvent<HTMLSpanElement>) {
    event.preventDefault()
    event.stopPropagation()
    setIsOpen(true)
  }

  return (
    <Tooltip open={isOpen} onOpenChange={setIsOpen}>
      <TooltipTrigger asChild>
        <span
          className="cursor-help underline decoration-dotted underline-offset-2"
          onClick={openOnClick}
        >
          {term}
          <span className="sr-only">. {definition}</span>
        </span>
      </TooltipTrigger>
      <TooltipContent className="max-w-72">{definition}</TooltipContent>
    </Tooltip>
  )
}
