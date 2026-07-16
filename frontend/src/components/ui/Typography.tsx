import type { ReactNode } from 'react'

export function Eyebrow({ children }: { children: ReactNode }) {
  return <p className="eyebrow">{children}</p>
}

type HeadlineProps = {
  as?: 'h1' | 'h2' | 'h3'
  size?: 'display' | 'section'
  children: ReactNode
  className?: string
}

export function Headline({
  as: Tag = 'h1',
  size = 'section',
  children,
  className = '',
}: HeadlineProps) {
  const sizeClass = size === 'display' ? 'headline--display' : 'headline--section'
  return <Tag className={`headline ${sizeClass} ${className}`.trim()}>{children}</Tag>
}

/** Mixed-weight headline helper: wrap emphasis words in <em> or .emph */
export function MixedHeadline({
  before,
  emph,
  after,
  as = 'h1',
  size = 'display',
}: {
  before?: string
  emph: string
  after?: string
  as?: 'h1' | 'h2' | 'h3'
  size?: 'display' | 'section'
}) {
  return (
    <Headline as={as} size={size}>
      {before ? `${before} ` : null}
      <em className="emph">{emph}</em>
      {after ? ` ${after}` : null}
    </Headline>
  )
}
