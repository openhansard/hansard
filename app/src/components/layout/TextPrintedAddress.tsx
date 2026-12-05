import { useLocation } from '@tanstack/react-router'

export function TextPrintedAddress() {
  const pathname = useLocation({ select: (location) => location.pathname })

  return (
    <p className="hidden text-sm print:mt-8 print:block">
      {window.location.origin}
      {pathname}
    </p>
  )
}
