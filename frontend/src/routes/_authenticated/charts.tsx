import { createFileRoute } from '@tanstack/react-router'
import { ChartsPage } from '../../components/pages/ChartsPage'

export const Route = createFileRoute('/_authenticated/charts')({
  component: ChartsPage,
})
