import { createFileRoute } from '@tanstack/react-router'
import { MlPage } from '../../components/pages/MlPage'

export const Route = createFileRoute('/_authenticated/ml')({
  component: MlPage,
})
