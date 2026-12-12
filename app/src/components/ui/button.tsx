import { cn } from '@/lib/utils'
import { cva, type VariantProps } from 'class-variance-authority'
import { Slot } from 'radix-ui'
import * as React from 'react'

const buttonVariants = cva(
  "inline-flex shrink-0 items-center justify-center gap-2 rounded-md text-sm font-medium whitespace-nowrap transition-colors duration-150 outline-hidden focus-visible:outline-1 focus-visible:outline-solid focus-visible:outline-ring focus-visible:outline-offset-2 aria-invalid:border-destructive disabled:pointer-events-none disabled:opacity-50 [&_svg]:pointer-events-none [&_svg]:shrink-0 [&_svg:not([class*='size-'])]:size-4",
  {
    variants: {
      variant: {
        default:
          'border border-primary-rest-border bg-primary-rest text-primary-foreground hover:bg-primary-hover active:bg-primary-active focus-visible:outline-hidden focus-visible:border-ring',
        destructive:
          'bg-destructive text-destructive-foreground hover:bg-destructive-hover active:bg-destructive-active',
        outline:
          'border border-input bg-background text-foreground hover:bg-accent hover:text-accent-foreground active:bg-secondary-active focus-visible:outline-hidden focus-visible:border-ring',
        secondary:
          'bg-secondary text-secondary-foreground hover:bg-secondary-hover active:bg-secondary-active',
        ghost:
          'hover:bg-accent hover:text-accent-foreground active:bg-secondary-active',
        field:
          'border border-input bg-transparent font-normal text-foreground justify-between hover:bg-accent hover:text-accent-foreground active:bg-secondary-active focus-visible:outline-hidden focus-visible:border-ring',
        quiet:
          'text-muted-foreground hover:bg-accent hover:text-accent-foreground active:bg-secondary-active',
        'quiet-toggle':
          'text-muted-foreground hover:bg-accent hover:text-accent-foreground active:bg-secondary-active data-[state=open]:bg-accent data-[state=open]:text-accent-foreground',
        'quiet-outline':
          'border border-separator bg-background text-muted-foreground hover:border-border hover:bg-accent hover:text-accent-foreground active:bg-secondary-active focus-visible:outline-hidden focus-visible:border-ring',
        link: 'text-link underline-offset-4 hover:underline focus-visible:outline-hidden focus-visible:underline focus-visible:decoration-ring',
        inverse:
          'border border-band-border bg-transparent text-band-foreground hover:bg-band-hover active:bg-band-active focus-visible:outline-hidden focus-visible:border-band-ring',
      },
      size: {
        default: 'h-9 px-4 py-2 has-[>svg]:px-3',
        xs: "h-6 gap-1 px-2 text-xs any-pointer-coarse:h-8 [&_svg:not([class*='size-'])]:size-3",
        sm: 'h-8 gap-2 px-3 has-[>svg]:px-2',
        lg: 'h-10 px-6 has-[>svg]:px-4',
        xl: 'h-11 px-6 has-[>svg]:px-4',
        icon: 'size-9',
        'icon-xs': 'size-6 any-pointer-coarse:size-8',
        'icon-sm': 'size-8 any-pointer-coarse:size-11',
        'icon-lg': 'size-10',
        'icon-touch': 'size-9 any-pointer-coarse:size-11',
        touch: 'h-9 gap-1.5 pr-3 pl-2.5 any-pointer-coarse:h-11',
        'icon-line': 'relative size-7 after:absolute after:-inset-2',
        'full-row': 'h-11 w-full justify-start gap-2 px-2 font-normal',
      },
    },
    defaultVariants: {
      variant: 'default',
      size: 'default',
    },
  }
)

function Button({
  className,
  variant = 'default',
  size = 'default',
  asChild = false,
  ...props
}: React.ComponentProps<'button'> &
  VariantProps<typeof buttonVariants> & {
    asChild?: boolean
  }) {
  const Comp = asChild ? Slot.Root : 'button'

  return (
    <Comp
      data-slot="button"
      data-variant={variant}
      data-size={size}
      className={cn(buttonVariants({ variant, size, className }))}
      {...props}
    />
  )
}

export { Button, buttonVariants }
