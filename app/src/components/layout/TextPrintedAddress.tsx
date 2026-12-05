import { useLocation } from '@tanstack/react-router'

export function TextPrintedAddress() {
  // The router decodes location.pathname, which turns a report slug's %23
  // into #, so the printed address would break. location.href keeps the
  // path encoded as the address bar shows it.
  const encodedPathname = useLocation({
    select: (location) => location.href.split(/[?#]/, 1)[0],
  })

  return (
    <p className="hidden text-sm print:mt-8 print:block">
      {window.location.origin}
      {encodedPathname}
    </p>
  )
}
