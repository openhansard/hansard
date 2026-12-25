import { buildTextChangeNoticeText } from '@/lib/textChangeNotice'

interface NoticeTextChangeProps {
  foundDate: string
}

export function NoticeTextChange({ foundDate }: NoticeTextChangeProps) {
  return (
    <p className="text-muted-foreground my-6 max-w-prose scroll-mt-24 text-sm first:mt-0">
      {buildTextChangeNoticeText(foundDate)}
    </p>
  )
}
