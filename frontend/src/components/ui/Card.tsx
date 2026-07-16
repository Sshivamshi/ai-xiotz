import { forwardRef, type HTMLAttributes, type ReactNode } from 'react'

type Props = HTMLAttributes<HTMLDivElement> & {
  children: ReactNode
}

export const Card = forwardRef<HTMLDivElement, Props>(function Card(
  { children, className = '', ...rest },
  ref,
) {
  return (
    <div ref={ref} className={`card ${className}`.trim()} {...rest}>
      {children}
    </div>
  )
})

export const Panel = forwardRef<HTMLDivElement, Props>(function Panel(
  { children, className = '', ...rest },
  ref,
) {
  return (
    <div ref={ref} className={`panel ${className}`.trim()} {...rest}>
      {children}
    </div>
  )
})
