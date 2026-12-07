import { LinkFootnoteBack } from '@/components/layout/LinkFootnoteBack'
import { getAssemblyNoteRefLetters } from '@/lib/assemblyNote'
import type { AssemblyNote } from '@/types/people/interfaces'

interface ListAssemblyNoteProps {
  assemblyNote: AssemblyNote
}

export function ListAssemblyNote({ assemblyNote }: ListAssemblyNoteProps) {
  return (
    <li id={assemblyNote.id}>
      <p>
        <LinkFootnoteBack
          noteId={assemblyNote.id}
          refLetters={getAssemblyNoteRefLetters(assemblyNote)}
        />{' '}
        {assemblyNote.text}
      </p>
    </li>
  )
}
