import { pushAddressWithReturn } from '@/lib/address'
import { buildSpeechPermalink } from '@/lib/citation'
import { markPickedParagraph } from '@/lib/pickSpeech'
import type { ReportVote } from '@/lib/reportVotes'
import { buildSpeechAnchorId } from '@/lib/utils'

const CARD_FIRST_ROWS_HEIGHT = 96

// NOTE: the screen starts at the question put to the House when the count and the first rows of the vote card fit under it, and otherwise at the first paragraph from which the whole card fits. A vote whose names aren't stored has no card.
function getFirstShownParagraph(
  vote: ReportVote,
  count: HTMLElement
): HTMLElement {
  const countBottom = count.getBoundingClientRect().bottom
  const card = count.nextElementSibling?.querySelector('section')
  const cardBottom = card?.getBoundingClientRect().bottom ?? countBottom
  const firstRowsBottom = Math.min(
    cardBottom,
    countBottom + CARD_FIRST_ROWS_HEIGHT
  )
  const room =
    window.innerHeight -
    Number.parseFloat(getComputedStyle(count).scrollMarginTop)
  for (let ordinal = vote.questionOrdinal; ordinal < vote.ordinal; ordinal++) {
    const paragraph = document.getElementById(buildSpeechAnchorId(ordinal))
    if (!paragraph) continue
    const bottom =
      ordinal === vote.questionOrdinal ? firstRowsBottom : cardBottom
    if (bottom - paragraph.getBoundingClientRect().top <= room) return paragraph
  }
  return count
}

// NOTE: goes to a vote as pickSpeech goes to a turn, and takes keyboard focus to the count with it
export function pickVote(
  vote: ReportVote,
  reportSlug: string,
  returnAddress: string
) {
  const count = document.getElementById(buildSpeechAnchorId(vote.ordinal))
  if (!count) return
  const firstShown = getFirstShownParagraph(vote, count)
  pushAddressWithReturn(
    buildSpeechPermalink(reportSlug, vote.ordinal, vote.anchor),
    returnAddress
  )
  markPickedParagraph(count)
  firstShown.scrollIntoView()
  count.focus({ preventScroll: true })
}
