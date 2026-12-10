import { SITE_NAME } from '@/constants/constants'
import { useEffect } from 'react'

const PERSON_FEED_MEDIA_TYPE = 'application/atom+xml'
const PERSON_FEED_LINK_SELECTOR = `link[rel="alternate"][type="${PERSON_FEED_MEDIA_TYPE}"]`

function removePersonFeedLinks() {
  document.head
    .querySelectorAll(PERSON_FEED_LINK_SELECTOR)
    .forEach((link) => link.remove())
}

// The server writes this tag only into the page it first sends
// (api/utils/preview_tags.py), so without this a browser extension would be
// offered no feed, or the previous person's, after a move inside the app
export function usePersonFeedLink(personId?: number, personName?: string) {
  useEffect(
    function syncPersonFeedLink() {
      if (personId !== undefined && personName !== undefined) {
        removePersonFeedLinks()
        const link = document.createElement('link')
        link.rel = 'alternate'
        link.type = PERSON_FEED_MEDIA_TYPE
        link.title = `${personName} · ${SITE_NAME}`
        link.href = `/people/${personId}/feed.xml`
        document.head.appendChild(link)
      }
      return removePersonFeedLinks
    },
    [personId, personName]
  )
}
