import { DialogEmbedCode } from '@/components/reports/DialogEmbedCode'
import { Button } from '@/components/ui/button'
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import { CONTACT_EMAIL } from '@/constants/constants'
import { useAdjacentTooltip } from '@/hooks/useAdjacentTooltip'
import type { SpeechActionContext } from '@/lib/speechActions'
import { buildSpeechActions } from '@/lib/speechActions'
import { CodeXml, Flag, Link2, Quote } from 'lucide-react'
import { useRef, useState } from 'react'

export function ActionBarSpeechCopy(props: SpeechActionContext) {
  const { ordinal, citation } = props
  const {
    copySpeechLink,
    copySpeechCitation,
    showSpeechLinkInAddress,
    errorEmailHref,
  } = buildSpeechActions(props)
  const [isEmbedDialogOpen, setIsEmbedDialogOpen] = useState<boolean>(false)
  const embedButtonRef = useRef<HTMLButtonElement>(null)
  const copyLinkTooltip = useAdjacentTooltip()
  const copyCitationTooltip = useAdjacentTooltip()
  const embedTooltip = useAdjacentTooltip()
  const reportErrorTooltip = useAdjacentTooltip()

  function openEmbedDialog() {
    setIsEmbedDialogOpen(true)
  }

  return (
    <div
      onPointerEnter={showSpeechLinkInAddress}
      onFocus={showSpeechLinkInAddress}
      className="hidden shrink-0 items-start opacity-0 transition-opacity duration-150 group-focus-within:opacity-100 group-hover:opacity-100 print:hidden sm:pointer-fine:flex any-pointer-coarse:opacity-100"
    >
      <Tooltip
        open={copyLinkTooltip.isOpen}
        onOpenChange={copyLinkTooltip.setIsOpen}
      >
        <TooltipTrigger asChild {...copyLinkTooltip.triggerProps}>
          <Button
            type="button"
            variant="quiet"
            size="icon-sm"
            onClick={copySpeechLink}
            aria-label={`Copy link to paragraph ${ordinal}`}
          >
            <Link2 aria-hidden="true" />
          </Button>
        </TooltipTrigger>
        <TooltipContent {...copyLinkTooltip.contentProps}>
          Copy link
        </TooltipContent>
      </Tooltip>
      {citation !== undefined && (
        <Tooltip
          open={copyCitationTooltip.isOpen}
          onOpenChange={copyCitationTooltip.setIsOpen}
        >
          <TooltipTrigger asChild {...copyCitationTooltip.triggerProps}>
            <Button
              type="button"
              variant="quiet"
              size="icon-sm"
              onClick={copySpeechCitation}
              aria-label={`Copy citation for paragraph ${ordinal}`}
            >
              <Quote aria-hidden="true" />
            </Button>
          </TooltipTrigger>
          <TooltipContent {...copyCitationTooltip.contentProps}>
            Copy citation
          </TooltipContent>
        </Tooltip>
      )}
      <Tooltip open={embedTooltip.isOpen} onOpenChange={embedTooltip.setIsOpen}>
        <TooltipTrigger asChild {...embedTooltip.triggerProps}>
          <Button
            ref={embedButtonRef}
            type="button"
            variant="quiet"
            size="icon-sm"
            onClick={openEmbedDialog}
            aria-label={`Embed paragraph ${ordinal}`}
          >
            <CodeXml aria-hidden="true" />
          </Button>
        </TooltipTrigger>
        <TooltipContent {...embedTooltip.contentProps}>Embed</TooltipContent>
      </Tooltip>
      {CONTACT_EMAIL && (
        <Tooltip
          open={reportErrorTooltip.isOpen}
          onOpenChange={reportErrorTooltip.setIsOpen}
        >
          <TooltipTrigger asChild {...reportErrorTooltip.triggerProps}>
            <Button asChild variant="quiet" size="icon-sm">
              <a
                href={errorEmailHref}
                aria-label={`Report an error in paragraph ${ordinal}`}
              >
                <Flag aria-hidden="true" />
              </a>
            </Button>
          </TooltipTrigger>
          <TooltipContent {...reportErrorTooltip.contentProps}>
            Report an error
          </TooltipContent>
        </Tooltip>
      )}
      <DialogEmbedCode
        {...props}
        isOpen={isEmbedDialogOpen}
        setIsOpen={setIsEmbedDialogOpen}
        returnFocusRef={embedButtonRef}
      />
    </div>
  )
}
