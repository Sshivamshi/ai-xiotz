import { createFileRoute, redirect } from '@tanstack/react-router'
import { queryKeys } from '../hooks/queries'
import { api } from '../lib/api'
import type { MeResponse } from '../lib/types'

export const Route = createFileRoute('/')({
  beforeLoad: async ({ context }) => {
    const me = await context.queryClient.ensureQueryData({
      queryKey: queryKeys.me,
      queryFn: () => api<MeResponse>('/api/auth/me'),
    })
    if (me.authenticated) {
      throw redirect({ to: '/report' })
    }
    throw redirect({ to: '/login' })
  },
})
