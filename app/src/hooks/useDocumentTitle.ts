import {
  DOCUMENT_TITLE_SEPARATOR,
  HOME_DOCUMENT_TITLE,
  SITE_NAME,
} from '@/constants/constants'
import { useEffect } from 'react'

const MAX_DOCUMENT_TITLE_WITH_SUFFIX_LENGTH = 70

export function useDocumentTitle(...pageTitleParts: (string | undefined)[]) {
  const isTitleKnown = pageTitleParts.every((part) => part !== undefined)
  const baseTitle = pageTitleParts.join(DOCUMENT_TITLE_SEPARATOR)
  const titleWithSuffix = `${baseTitle}${DOCUMENT_TITLE_SEPARATOR}${SITE_NAME}`
  const documentTitle =
    pageTitleParts.length === 0
      ? HOME_DOCUMENT_TITLE
      : titleWithSuffix.length > MAX_DOCUMENT_TITLE_WITH_SUFFIX_LENGTH
        ? baseTitle
        : titleWithSuffix

  useEffect(
    function syncDocumentTitle() {
      if (!isTitleKnown) return
      document.title = documentTitle
      return function resetDocumentTitle() {
        document.title = SITE_NAME
      }
    },
    [isTitleKnown, documentTitle]
  )
}
