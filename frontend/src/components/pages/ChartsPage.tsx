import { useEffect, useState } from 'react'
import Plot from 'react-plotly.js'
import { KpiGrid } from '../KpiGrid'
import { Button } from '../ui/Button'
import { EmptyState } from '../ui/EmptyState'
import { Panel } from '../ui/Card'
import { SectionDivider } from '../ui/SectionDivider'
import { useCharts, usePdfJob, useStartPdf } from '../../hooks/queries'
import { useToast } from '../Toast'

const plotLayout = {
  paper_bgcolor: 'transparent',
  plot_bgcolor: 'transparent',
  font: { color: '#9B9FA6', family: 'Inter, sans-serif' },
  title: { font: { color: '#F5F5F3', size: 14 } },
  xaxis: { gridcolor: '#232427', zerolinecolor: '#232427', color: '#5C6066' },
  yaxis: { gridcolor: '#232427', zerolinecolor: '#232427', color: '#5C6066' },
  colorway: ['#3DDC97', '#E8A15C', '#9B9FA6', '#2A8F68', '#F5F5F3'],
}

export function ChartsPage() {
  const { data, isLoading, error } = useCharts()
  const startPdf = useStartPdf()
  const { toast } = useToast()
  const [pdfJobId, setPdfJobId] = useState<string | null>(null)
  const pdfJob = usePdfJob(pdfJobId)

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
        <EmptyState>Loading charts…</EmptyState>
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
  if (!data?.ready) {
    return (
      <Panel>
        <EmptyState>Run a generate job to populate infographics.</EmptyState>
      </Panel>
    )
  }

  return (
    <Panel>
      <KpiGrid kpis={data.kpis} />
      <div className="toolbar">
        <Button
          variant="primary"
          onClick={async () => {
            try {
              toast('Starting PDF…')
              const { job_id } = await startPdf.mutateAsync('charts')
              setPdfJobId(job_id)
            } catch (err) {
              toast(err instanceof Error ? err.message : 'PDF failed')
            }
          }}
        >
          Generate Charts Summary PDF
        </Button>
      </div>
      <SectionDivider />
      <div className="chart-grid">
        {(data.charts || []).map((chart, idx) => {
          const isPie = idx % 2 === 1
          return (
            <div className="chart-box" key={`${chart.title}-${idx}`}>
              <Plot
                data={[
                  isPie
                    ? {
                        type: 'pie',
                        labels: chart.labels,
                        values: chart.values,
                        hole: 0.35,
                        marker: {
                          colors: ['#3DDC97', '#E8A15C', '#5C6066', '#2A8F68', '#9B9FA6'],
                        },
                      }
                    : {
                        type: 'bar',
                        x: chart.labels,
                        y: chart.values,
                        marker: { color: '#3DDC97' },
                      },
                ]}
                layout={{
                  ...plotLayout,
                  title: { text: chart.title, font: { color: '#F5F5F3', size: 14 } },
                  margin: { t: 40, r: 20, b: 60, l: 40 },
                  autosize: true,
                }}
                config={{ responsive: true, displayModeBar: false }}
                style={{ width: '100%', height: '100%' }}
                useResizeHandler
              />
            </div>
          )
        })}
      </div>
    </Panel>
  )
}
