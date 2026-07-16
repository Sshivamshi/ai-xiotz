import { createFileRoute, Outlet, redirect } from '@tanstack/react-router'
import { Sidebar } from '../components/Sidebar'
import { Topbar } from '../components/Topbar'
import { queryKeys } from '../hooks/queries'
import { api } from '../lib/api'
import { applyTheme } from '../lib/theme'
import type { MeResponse } from '../lib/types'

export const Route = createFileRoute('/_authenticated')({
  beforeLoad: async ({ context }) => {
    const me = await context.queryClient.ensureQueryData({
      queryKey: queryKeys.me,
      queryFn: () => api<MeResponse>('/api/auth/me'),
    })
    if (!me.authenticated) {
      throw redirect({ to: '/login' })
    }
    applyTheme(me.colors)
    return { user: me.user, colors: me.colors }
  },
  component: AuthenticatedLayout,
})

function AuthenticatedLayout() {
  const { user } = Route.useRouteContext()
  return (
    <div className="app-view">
      <Sidebar user={user} />
      <div className="main">
        <Topbar />
        <main className="content">
          <Outlet />
        </main>
      </div>
    </div>
  )
}
