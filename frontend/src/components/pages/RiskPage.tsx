import { useMemo } from 'react'
import { DataTable } from '../DataTable'
import { KpiGrid } from '../KpiGrid'
import { MarkdownBody } from '../MarkdownBody'
import { EmptyState } from '../ui/EmptyState'
import { Panel } from '../ui/Card'
import { SectionDivider } from '../ui/SectionDivider'
import { Headline } from '../ui/Typography'
import { useRisk } from '../../hooks/queries'
import type { TablePayload } from '../../lib/types'

export function RiskPage() {
  const { data, isLoading, error } = useRisk()

  const hostTable = useMemo<TablePayload>(() => {
    const hosts = Object.entries(data?.host_synopsis || {})
    return {
      columns: ['Host', 'Risk', 'Findings', 'Recommendation'],
      rows: hosts.map(([host, info]) => ({
        Host: host,
        Risk: info.risk_score,
        Findings: info.key_findings,
        Recommendation: info.recommendation,
      })),
    }
  }, [data?.host_synopsis])

  if (isLoading) {
    return (
      <Panel>
        <EmptyState>Loading risk…</EmptyState>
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
        <EmptyState>Generate a report to view risk predictions.</EmptyState>
      </Panel>
    )
  }

  return (
    <Panel>
      <KpiGrid kpis={data.kpis} />
      <div className="kpi" style={{ marginBottom: 16 }}>
        <span>Cyber Risk Index</span>
        <strong className="mono">
          {data.risk_index}/100 · {data.risk_rating}
        </strong>
      </div>
      <SectionDivider />
      <Headline as="h3" size="section">
        Host Synopsis
      </Headline>
      <DataTable table={hostTable} />
      <Headline as="h3" size="section">
        Predictive Analysis
      </Headline>
      <MarkdownBody text={data.prediction_summary} />
    </Panel>
  )
}
