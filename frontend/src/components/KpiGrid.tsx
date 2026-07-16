import type { Kpis } from '../lib/types'
import { useRevealOnScroll } from '../hooks/useRevealOnScroll'

const ITEMS: Array<{ key: keyof Kpis; label: string; mono?: boolean }> = [
  { key: 'total_entries', label: 'Total Entries' },
  { key: 'unique_hosts', label: 'Unique Hosts' },
  { key: 'avg_level', label: 'Avg Level' },
  { key: 'max_level', label: 'Max Level' },
  { key: 'top_alert', label: 'Top Alert' },
]

export function KpiGrid({ kpis = {} }: { kpis?: Kpis }) {
  const { ref, className } = useRevealOnScroll<HTMLDivElement>()

  return (
    <div ref={ref} className={`kpi-grid ${className}`.trim()}>
      {ITEMS.map((item) => {
        const raw = kpis[item.key]
        const value =
          item.key === 'top_alert'
            ? String(raw || 'N/A')
            : String(raw ?? 0)
        return (
          <div className="kpi" key={item.key}>
            <span>{item.label}</span>
            <strong style={item.key === 'top_alert' ? { fontSize: '0.95rem' } : undefined}>
              {value}
            </strong>
          </div>
        )
      })}
    </div>
  )
}
