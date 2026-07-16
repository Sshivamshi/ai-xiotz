import { Link } from '@tanstack/react-router'
import { Eyebrow, MixedHeadline } from './ui/Typography'

const NAV = [
  { to: '/report', label: 'Report' },
  { to: '/charts', label: 'Infographics' },
  { to: '/risk', label: 'Risk' },
  { to: '/forensic', label: 'Forensic' },
  { to: '/entities', label: 'Entities' },
  { to: '/ml', label: 'ML' },
] as const

export function Topbar() {
  return (
    <header className="topbar">
      <div className="topbar-head">
        <div>
          <Eyebrow>xIoTz</Eyebrow>
          <MixedHeadline
            as="h1"
            size="section"
            before="Intelligent"
            emph="Cyber"
            after="Operation Center"
          />
          <p className="lede">
            Cross-category security intelligence, risk forecasting, and forensic investigation.
          </p>
        </div>
      </div>
      <nav className="nav-tabs" aria-label="Workspace sections">
        {NAV.map((item) => (
          <Link
            key={item.to}
            to={item.to}
            className="nav-link"
            activeProps={{ className: 'nav-link active' }}
          >
            {item.label}
          </Link>
        ))}
      </nav>
    </header>
  )
}
