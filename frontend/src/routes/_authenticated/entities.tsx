import { createFileRoute } from '@tanstack/react-router'
import { EntitiesPage } from '../../components/pages/EntitiesPage'

export const Route = createFileRoute('/_authenticated/entities')({
  component: EntitiesPage,
})
