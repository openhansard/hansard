import { DialogEmbedCode } from '@/components/reports/DialogEmbedCode'
import { Button } from '@/components/ui/button'
import {
  Tooltip,
  TooltipContent,
  TooltipTrigger,
} from '@/components/ui/tooltip'
import { CONTACT_EMAIL } from '@/constants/constants'
import type { SpeechActionContext } from '@/lib/speechActions'
import { buildSpeechActions } from '@/lib/speechActions'
import { CodeXml, Flag, Link2, Quote } from 'lucide-react'
import { useRef, useState } from 'react'

// The labels close as the pointer leaves a button and let the pointer through, or a slide along the bar shows the last button's label (TooltipSeatsMember)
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

  function openEmbedDialog() {
    setIsEmbedDialogOpen(true)
  }

  return (
    <div
      onPointerEnter={showSpeechLinkInAddress}
      onFocus={showSpeechLinkInAddress}
      className="hidden shrink-0 items-start opacity-0 transition-opacity duration-150 group-focus-within:opacity-100 group-hover:opacity-100 print:hidden sm:pointer-fine:flex any-pointer-coarse:opacity-100"
    >
      <Tooltip disableHoverableContent>
        <TooltipTrigger asChild>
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
        <TooltipContent className="pointer-events-none">
          Copy link
        </TooltipContent>
      </Tooltip>
      {citation !== undefined && (
        <Tooltip disableHoverableContent>
          <TooltipTrigger asChild>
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
          <TooltipContent className="pointer-events-none">
            Copy citation
          </TooltipContent>
        </Tooltip>
      )}
      <Tooltip disableHoverableContent>
        <TooltipTrigger asChild>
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
        <TooltipContent className="pointer-events-none">Embed</TooltipContent>
      </Tooltip>
      {CONTACT_EMAIL && (
        <Tooltip disableHoverableContent>
          <TooltipTrigger asChild>
            <Button asChild variant="quiet" size="icon-sm">
              <a
                href={errorEmailHref}
                aria-label={`Report an error in paragraph ${ordinal}`}
              >
                <Flag aria-hidden="true" />
              </a>
            </Button>
          </TooltipTrigger>
          <TooltipContent className="pointer-events-none">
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
