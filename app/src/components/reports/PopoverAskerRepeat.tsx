import {
  DEFINED_TERM_CLASS_NAME,
  PopoverDefinition,
} from '@/components/layout/PopoverDefinition'
import { LINK_CLASS_NAME } from '@/constants/constants'
import type { AskerNote } from '@/lib/askerRepeatNote'
import { Link } from '@tanstack/react-router'

interface PopoverAskerRepeatProps {
  note: AskerNote
}

export function PopoverAskerRepeat({ note }: PopoverAskerRepeatProps) {
  return (
    <PopoverDefinition
      definition={note.text}
      footer={
        <ul className="space-y-2">
          {note.links.map((link) => (
            <li key={link.reportSlug}>
              <Link
                to="/reports/$reportSlug"
                params={{ reportSlug: link.reportSlug }}
                className={LINK_CLASS_NAME}
              >
                {link.label}
              </Link>
            </li>
          ))}
        </ul>
      }
    >
      <span className={DEFINED_TERM_CLASS_NAME}>{note.label}</span>
    </PopoverDefinition>
  )
}
