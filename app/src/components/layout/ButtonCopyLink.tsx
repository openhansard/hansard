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
import { Link2 } from 'lucide-react'

interface ButtonCopyLinkProps {
  path: string
  label?: string
  onCopy?: (link: string) => void
}

export function ButtonCopyLink({
  path,
  label = 'Copy link',
  onCopy,
}: ButtonCopyLinkProps) {
  function copyPageLink() {
    countEvent(AnalyticsEvent.COPY_LINK)
    const link = buildPagePermalink(path)
    onCopy?.(link)
    return copyTextWithToast(link, 'Link copied', "Couldn't copy the link")
  }

  return (
    <Tooltip>
      <TooltipTrigger asChild>
        <Button
          type="button"
          variant="quiet"
          size="icon-sm"
          onClick={copyPageLink}
          aria-label={label}
        >
          <Link2 aria-hidden="true" />
        </Button>
      </TooltipTrigger>
      <TooltipContent>Copy link</TooltipContent>
    </Tooltip>
  )
}
