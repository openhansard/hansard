import { Button } from '@/components/ui/button'
import { PROMPT_COPIED_ICON_MS } from '@/constants/aiAssistants/constants'
import { copyTextWithToast } from '@/lib/utils'
import { Check, Copy } from 'lucide-react'
import { useEffect, useRef, useState } from 'react'

interface ButtonCopyPromptProps {
  prompt: string
  label: string
}

export function ButtonCopyPrompt({ prompt, label }: ButtonCopyPromptProps) {
  const [isCopied, setIsCopied] = useState<boolean>(false)
  const copiedTimeoutRef = useRef<number | undefined>(undefined)

  function cancelCopiedTimeout() {
    window.clearTimeout(copiedTimeoutRef.current)
  }

  useEffect(() => cancelCopiedTimeout, [])

  function showCopyIcon() {
    setIsCopied(false)
  }

  async function copyPrompt() {
    const hasCopied = await copyTextWithToast(
      prompt,
      'Prompt copied',
      "Couldn't copy the prompt"
    )
    if (!hasCopied) return
    cancelCopiedTimeout()
    setIsCopied(true)
    copiedTimeoutRef.current = window.setTimeout(
      showCopyIcon,
      PROMPT_COPIED_ICON_MS
    )
  }

  return (
    <Button
      type="button"
      variant="quiet-outline"
      size="icon-sm"
      onClick={copyPrompt}
      aria-label={label}
      className="absolute top-2 right-2"
    >
      {isCopied ? (
        <Check aria-hidden="true" className="text-success" />
      ) : (
        <Copy aria-hidden="true" />
      )}
    </Button>
  )
}
