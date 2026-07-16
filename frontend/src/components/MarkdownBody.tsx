import { marked } from 'marked'

export function MarkdownBody({ text }: { text?: string | null }) {
  if (!text) return null
  const html = marked.parse(text, { async: false }) as string
  return <div className="markdown-body" dangerouslySetInnerHTML={{ __html: html }} />
}
