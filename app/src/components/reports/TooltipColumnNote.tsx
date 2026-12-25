import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import { COLUMN_MARKER_APPEARANCE_CLASS_NAME } from '@/constants/appearance/constants'
import {
  COLUMN_NOTE_LABELS,
  COLUMN_NOTE_TOOLTIP_DELAY_MS,
} from '@/constants/reports/constants'
import { ColumnNote } from '@/constants/reports/enums'
import { cn } from '@/lib/utils'
import type { MouseEvent } from 'react'
import { useState } from 'react'

const TRIGGER_CLASS_NAME =
  'text-muted-foreground hover:text-foreground focus-visible:outline-ring cursor-help rounded-sm text-xs leading-7 tabular-nums underline decoration-dotted underline-offset-2 outline-hidden transition-colors duration-150 focus-visible:outline-1 focus-visible:outline-solid focus-visible:outline-offset-2'

interface TooltipColumnNoteProps {
  columnStart: number
  columnNote: ColumnNote
  columnSuggested: number | null
}

function buildColumnNoteText(
  columnStart: number,
  columnNote: ColumnNote,
  columnSuggested: number | null
): string {
  switch (columnNote) {
    case ColumnNote.LIKELY_MISPRINT:
      return columnSuggested === null
        ? `Likely misprint: Parliament's website gives this column as ${columnStart}. It breaks the sequence of the surrounding column numbers.`
        : `Likely misprint: Parliament's website gives this column as ${columnStart}. The surrounding column numbers suggest ${columnSuggested}.`
    case ColumnNote.SPEAKER_NAMED_IN_COLUMN_BEFORE:
      return `Speech starts in next column: This number is one column before the speech text. Parliament's website prints the speaker's name at the end of column ${columnStart}. Look in the next column for the speech.`
    case ColumnNote.PRINTED_WITH_L_FOR_1:
      return "Likely misprint: Parliament's website uses a lower-case L in place of the digit 1 in this column number."
  }
}

export function TooltipColumnNote({
  columnStart,
  columnNote,
  columnSuggested,
}: TooltipColumnNoteProps) {
  const [isOpen, setIsOpen] = useState<boolean>(false)

  function openOnClick(event: MouseEvent<HTMLButtonElement>) {
    event.preventDefault()
    setIsOpen(true)
  }

  return (
    <Tooltip
      open={isOpen}
      onOpenChange={setIsOpen}
      delayDuration={COLUMN_NOTE_TOOLTIP_DELAY_MS}
    >
      <TooltipTrigger asChild>
        <button
          type="button"
          className={cn(
            TRIGGER_CLASS_NAME,
            COLUMN_MARKER_APPEARANCE_CLASS_NAME
          )}
          onClick={openOnClick}
        >
          col {columnStart}
          <span className="sr-only">, {COLUMN_NOTE_LABELS[columnNote]}</span>
        </button>
      </TooltipTrigger>
      <TooltipContent className="max-w-72">
        {buildColumnNoteText(columnStart, columnNote, columnSuggested)}
      </TooltipContent>
    </Tooltip>
  )
}
