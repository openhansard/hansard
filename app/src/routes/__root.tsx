import { ButtonJumpToTop } from '@/components/layout/ButtonJumpToTop'
import { SiteFooter } from '@/components/layout/SiteFooter'
import { SiteHeader } from '@/components/layout/SiteHeader'
import { TextPrintedAddress } from '@/components/layout/TextPrintedAddress'
import { TooltipProvider } from '@/components/ui/tooltip'
import type { QueryClient } from '@tanstack/react-query'
import { createRootRouteWithContext, Outlet } from '@tanstack/react-router'
import { TanStackRouterDevtools } from '@tanstack/react-router-devtools'

interface RouterContext {
  queryClient: QueryClient
}

export const Route = createRootRouteWithContext<RouterContext>()({
  component: () => (
    <TooltipProvider>
      <div className="flex min-h-screen flex-col">
        <a
          href="#main"
          className="bg-background text-link focus-visible:outline-ring sr-only rounded-sm px-4 py-2 outline-hidden focus:not-sr-only focus:absolute focus:top-2 focus:left-2 focus:z-50 focus-visible:outline-1 focus-visible:outline-offset-2 focus-visible:outline-solid print:hidden"
        >
          Skip to content
        </a>
        <SiteHeader />
        <main
          id="main"
          tabIndex={-1}
          className="max-w-page-xl mx-auto flex w-full flex-1 flex-col px-5 py-8 outline-hidden sm:px-6 md:px-7"
        >
          <Outlet />
          <TextPrintedAddress />
        </main>
        <SiteFooter />
        <ButtonJumpToTop />
        {import.meta.env.DEV && <TanStackRouterDevtools />}
      </div>
    </TooltipProvider>
  ),
})
