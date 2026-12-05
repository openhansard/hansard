import { LinkExternal } from '@/components/layout/LinkExternal'
import { LinkFootnoteBack } from '@/components/layout/LinkFootnoteBack'
import { TooltipAttachedFileFailedCheck } from '@/components/layout/TooltipAttachedFileFailedCheck'
import type { AttachedFileNote } from '@/lib/attachedFiles'
import { getAttachedFileNoteId } from '@/lib/attachedFiles'

interface ListAttachedFilesProps {
  notes: AttachedFileNote[]
}

export function ListAttachedFiles({ notes }: ListAttachedFilesProps) {
  return (
    <ol className="text-muted-foreground max-w-prose list-decimal space-y-3 pl-5 text-sm">
      {notes.map((note) => {
        const noteId = getAttachedFileNoteId(note.number)
        return (
          <li key={note.url} id={noteId}>
            <p>
              {note.hasMarker && (
                <>
                  <LinkFootnoteBack
                    noteId={noteId}
                    refLetters={note.refLetters}
                  />{' '}
                </>
              )}
              <LinkExternal href={note.url}>{note.printedTitle}</LinkExternal>
              {note.fileName !== null && (
                <span className="text-muted-foreground ml-3">
                  {note.fileName}
                </span>
              )}
              {note.failedCheckNoteText !== null && (
                <TooltipAttachedFileFailedCheck
                  text={note.failedCheckNoteText}
                />
              )}
            </p>
          </li>
        )
      })}
    </ol>
  )
}
