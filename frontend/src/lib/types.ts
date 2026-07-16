export type BrandColors = {
  primary?: string
  secondary?: string
  background?: string
  text?: string
  muted_text?: string
  border?: string
  [key: string]: string | undefined
}

export type AuthUser = {
  brand: string
  username: string
  customer_id: string
  customer_name: string
  customer_address: string
  active_base_url: string
}

export type MeResponse =
  | { authenticated: false }
  | { authenticated: true; user: AuthUser; colors: BrandColors }

export type Customer = {
  id: string
  name: string
  address: string
  url: string
}

export type QueryDef = {
  name: string
  index: string
  fields: string[]
  key_field?: string | null
  query: unknown
}

export type QueryMap = Record<string, Record<string, QueryDef[]>>

export type TablePayload = {
  columns?: string[]
  rows?: Record<string, unknown>[]
  title?: string
  table?: TablePayload
}

export type ReportSection = {
  title: string
  analysis?: string
  tables?: Array<{ title: string; table?: TablePayload } & TablePayload>
}

export type Kpis = {
  total_entries?: number
  unique_hosts?: number
  avg_level?: number
  max_level?: number
  top_alert?: string
}

export type JobStatus = {
  id: string
  status: 'pending' | 'running' | 'completed' | 'failed' | string
  progress?: number
  message?: string
  error?: string
  result?: { logs?: string[] }
}

export type GeneratePayload = {
  customer_id: string
  main_category: string
  sub_category: string
  selected_query_names: string[]
  selected_fields: string[]
  fields_to_visualize: string[]
  custom_instructions: string
  customer_address: string
  run_ml: boolean
  days: number
  report_duration_text: string
  custom_start: string | null
  custom_end: string | null
  selected_key_values_map: Record<string, string[]>
  key_field_map: Record<string, string>
}

export type AgentFilters = Record<string, { values: string[]; working_field?: string }>

export type ChartItem = {
  title: string
  labels: string[]
  values: number[]
}

export type EntitySummary = {
  id: string
  label: string
  aliases?: Record<string, string[]>
  sources?: string[]
}

export type ChatMessage = {
  role: 'user' | 'assistant' | string
  content: string
}
