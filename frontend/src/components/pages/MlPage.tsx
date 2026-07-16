import { useMemo } from 'react'
import { DataTable } from '../DataTable'
import { EmptyState } from '../ui/EmptyState'
import { Panel } from '../ui/Card'
import { SectionDivider } from '../ui/SectionDivider'
import { Headline } from '../ui/Typography'
import { useMl } from '../../hooks/queries'
import type { TablePayload } from '../../lib/types'

export function MlPage() {
  const { data, isLoading, error } = useMl()

  const entityTables = useMemo(() => {
    return Object.entries(data?.top_entities || {}).map(([label, rows]) => ({
      label,
      table: {
        columns: ['Value', 'Count'],
        rows: rows.map((r) => ({ Value: r.value, Count: r.count })),
      } satisfies TablePayload,
    }))
  }, [data?.top_entities])

  if (isLoading) {
    return (
      <Panel>
        <EmptyState>Loading ML…</EmptyState>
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
        <EmptyState>Generate a report (with ML) to view analytics.</EmptyState>
      </Panel>
    )
  }

  const clusters = Object.entries(data.clusters || {})

  return (
    <Panel>
      <p className="mono text-secondary">{data.hit_count || 0} events analyzed</p>
      <Headline as="h3" size="section">
        Top Detected Entities
      </Headline>
      {entityTables.length === 0 ? (
        <p className="hint">No entities</p>
      ) : (
        entityTables.map(({ label, table }) => (
          <div className="section-block" key={label}>
            <h4 className="eyebrow">{label}</h4>
            <DataTable table={table} />
          </div>
        ))
      )}
      <SectionDivider />
      <Headline as="h3" size="section">
        Log Clusters (DBSCAN)
      </Headline>
      <div className="kpi-grid">
        {clusters.length === 0 ? (
          <p className="hint">No clusters</p>
        ) : (
          clusters.map(([label, info]) => {
            const count =
              info && typeof info === 'object' && !Array.isArray(info) && 'count' in info
                ? (info as { count?: number }).count
                : Array.isArray(info)
                  ? info.length
                  : 0
            return (
              <div className="kpi" key={label}>
                <span>Cluster {label}</span>
                <strong>{count ?? 0}</strong>
                <small className="hint">{(data.cluster_keywords || {})[label] || ''}</small>
              </div>
            )
          })
        )}
      </div>
      <SectionDivider />
      <Headline as="h3" size="section">
        Anomalies (Isolation Forest)
      </Headline>
      <p className="hint">
        <span className="mono">{(data.anomalies || []).length}</span> anomalies surfaced (sample
        below)
      </p>
      <pre className="anomaly-pre">
        {JSON.stringify((data.anomalies || []).slice(0, 5), null, 2)}
      </pre>
    </Panel>
  )
}
