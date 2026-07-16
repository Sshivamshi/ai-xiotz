import { useEffect, useRef } from 'react'
import { useMutation, useQuery, useQueryClient } from '@tanstack/react-query'
import { api } from '../lib/api'
import { applyTheme } from '../lib/theme'
import type {
  AgentFilters,
  AuthUser,
  BrandColors,
  ChartItem,
  ChatMessage,
  Customer,
  EntitySummary,
  GeneratePayload,
  JobStatus,
  Kpis,
  MeResponse,
  QueryMap,
  ReportSection,
  TablePayload,
} from '../lib/types'

export const queryKeys = {
  me: ['auth', 'me'] as const,
  catalog: ['catalog'] as const,
  report: ['report'] as const,
  risk: ['risk'] as const,
  charts: ['charts'] as const,
  ml: ['ml'] as const,
  entities: ['entities'] as const,
  entity: (id: string) => ['entity', id] as const,
  forensic: ['forensic', 'status'] as const,
  job: (id: string) => ['job', id] as const,
}

export function useMe() {
  return useQuery({
    queryKey: queryKeys.me,
    queryFn: () => api<MeResponse>('/api/auth/me'),
    staleTime: 30_000,
  })
}

export function useSetBrand() {
  return useMutation({
    mutationFn: (brand: string) =>
      api<{ brand: string; colors: BrandColors }>('/api/auth/brand', {
        method: 'POST',
        body: { brand },
      }),
    onSuccess: (data) => applyTheme(data.colors),
  })
}

export function useLogin() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (body: { brand: string; username: string; password: string }) =>
      api<{ ok: boolean; user: AuthUser; colors: BrandColors }>('/api/auth/login', {
        method: 'POST',
        body,
      }),
    onSuccess: (data) => {
      applyTheme(data.colors)
      qc.setQueryData(queryKeys.me, {
        authenticated: true,
        user: data.user,
        colors: data.colors,
      } satisfies MeResponse)
    },
  })
}

export function useLogout() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: () => api('/api/auth/logout', { method: 'POST', body: {} }),
    onSuccess: () => {
      qc.clear()
    },
  })
}

export function useCatalog() {
  return useQuery({
    queryKey: queryKeys.catalog,
    queryFn: async () => {
      const [customers, queries] = await Promise.all([
        api<{ customers: Customer[] }>('/api/catalog/customers'),
        api<{ query_map: QueryMap }>('/api/catalog/queries'),
      ])
      return { customers: customers.customers, queryMap: queries.query_map }
    },
  })
}

export function useLoadAgents() {
  return useMutation({
    mutationFn: (body: {
      main_category: string
      sub_category: string
      selected_query_names: string[]
      days: number
      custom_start: string | null
      custom_end: string | null
    }) =>
      api<{ filters: AgentFilters }>('/api/filters/agents', {
        method: 'POST',
        body,
      }),
  })
}

export function useStartGenerate() {
  return useMutation({
    mutationFn: (body: GeneratePayload) =>
      api<{ job_id: string }>('/api/jobs/generate', {
        method: 'POST',
        body,
      }),
  })
}

export function useJob(
  jobId: string | null,
  handlers?: {
    onComplete?: (job: JobStatus) => void
    onFailed?: (job: JobStatus) => void
  },
) {
  const qc = useQueryClient()
  const settledRef = useRef<string | null>(null)
  const query = useQuery({
    queryKey: queryKeys.job(jobId || ''),
    queryFn: () => api<JobStatus>(`/api/jobs/${jobId}`),
    enabled: !!jobId,
    refetchInterval: (q) => {
      const status = q.state.data?.status
      if (status === 'completed' || status === 'failed') return false
      return 1500
    },
  })

  useEffect(() => {
    settledRef.current = null
  }, [jobId])

  useEffect(() => {
    const job = query.data
    if (!job || !jobId) return
    if (job.status !== 'completed' && job.status !== 'failed') return
    if (settledRef.current === jobId) return
    settledRef.current = jobId
    if (job.status === 'completed') {
      void qc.invalidateQueries({ queryKey: queryKeys.report })
      void qc.invalidateQueries({ queryKey: queryKeys.risk })
      void qc.invalidateQueries({ queryKey: queryKeys.charts })
      void qc.invalidateQueries({ queryKey: queryKeys.ml })
      void qc.invalidateQueries({ queryKey: queryKeys.forensic })
      void qc.invalidateQueries({ queryKey: queryKeys.entities })
      handlers?.onComplete?.(job)
    } else {
      handlers?.onFailed?.(job)
    }
  }, [query.data, jobId, qc, handlers])

  return query
}

