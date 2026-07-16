import { createFileRoute } from '@tanstack/react-router'
import { ForensicPage } from '../../components/pages/ForensicPage'

export const Route = createFileRoute('/_authenticated/forensic')({
  component: ForensicPage,
})
