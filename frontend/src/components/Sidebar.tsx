import { useCallback, useEffect, useMemo, useState } from 'react'
import { useForm } from '@tanstack/react-form'
import { useNavigate } from '@tanstack/react-router'
import {
  useCatalog,
  useJob,
  useLoadAgents,
  useLogout,
  useStartGenerate,
} from '../hooks/queries'
import type { AgentFilters, AuthUser, GeneratePayload } from '../lib/types'
import { useToast } from './Toast'
import { Button } from './ui/Button'

type Props = {
  user: AuthUser
}

function timePayload(
  timeMode: 'quick' | 'custom',
  quickDays: number,
  customStart: string,
  customEnd: string,
) {
  if (timeMode === 'custom') {
    return {
      custom_start: customStart ? new Date(customStart).toISOString().slice(0, 19) : null,
      custom_end: customEnd ? new Date(customEnd).toISOString().slice(0, 19) : null,
      report_duration_text: 'Custom Range',
      days: 7,
    }
  }
  return {
    days: quickDays,
    report_duration_text: `Last ${quickDays} Day(s)`,
    custom_start: null as string | null,
    custom_end: null as string | null,
  }
}

export function Sidebar({ user }: Props) {
  const { toast } = useToast()
  const navigate = useNavigate()
  const catalog = useCatalog()
  const logout = useLogout()
  const loadAgents = useLoadAgents()
  const startGenerate = useStartGenerate()

  const [jobId, setJobId] = useState<string | null>(null)
  const [agentFilters, setAgentFilters] = useState<AgentFilters>({})
  const [selectedAgentValues, setSelectedAgentValues] = useState<Record<string, string[]>>({})

  const customers = catalog.data?.customers ?? []
  const queryMap = catalog.data?.queryMap ?? {}
  const mainCategories = Object.keys(queryMap)

  const form = useForm({
    defaultValues: {
      customer_id: user.customer_id || '',
      customer_address: user.customer_address || '',
      main_category: '',
      sub_category: '',
      selected_query_names: [] as string[],
      selected_fields: [] as string[],
      fields_to_visualize: [] as string[],
      time_mode: 'quick' as 'quick' | 'custom',
      quick_days: 7,
      custom_start: '',
      custom_end: '',
      custom_instructions: '',
    },
    onSubmit: async ({ value }) => {
      if (!value.selected_query_names.length || !value.selected_fields.length) {
        toast('Select at least one query and field')
        return
      }
      const time = timePayload(
        value.time_mode,
        value.quick_days,
        value.custom_start,
        value.custom_end,
      )
      const selected_key_values_map: Record<string, string[]> = {}
      const key_field_map: Record<string, string> = {}
      for (const [key, values] of Object.entries(selectedAgentValues)) {
        if (values.length) {
          selected_key_values_map[key] = values
          key_field_map[key] = agentFilters[key]?.working_field || key
        }
      }
      const payload: GeneratePayload = {
        customer_id: value.customer_id,
        main_category: value.main_category,
        sub_category: value.sub_category,
        selected_query_names: value.selected_query_names,
        selected_fields: value.selected_fields,
        fields_to_visualize: value.fields_to_visualize,
        custom_instructions: value.custom_instructions,
        customer_address: value.customer_address,
        run_ml: true,
        ...time,
        selected_key_values_map,
        key_field_map,
      }
      try {
        const { job_id } = await startGenerate.mutateAsync(payload)
        setJobId(job_id)
      } catch (err) {
        toast(err instanceof Error ? err.message : 'Generate failed')
      }
    },
  })

  // Seed catalog defaults once loaded
  useEffect(() => {
    if (!catalog.data) return
    const mains = Object.keys(catalog.data.queryMap)
    const main = mains[0] || ''
    const features = Object.keys(catalog.data.queryMap[main] || {})
    const sub = features[0] || ''
    const queries = (catalog.data.queryMap[main] || {})[sub] || []
    const selectedQueries = queries.slice(0, 2).map((q) => q.name)
    const fields: string[] = []
    queries
      .filter((q) => selectedQueries.includes(q.name))
      .forEach((q) => {
        ;(q.fields || []).forEach((f) => {
          if (!fields.includes(f)) fields.push(f)
        })
      })
    const customerId =
      form.state.values.customer_id ||
      user.customer_id ||
      catalog.data.customers[0]?.id ||
      ''
    const customer = catalog.data.customers.find((c) => c.id === customerId)
    form.setFieldValue('customer_id', customerId)
    form.setFieldValue('customer_address', customer?.address || user.customer_address || '')
    form.setFieldValue('main_category', main)
    form.setFieldValue('sub_category', sub)
    form.setFieldValue('selected_query_names', selectedQueries)
    form.setFieldValue('selected_fields', fields)
    form.setFieldValue('fields_to_visualize', fields.slice(0, 4))
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [catalog.data])

  const onComplete = useCallback(() => {
    toast('Analysis complete')
    setJobId(null)
  }, [toast])

  const onFailed = useCallback(
    (job: { error?: string; result?: { logs?: string[] } }) => {
      const logs = job.result?.logs?.slice(-3).join('\n') || ''
      toast((job.error || 'Generation failed') + (logs ? `\n${logs}` : ''), 6000)
      setJobId(null)
    },
    [toast],
  )

  const job = useJob(jobId, { onComplete, onFailed })
  const generating = !!jobId && job.data?.status !== 'completed' && job.data?.status !== 'failed'

  const features = useMemo(() => {
    const main = form.state.values.main_category
    return Object.keys(queryMap[main] || {})
  }, [form.state.values.main_category, queryMap])

  const queries = useMemo(() => {
    const main = form.state.values.main_category
    const sub = form.state.values.sub_category
    return (queryMap[main] || {})[sub] || []
  }, [form.state.values.main_category, form.state.values.sub_category, queryMap])

  const availableFields = useMemo(() => {
    const names = new Set(form.state.values.selected_query_names)
    const fields: string[] = []
    queries
      .filter((q) => names.has(q.name))
      .forEach((q) => {
        ;(q.fields || []).forEach((f) => {
          if (!fields.includes(f)) fields.push(f)
        })
      })
    return fields
  }, [form.state.values.selected_query_names, queries])

  async function handleLoadAgents() {
    const v = form.state.values
    try {
      const time = timePayload(v.time_mode, v.quick_days, v.custom_start, v.custom_end)
      const data = await loadAgents.mutateAsync({
        main_category: v.main_category,
        sub_category: v.sub_category,
        selected_query_names: v.selected_query_names,
        days: time.days,
        custom_start: time.custom_start,
        custom_end: time.custom_end,
      })
      setAgentFilters(data.filters || {})
      setSelectedAgentValues({})
      toast('Agent filters loaded')
    } catch (err) {
      toast(err instanceof Error ? err.message : 'Failed to load agents')
    }
  }

  return (
    <aside className="sidebar">
      <div className="user-card">
        <div className="avatar">{(user.username || 'U').slice(0, 1).toUpperCase()}</div>
        <div>
          <strong>{user.username || 'User'}</strong>
          <small>● Online</small>
        </div>
      </div>
      <Button
        variant="ghost"
        block
        style={{ marginBottom: 12 }}
        onClick={async () => {
          await logout.mutateAsync()
          void navigate({ to: '/login' })
        }}
      >
        Sign Out
      </Button>

      <form
        onSubmit={(e) => {
          e.preventDefault()
          e.stopPropagation()
          void form.handleSubmit()
        }}
      >
        <h2>Report Customization</h2>
        <form.Field name="customer_id">
          {(field) => (
            <div className="field">
              <label>Customer Name</label>
              <select
                value={field.state.value}
                onChange={(e) => {
                  const id = e.target.value
                  field.handleChange(id)
                  const customer = customers.find((c) => c.id === id)
                  form.setFieldValue('customer_address', customer?.address || '')
                }}
              >
                {customers.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>
          )}
        </form.Field>
        <form.Field name="customer_address">
          {(field) => (
            <div className="field">
              <label>Address</label>
              <textarea
                value={field.state.value}
                onChange={(e) => field.handleChange(e.target.value)}
              />
            </div>
          )}
        </form.Field>

        <h2>Query Selection</h2>
        <form.Field name="main_category">
          {(field) => (
            <div className="field">
              <label>Cyber Operation Category</label>
              <select
                value={field.state.value}
                onChange={(e) => {
                  const main = e.target.value
                  field.handleChange(main)
                  const feats = Object.keys(queryMap[main] || {})
                  const sub = feats[0] || ''
                  form.setFieldValue('sub_category', sub)
                  const list = (queryMap[main] || {})[sub] || []
                  const selected = list.slice(0, 2).map((q) => q.name)
                  form.setFieldValue('selected_query_names', selected)
                  const fields: string[] = []
                  list
                    .filter((q) => selected.includes(q.name))
                    .forEach((q) => {
                      ;(q.fields || []).forEach((f) => {
                        if (!fields.includes(f)) fields.push(f)
                      })
                    })
                  form.setFieldValue('selected_fields', fields)
                  form.setFieldValue('fields_to_visualize', fields.slice(0, 4))
                }}
              >
                {mainCategories.map((m) => (
                  <option key={m} value={m}>
                    {m}
                  </option>
                ))}
              </select>
            </div>
          )}
        </form.Field>
        <form.Field name="sub_category">
          {(field) => (
            <div className="field">
              <label>Features</label>
              <select
                value={field.state.value}
                onChange={(e) => {
                  const sub = e.target.value
                  field.handleChange(sub)
                  const main = form.state.values.main_category
                  const list = (queryMap[main] || {})[sub] || []
                  const selected = list.slice(0, 2).map((q) => q.name)
                  form.setFieldValue('selected_query_names', selected)
                  const fields: string[] = []
                  list
                    .filter((q) => selected.includes(q.name))
                    .forEach((q) => {
                      ;(q.fields || []).forEach((f) => {
                        if (!fields.includes(f)) fields.push(f)
                      })
                    })
                  form.setFieldValue('selected_fields', fields)
                  form.setFieldValue('fields_to_visualize', fields.slice(0, 4))
                }}
              >
                {features.map((f) => (
                  <option key={f} value={f}>
                    {f}
                  </option>
                ))}
              </select>
            </div>
          )}
        </form.Field>

        <form.Field name="selected_query_names">
          {(field) => (
            <div className="field">
              <label>Categories</label>
              <div className="chip-list">
                {queries.length === 0 ? (
                  <span className="hint">No queries</span>
                ) : (
                  queries.map((q) => {
                    const checked = field.state.value.includes(q.name)
                    return (
                      <label key={q.name} className="chip">
                        <input
                          type="checkbox"
                          checked={checked}
                          onChange={() => {
                            const next = checked
                              ? field.state.value.filter((n) => n !== q.name)
                              : [...field.state.value, q.name]
                            field.handleChange(next)
                            const names = new Set(next)
                            const fields: string[] = []
                            queries
                              .filter((qq) => names.has(qq.name))
                              .forEach((qq) => {
                                ;(qq.fields || []).forEach((f) => {
                                  if (!fields.includes(f)) fields.push(f)
                                })
                              })
                            form.setFieldValue('selected_fields', fields)
                            form.setFieldValue('fields_to_visualize', fields.slice(0, 4))
                          }}
                        />
                        {q.name}
                      </label>
                    )
                  })
                )}
              </div>
            </div>
          )}
        </form.Field>

        <form.Field name="selected_fields">
          {(field) => (
            <div className="field">
              <label>Fields</label>
              <div className="chip-list">
                {availableFields.length === 0 ? (
                  <span className="hint">Select queries first</span>
                ) : (
                  availableFields.map((f) => {
                    const checked = field.state.value.includes(f)
                    return (
                      <label key={f} className="chip">
                        <input
                          type="checkbox"
                          checked={checked}
                          onChange={() => {
                            field.handleChange(
                              checked
                                ? field.state.value.filter((n) => n !== f)
                                : [...field.state.value, f],
                            )
                          }}
                        />
                        {f}
                      </label>
                    )
                  })
                )}
              </div>
            </div>
          )}
        </form.Field>

        <form.Field name="fields_to_visualize">
          {(field) => (
            <div className="field">
              <label>Fields to Visualize</label>
              <div className="chip-list">
                {availableFields.slice(0, 8).map((f) => {
                  const checked = field.state.value.includes(f)
                  return (
                    <label key={f} className="chip">
                      <input
                        type="checkbox"
                        checked={checked}
                        onChange={() => {
                          field.handleChange(
                            checked
                              ? field.state.value.filter((n) => n !== f)
                              : [...field.state.value, f],
                          )
                        }}
                      />
                      {f}
                    </label>
                  )
                })}
              </div>
            </div>
          )}
        </form.Field>

        <h2>Time</h2>
        <form.Field name="time_mode">
          {(field) => (
            <div className="field">
              <label>
                <input
                  type="radio"
                  name="time-mode"
                  checked={field.state.value === 'quick'}
                  onChange={() => field.handleChange('quick')}
                />{' '}
                Quick Select
              </label>
              <label>
                <input
                  type="radio"
                  name="time-mode"
                  checked={field.state.value === 'custom'}
                  onChange={() => field.handleChange('custom')}
                />{' '}
                Custom Date Range
              </label>
            </div>
          )}
        </form.Field>
        <form.Subscribe selector={(s) => s.values.time_mode}>
          {(timeMode) =>
            timeMode === 'quick' ? (
              <form.Field name="quick_days">
                {(field) => (
                  <div className="field">
                    <label>Days</label>
                    <select
                      value={field.state.value}
                      onChange={(e) => field.handleChange(Number(e.target.value))}
                    >
                      {[1, 7, 30, 90].map((d) => (
                        <option key={d} value={d}>
                          {d}
                        </option>
                      ))}
                    </select>
                  </div>
                )}
              </form.Field>
            ) : (
              <>
                <form.Field name="custom_start">
                  {(field) => (
                    <div className="field">
                      <label>Start</label>
                      <input
                        type="datetime-local"
                        value={field.state.value}
                        onChange={(e) => field.handleChange(e.target.value)}
                      />
                    </div>
                  )}
                </form.Field>
                <form.Field name="custom_end">
                  {(field) => (
                    <div className="field">
                      <label>End</label>
                      <input
                        type="datetime-local"
                        value={field.state.value}
                        onChange={(e) => field.handleChange(e.target.value)}
                      />
                    </div>
                  )}
                </form.Field>
              </>
            )
          }
        </form.Subscribe>

        <h2>Agents</h2>
        <Button
          variant="secondary"
          block
          disabled={loadAgents.isPending}
          onClick={() => void handleLoadAgents()}
        >
          Load Agents
        </Button>
        <div style={{ marginTop: 10 }}>
          {Object.entries(agentFilters).map(([key, info]) => (
            <div className="field" key={key}>
              <label>{key}</label>
              <select
                multiple
                size={5}
                value={selectedAgentValues[key] || []}
                onChange={(e) => {
                  const values = [...e.target.selectedOptions].map((o) => o.value)
                  setSelectedAgentValues((prev) => ({ ...prev, [key]: values }))
                }}
              >
                {(info.values || []).map((v) => (
                  <option key={v} value={v}>
                    {v}
                  </option>
                ))}
              </select>
            </div>
          ))}
        </div>

        <h2>Custom Instructions</h2>
        <form.Field name="custom_instructions">
          {(field) => (
            <div className="field">
              <textarea
                placeholder="Optional guidance for the AI summary"
                value={field.state.value}
                onChange={(e) => field.handleChange(e.target.value)}
              />
            </div>
          )}
        </form.Field>

        <Button type="submit" variant="accent" block style={{ marginTop: 8 }} disabled={generating}>
          Generate AI Summary
        </Button>
        {jobId ? (
          <div className="progress-wrap">
            <div className="hint">{job.data?.message || job.data?.status || 'Starting…'}</div>
            <div className="progress-bar">
              <span style={{ width: `${job.data?.progress || 0}%` }} />
            </div>
          </div>
        ) : null}
      </form>
    </aside>
  )
}
