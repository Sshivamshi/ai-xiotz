import { useMemo, useState } from 'react'
import { DataTable } from '../DataTable'
import { Button } from '../ui/Button'
import { EmptyState } from '../ui/EmptyState'
import { Panel } from '../ui/Card'
import { Headline } from '../ui/Typography'
import { useEntities, useEntityDetail } from '../../hooks/queries'

export function EntitiesPage() {
  const [enabled, setEnabled] = useState(false)
  const [search, setSearch] = useState('')
  const [selectedId, setSelectedId] = useState<string | null>(null)
  const entitiesQuery = useEntities(enabled)
  const detail = useEntityDetail(selectedId)

  const entities = entitiesQuery.data?.entities || []
  const visible = useMemo(() => {
    const term = search.trim().toLowerCase()
    if (!term) return entities
    return entities.filter((e) => {
      const blob = [e.label, ...(Object.values(e.aliases || {}).flat()), ...(e.sources || [])]
        .join(' ')
        .toLowerCase()
      return blob.includes(term)
    })
  }, [entities, search])

  async function loadMap() {
    if (!enabled) {
      setEnabled(true)
      return
    }
    await entitiesQuery.refetch()
  }

  return (
    <Panel className="entity-layout">
      <aside>
        <Button
          variant="primary"
          block
          disabled={entitiesQuery.isFetching}
          onClick={() => void loadMap()}
        >
          Load live entity map
        </Button>
        <input
          placeholder="Search hostname, user, or alias"
          style={{ marginTop: 10 }}
          disabled={!enabled || entities.length === 0}
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        <p className="hint">
          {!enabled
            ? 'Load the live map to inspect entity profiles.'
            : entitiesQuery.isFetching
              ? 'Resolving aliases…'
              : entitiesQuery.error
                ? (entitiesQuery.error as Error).message
                : (
                    <span className="mono">
                      {entitiesQuery.data?.entity_count || entities.length} profiles resolved
                    </span>
                  )}
        </p>
        <div className="entity-list">
          {visible.map((e) => (
            <button
              key={e.id}
              type="button"
              className={`entity-btn ${e.id === selectedId ? 'selected' : ''}`}
              onClick={() => setSelectedId(e.id)}
            >
              <strong>{e.label}</strong>
              <small>{(e.sources || []).join(' • ')}</small>
            </button>
          ))}
          {enabled && !entitiesQuery.isFetching && visible.length === 0 ? (
            <p className="hint">No matching entities.</p>
          ) : null}
        </div>
      </aside>
      <section>
        {!selectedId ? (
          <EmptyState>Select a profile to see matching category summaries.</EmptyState>
        ) : detail.isLoading ? (
          <EmptyState>Loading…</EmptyState>
        ) : detail.error ? (
          <EmptyState>{(detail.error as Error).message}</EmptyState>
        ) : detail.data ? (
          <>
            <Headline as="h2" size="section">
              {detail.data.entity.label}
            </Headline>
            <p className="hint">{detail.data.scope_note}</p>
            <Headline as="h3" size="section">
              Resolved aliases
            </Headline>
            <div className="kpi-grid">
              {Object.entries(detail.data.entity.aliases || {}).map(([role, values]) => (
                <div className="kpi" key={role}>
                  <span>{role.replaceAll('_', ' ')}</span>
                  <div>
                    {(values || []).map((v) => (
                      <span className="chip is-active" key={v} style={{ margin: 2 }}>
                        {v}
                      </span>
                    ))}
                  </div>
                </div>
              ))}
            </div>
            {(detail.data.sections || []).length === 0 ? (
              <div className="hint">No matching category summaries.</div>
            ) : (
              (detail.data.sections || []).map((section, i) => (
                <div className="section-block" key={`${section.category}-${i}`}>
                  <p className="eyebrow">
                    {section.category} / {section.subcategory}
                  </p>
                  {(section.tables || []).map((t, ti) => (
                    <div key={`${t.title}-${ti}`}>
                      <h4 className="eyebrow" style={{ marginTop: 12 }}>
                        {t.title}
                      </h4>
                      <DataTable table={t.table || t} />
                    </div>
                  ))}
                </div>
              ))
            )}
          </>
        ) : null}
      </section>
    </Panel>
  )
}
