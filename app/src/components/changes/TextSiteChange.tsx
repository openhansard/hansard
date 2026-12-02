const INLINE_CODE_PATTERN = /`([^`]+)`/

interface TextSiteChangeProps {
  text: string
}

export function TextSiteChange({ text }: TextSiteChangeProps) {
  return text.split(INLINE_CODE_PATTERN).map((part, index) =>
    index % 2 === 0 ? (
      part
    ) : (
      <code key={index} className="font-mono whitespace-nowrap">
        {part}
      </code>
    )
  )
}
