import { PICKED_PARAGRAPH_ATTRIBUTE } from '@/constants/reports/constants'
import { pushAddressWithReturn } from '@/lib/address'
import { buildSpeechPermalink } from '@/lib/citation'
import { buildSpeechAnchorId } from '@/lib/utils'
import type { WhoSpokeEntry } from '@/lib/whoSpoke'

// The gap left between an open list and the speech under it
const SPEECH_GAP_PX = 8

// NOTE: React does not render this attribute, so it stays through re-renders. A CSS animation plays once per element, so a second pick of the same turn rewinds it to show the fade again.
export function markPickedParagraph(paragraph: HTMLElement) {
  for (const marked of document.querySelectorAll(
    `[${PICKED_PARAGRAPH_ATTRIBUTE}]`
  )) {
    marked.removeAttribute(PICKED_PARAGRAPH_ATTRIBUTE)
  }
  paragraph.setAttribute(PICKED_PARAGRAPH_ATTRIBUTE, '')
  for (const animation of paragraph.getAnimations({ subtree: true })) {
    animation.currentTime = 0
    animation.play()
  }
}

// NOTE: a pick lands on the paragraph as ListSpeeches does on load, and writes its link into the address as a paragraph's actions do on hover, rather than through a hash navigation: once the address holds another paragraph's link, a hash navigation makes the router reload the report at that paragraph instead. `coveredHeight` is how much of the top of the screen an open list covers.
export function pickSpeech(
  entry: WhoSpokeEntry,
  reportSlug: string,
  returnAddress: string,
  coveredHeight = 0
) {
  const paragraph = document.getElementById(buildSpeechAnchorId(entry.ordinal))
  if (!paragraph) return
  pushAddressWithReturn(
    buildSpeechPermalink(reportSlug, entry.ordinal, entry.anchor),
    returnAddress
  )
  markPickedParagraph(paragraph)
  paragraph.style.scrollMarginTop =
    coveredHeight > 0 ? `${coveredHeight + SPEECH_GAP_PX}px` : ''
  paragraph.scrollIntoView()
  paragraph.style.scrollMarginTop = ''
}