export function useReport() {
  return useQuery({
    queryKey: queryKeys.report,
    queryFn: () =>
      api<{
        ready: boolean
        kpis?: Kpis
        report?: {
          executive_summary?: string
          sections?: ReportSection[]
        }
      }>('/api/report/current'),
  })
}

export function useCharts() {
  return useQuery({
    queryKey: queryKeys.charts,
    queryFn: () =>
      api<{ ready: boolean; kpis?: Kpis; charts?: ChartItem[] }>('/api/charts/data'),
  })
}

export function useRisk() {
  return useQuery({
    queryKey: queryKeys.risk,
    queryFn: () =>
      api<{
        ready: boolean
        kpis?: Kpis
        risk_index?: number
        risk_rating?: string
        host_synopsis?: Record<
          string,
          { risk_score?: unknown; key_findings?: string; recommendation?: string }
        >
        prediction_summary?: string
      }>('/api/risk/current'),
  })
}

export function useMl() {
  return useQuery({
    queryKey: queryKeys.ml,
    queryFn: () =>
      api<{
        ready: boolean
        hit_count?: number
        top_entities?: Record<string, Array<{ value: string; count: number }>>
        clusters?: Record<string, { count?: number; length?: number } | unknown[]>
        cluster_keywords?: Record<string, string>
        anomalies?: unknown[]
      }>('/api/ml/current'),
  })
}

export function useEntities(enabled = false) {
  return useQuery({
    queryKey: queryKeys.entities,
    queryFn: () =>
      api<{ entities: EntitySummary[]; entity_count?: number }>(
        '/api/entities?refresh=true',
      ),
    enabled,
  })
}

export function useEntityDetail(entityId: string | null) {
  return useQuery({
    queryKey: queryKeys.entity(entityId || ''),
    queryFn: () =>
      api<{
        entity: EntitySummary & { aliases?: Record<string, string[]> }
        scope_note?: string
        sections?: Array<{
          category: string
          subcategory: string
          tables?: Array<{ title: string; table?: TablePayload } & TablePayload>
        }>
      }>(`/api/entities/${encodeURIComponent(entityId!)}`),
    enabled: !!entityId,
  })
}

export function useForensicStatus() {
  return useQuery({
    queryKey: queryKeys.forensic,
    queryFn: () =>
      api<{
        ready: boolean
        messages?: ChatMessage[]
        suggested_questions?: string[]
      }>('/api/forensic/status'),
  })
}

export function useForensicChat() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: (message: string) =>
      api<{ messages: ChatMessage[]; suggested_questions?: string[] }>(
        '/api/forensic/chat',
        { method: 'POST', body: { message } },
      ),
    onSuccess: (data) => {
      qc.setQueryData(queryKeys.forensic, (prev: unknown) => ({
        ...(typeof prev === 'object' && prev ? prev : {}),
        ready: true,
        messages: data.messages,
        suggested_questions: data.suggested_questions,
      }))
    },
  })
}

export function useClearForensicChat() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: () => api('/api/forensic/clear', { method: 'POST', body: {} }),
    onSuccess: () => {
      void qc.invalidateQueries({ queryKey: queryKeys.forensic })
    },
  })
}

export function useStartPdf() {
  return useMutation({
    mutationFn: (kind: 'charts' | 'report') =>
      api<{ job_id: string }>('/api/pdf/generate', {
        method: 'POST',
        body: { kind },
      }),
  })
}

export function usePdfJob(jobId: string | null) {
  return useQuery({
    queryKey: ['pdf-job', jobId],
    queryFn: () => api<JobStatus>(`/api/jobs/${jobId}`),
    enabled: !!jobId,
    refetchInterval: (q) => {
      const status = q.state.data?.status
      if (status === 'completed' || status === 'failed') return false
      return 1500
    },
  })
}
