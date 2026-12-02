import { Section, SectionExample } from '@/components/design/Section'
import { NoticeEmpty } from '@/components/layout/NoticeEmpty'
import { NoticeError } from '@/components/layout/NoticeError'
import { PageHeader } from '@/components/layout/PageHeader'
import {
  Breadcrumb,
  BreadcrumbItem,
  BreadcrumbLink,
  BreadcrumbList,
  BreadcrumbPage,
  BreadcrumbSeparator,
} from '@/components/ui/breadcrumb'
import { Button } from '@/components/ui/button'
import { noop } from '@/lib/utils'
import { Link } from '@tanstack/react-router'
import { SearchX } from 'lucide-react'

const SAMPLE_BREADCRUMB = (
  <Breadcrumb>
    <BreadcrumbList>
      <BreadcrumbItem>
        <BreadcrumbLink asChild>
          <Link to="/">Home</Link>
        </BreadcrumbLink>
      </BreadcrumbItem>
      <BreadcrumbSeparator />
      <BreadcrumbItem>
        <BreadcrumbLink asChild>
          <Link to="/sittings">Sittings</Link>
        </BreadcrumbLink>
      </BreadcrumbItem>
      <BreadcrumbSeparator />
      <BreadcrumbItem>
        <BreadcrumbPage>12 October 1993</BreadcrumbPage>
      </BreadcrumbItem>
    </BreadcrumbList>
  </Breadcrumb>
)

export function SectionLayout() {
  return (
    <Section
      id="layout"
      title="Layout"
      description="Page header and page-level notices."
    >
      <SectionExample label="PageHeader, title only">
        <div className="w-full">
          <PageHeader title="Sittings" />
        </div>
      </SectionExample>
      <SectionExample label="PageHeader with description, breadcrumb and actions">
        <div className="w-full">
          <PageHeader
            title="Sitting of 12 October 1993"
            description="Debates, questions and statements from this sitting of Parliament."
            breadcrumb={SAMPLE_BREADCRUMB}
            actions={
              <>
                <Button variant="outline">Copy citation</Button>
                <Button>Read on the official record</Button>
              </>
            }
          />
        </div>
      </SectionExample>
      <p className="text-muted-foreground text-sm font-medium">
        NoticeEmpty without an action
      </p>
      <NoticeEmpty
        icon={SearchX}
        title="No speeches found"
        description="Nothing matches this search. Try a different word or a wider date range."
        level="h3"
      />
      <p className="text-muted-foreground text-sm font-medium">
        NoticeEmpty with an action
      </p>
      <NoticeEmpty
        icon={SearchX}
        title="No speeches found"
        description="Nothing matches this search. Try a different word or a wider date range."
        level="h3"
        action={<Button variant="outline">Clear filters</Button>}
      />
      <p className="text-muted-foreground text-sm font-medium">NoticeError</p>
      <NoticeError
        title="Couldn't load the speeches"
        description="Try again in a moment."
        onRetry={noop}
        isRetrying={false}
        level="h3"
      />
    </Section>
  )
}
