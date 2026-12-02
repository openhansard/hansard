import { useDocumentTitle } from '@/hooks/useDocumentTitle'

interface HeadingNoticeProps {
  title: string
  level?: 'h1' | 'h2' | 'h3'
}

// A notice that takes the place of a page heads it with a first-level heading
// and names the tab after it, as PageHeader does for a page that loaded.
export function HeadingNotice({ title, level = 'h2' }: HeadingNoticeProps) {
  const Heading = level
  useDocumentTitle(level === 'h1' ? title : undefined)

  return (
    <Heading
      tabIndex={level === 'h1' ? -1 : undefined}
      className="text-foreground text-base font-semibold outline-hidden"
    >
      {title}
    </Heading>
  )
}
