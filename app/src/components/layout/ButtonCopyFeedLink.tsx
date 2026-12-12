import { Button } from '@/components/ui/button'
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import { AnalyticsEvent } from '@/constants/analytics/enums'
import { countEvent } from '@/lib/analytics'
import { buildPagePermalink } from '@/lib/citation'
import { copyTextWithToast } from '@/lib/utils'
import { Rss } from 'lucide-react'

interface ButtonCopyFeedLinkProps {
  feedPath: string
}

export function ButtonCopyFeedLink({ feedPath }: ButtonCopyFeedLinkProps) {
  function copyFeedLink() {
    countEvent(AnalyticsEvent.COPY_FEED_LINK)
    return copyTextWithToast(
      buildPagePermalink(feedPath),
      'Feed address copied',
      "Couldn't copy the feed address"
    )
  }

  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <Button
          type="button"
          variant="quiet"
          size="icon-sm"
          onClick={copyFeedLink}
          aria-label="Copy feed address"
        >
          <Rss aria-hidden="true" />
        </Button>
      </TooltipTrigger>
      <TooltipContent>Copy feed address</TooltipContent>
    </Tooltip>
  )
}
