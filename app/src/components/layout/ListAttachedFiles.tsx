import { LinkExternal } from '@/components/layout/LinkExternal'
import type { AttachedFileLine } from '@/lib/attachedFiles'

interface ListAttachedFilesProps {
  files: AttachedFileLine[]
}

// A flex item loses its bullet, so the note takes a top margin where
// ListPersonBills puts a gap between its title and meta lines.
export function ListAttachedFiles({ files }: ListAttachedFilesProps) {
  return (
    <ol className="list-disc space-y-2 pl-5 text-sm">
      {files.map((file) => (
        <li key={file.url}>
          <LinkExternal href={file.url}>{file.printedTitle}</LinkExternal>
          {file.fileName !== null && (
            <span className="text-muted-foreground ml-3">{file.fileName}</span>
          )}
          {file.failedCheckNoteText !== null && (
            <p className="text-muted-foreground mt-1">
              {file.failedCheckNoteText}
            </p>
          )}
        </li>
      ))}
    </ol>
  )
}
