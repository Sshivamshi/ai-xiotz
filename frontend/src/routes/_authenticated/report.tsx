import { createFileRoute } from '@tanstack/react-router'
import { ReportPage } from '../../components/pages/ReportPage'

export const Route = createFileRoute('/_authenticated/report')({
  component: ReportPage,
})
