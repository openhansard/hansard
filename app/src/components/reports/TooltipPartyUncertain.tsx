import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import { UNCERTAIN_PARTY_NOTE } from '@/constants/divisions/constants'
import type { MouseEvent } from 'react'
import { useState } from 'react'

interface TooltipPartyUncertainProps {
  party: string
}

export function TooltipPartyUncertain({ party }: TooltipPartyUncertainProps) {
  const [isOpen, setIsOpen] = useState<boolean>(false)
  const note = UNCERTAIN_PARTY_NOTE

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
          {party}
          <span className="sr-only">. {note}</span>
        </span>
      </TooltipTrigger>
      <TooltipContent className="max-w-72">{note}</TooltipContent>
    </Tooltip>
  )
}
