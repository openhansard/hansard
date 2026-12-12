import { SITE_NAME } from '@/constants/constants'
import { useEffect } from 'react'

const FEED_MEDIA_TYPE = 'application/atom+xml'
const FEED_LINK_SELECTOR = `link[rel="alternate"][type="${FEED_MEDIA_TYPE}"]`

function removeFeedLinks() {
  document.head
    .querySelectorAll(FEED_LINK_SELECTOR)
    .forEach((link) => link.remove())
}

// The server writes this tag only into the page it first sends
// (api/utils/preview_tags.py), so without this a browser extension would be
// offered no feed, or the previous page's, after a move inside the app
export function useFeedLink(feedPath?: string, feedName?: string) {
  useEffect(
    function syncFeedLink() {
      if (feedPath !== undefined && feedName !== undefined) {
        removeFeedLinks()
        const link = document.createElement('link')
        link.rel = 'alternate'
        link.type = FEED_MEDIA_TYPE
        link.title = `${feedName} · ${SITE_NAME}`
        link.href = feedPath
        document.head.appendChild(link)
      }
      return removeFeedLinks
    },
    [feedPath, feedName]
  )
}
