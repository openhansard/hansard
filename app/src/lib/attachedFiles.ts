import type { AttachedFilePointerData } from '@/api/reports/getReportAttachedFiles'
import type { SittingAttachedFileData } from '@/api/sittings/getSittingAttachedFiles'
import {
  ATTACHED_FILE_FAILED_CHECK_NOTE_TEXT,
  ATTACHED_FILES_FIRST_SITTING,
} from '@/constants/constants'
import { formatSittingDate } from '@/lib/format'

export interface AttachedFileLine {
  url: string
  printedTitle: string
  fileName: string | null
  failedCheckNoteText: string | null
}

interface AttachedFileSource {
  url: string
  printed_title: string
  file_name: string
  failed_check_date: string | null
}

export function canListAttachedFiles(sittingDate: string): boolean {
  return sittingDate >= ATTACHED_FILES_FIRST_SITTING
}

export function buildAttachedFileFailedCheckNote(
  failedCheckDate: string
): string {
  return `${ATTACHED_FILE_FAILED_CHECK_NOTE_TEXT} ${formatSittingDate(failedCheckDate)}.`
}

// Files that share a printed title, such as one member's vernacular speech in
// two parts, are told apart only by the file name Parliament gives them.
function buildAttachedFileLines(
  files: AttachedFileSource[]
): AttachedFileLine[] {
  const titleCounts = new Map<string, number>()
  for (const file of files) {
    titleCounts.set(
      file.printed_title,
      (titleCounts.get(file.printed_title) ?? 0) + 1
    )
  }
  return files.map((file) => ({
    url: file.url,
    printedTitle: file.printed_title,
    fileName:
      (titleCounts.get(file.printed_title) ?? 0) > 1 ? file.file_name : null,
    failedCheckNoteText:
      file.failed_check_date === null
        ? null
        : buildAttachedFileFailedCheckNote(file.failed_check_date),
  }))
}

export function buildReportAttachedFileLines(
  pointers: AttachedFilePointerData[],
  sittingDate: string
): AttachedFileLine[] {
  if (!canListAttachedFiles(sittingDate)) return []
  const filesByUrl = new Map<string, AttachedFileSource>()
  for (const pointer of pointers) {
    if (
      pointer.file === null ||
      pointer.url === null ||
      filesByUrl.has(pointer.url)
    ) {
      continue
    }
    filesByUrl.set(pointer.url, {
      url: pointer.url,
      printed_title: pointer.file.printed_title,
      file_name: pointer.file.file_name,
      failed_check_date: pointer.failed_check_date,
    })
  }
  return buildAttachedFileLines([...filesByUrl.values()])
}

export function buildSittingAttachedFileLines(
  files: SittingAttachedFileData[]
): AttachedFileLine[] {
  return buildAttachedFileLines(
    files.filter(
      (file): file is SittingAttachedFileData & { url: string } =>
        file.url !== null
    )
  )
}
