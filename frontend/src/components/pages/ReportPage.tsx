import { DataTable } from '../DataTable'
import { KpiGrid } from '../KpiGrid'
import { MarkdownBody } from '../MarkdownBody'
import { EmptyState } from '../ui/EmptyState'
import { Panel } from '../ui/Card'
import { SectionDivider } from '../ui/SectionDivider'
import { Headline } from '../ui/Typography'
import { useReport } from '../../hooks/queries'
import { useRevealOnScroll } from '../../hooks/useRevealOnScroll'

export function ReportPage() {
  const { data, isLoading, error } = useReport()
  const { ref, className } = useRevealOnScroll<HTMLDivElement>()

  if (isLoading) {
    return (
      <Panel>
        <EmptyState>Loading report…</EmptyState>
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
        <EmptyState>
          Generate an AI summary from the sidebar to view the Cyber Intelligence Report.
        </EmptyState>
      </Panel>
    )
  }

  const report = data.report
  return (
    <Panel ref={ref} className={className}>
      <KpiGrid kpis={data.kpis} />
      <SectionDivider />
      <MarkdownBody text={report?.executive_summary} />
      {(report?.sections || []).map((section) => (
        <div className="section-block" key={section.title}>
          <Headline as="h3" size="section">
            {section.title}
          </Headline>
          {(section.tables || []).map((t, i) => (
            <div key={`${t.title}-${i}`}>
              <h4 className="eyebrow" style={{ marginTop: 16 }}>
                {t.title}
              </h4>
              <DataTable table={t.table || t} />
            </div>
          ))}
          <MarkdownBody text={section.analysis} />
        </div>
      ))}
    </Panel>
  )
}
