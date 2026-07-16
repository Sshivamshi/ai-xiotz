import { useEffect, useState } from 'react'
import { useForm } from '@tanstack/react-form'
import {
  useClearForensicChat,
  useForensicChat,
  useForensicStatus,
  usePdfJob,
  useStartPdf,
} from '../../hooks/queries'
import { useToast } from '../Toast'
import { Button } from '../ui/Button'
import { EmptyState } from '../ui/EmptyState'
import { Panel } from '../ui/Card'
import { Headline } from '../ui/Typography'

export function ForensicPage() {
  const { data, isLoading, error } = useForensicStatus()
  const chat = useForensicChat()
  const clearChat = useClearForensicChat()
  const startPdf = useStartPdf()
  const { toast } = useToast()
  const [pdfJobId, setPdfJobId] = useState<string | null>(null)
  const pdfJob = usePdfJob(pdfJobId)

  const form = useForm({
    defaultValues: { message: '' },
    onSubmit: async ({ value, formApi }) => {
      const message = value.message.trim()
      if (!message) return
      try {
        await chat.mutateAsync(message)
        formApi.reset()
      } catch (err) {
        toast(err instanceof Error ? err.message : 'Chat failed')
      }
    },
  })

  useEffect(() => {
    if (!pdfJob.data || !pdfJobId) return
    if (pdfJob.data.status === 'completed') {
      window.location.href = `/api/pdf/download/${pdfJobId}`
      setPdfJobId(null)
    } else if (pdfJob.data.status === 'failed') {
      toast(pdfJob.data.error || 'PDF failed')
      setPdfJobId(null)
    }
  }, [pdfJob.data, pdfJobId, toast])

  if (isLoading) {
    return (
      <Panel>
        <EmptyState>Loading forensic…</EmptyState>
      </Panel>
    )
  }
  if (error) {
    return (
      <Panel>
        <EmptyState>{(error as Error).message}</EmptyState>
      </Panel>
    )
  }

  const ready = !!data?.ready
  const messages = data?.messages || []
  const suggestions = data?.suggested_questions || []

  return (
    <Panel>
      <div className="toolbar">
        <a href="/api/forensic/download/evidence">
          <Button variant="primary" disabled={!ready}>
            Download Evidence JSON
          </Button>
        </a>
        <a href="/api/forensic/download/synopsis">
          <Button variant="secondary" disabled={!ready}>
            Download Synopsis JSON
          </Button>
        </a>
        <Button
          variant="accent"
          disabled={!ready}
          onClick={async () => {
            try {
              toast('Starting PDF…')
              const { job_id } = await startPdf.mutateAsync('report')
              setPdfJobId(job_id)
            } catch (err) {
              toast(err instanceof Error ? err.message : 'PDF failed')
            }
          }}
        >
          Generate Intelligence PDF
        </Button>
        <Button variant="ghost" onClick={() => void clearChat.mutateAsync()}>
          Clear Chat
        </Button>
      </div>

      <Headline as="h3" size="section">
        Forensic Chat Assistant
      </Headline>
      <div className="suggest">
        {suggestions.map((q) => (
          <button
            key={q}
            type="button"
            className="suggest-btn"
            onClick={() => form.setFieldValue('message', q)}
          >
            {q}
          </button>
        ))}
      </div>
      <div className="chat-box">
        {messages.length === 0 ? (
          <div className="hint">Ask a question about the retrieved evidence.</div>
        ) : (
          messages.map((m, i) => (
            <div key={`${m.role}-${i}`} className={`bubble ${m.role}`}>
              {m.content}
            </div>
          ))
        )}
      </div>
      <form
        className="chat-form"
        onSubmit={(e) => {
          e.preventDefault()
          void form.handleSubmit()
        }}
      >
        <form.Field name="message">
          {(field) => (
            <input
              placeholder="Ask about the evidence…"
              disabled={!ready || chat.isPending}
              value={field.state.value}
              onChange={(e) => field.handleChange(e.target.value)}
            />
          )}
        </form.Field>
        <Button type="submit" variant="primary" disabled={!ready || chat.isPending}>
          Send
        </Button>
      </form>
      {!ready ? (
        <p className="hint" style={{ marginTop: 12 }}>
          Generate a report first to activate forensic chat and downloads.
        </p>
      ) : null}
    </Panel>
  )
}
