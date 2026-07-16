import { createFileRoute } from '@tanstack/react-router'
import { RiskPage } from '../../components/pages/RiskPage'

export const Route = createFileRoute('/_authenticated/risk')({
  component: RiskPage,
})
