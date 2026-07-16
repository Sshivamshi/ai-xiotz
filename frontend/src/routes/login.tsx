import { useState } from 'react'
import { createFileRoute, redirect, useNavigate } from '@tanstack/react-router'
import { useForm } from '@tanstack/react-form'
import { Button } from '../components/ui/Button'
import { Eyebrow, MixedHeadline } from '../components/ui/Typography'
import { queryKeys, useLogin, useSetBrand } from '../hooks/queries'
import { api } from '../lib/api'
import { applyTheme } from '../lib/theme'
import type { MeResponse } from '../lib/types'

export const Route = createFileRoute('/login')({
  beforeLoad: async ({ context }) => {
    const me = await context.queryClient.ensureQueryData({
      queryKey: queryKeys.me,
      queryFn: () => api<MeResponse>('/api/auth/me'),
    })
    if (me.authenticated) {
      applyTheme(me.colors)
      throw redirect({ to: '/report' })
    }
  },
  component: LoginPage,
})

function LoginPage() {
  const navigate = useNavigate()
  const setBrand = useSetBrand()
  const login = useLogin()
  const [step, setStep] = useState<'picker' | 'form'>('picker')
  const [brand, setBrandLocal] = useState<'xiotz' | 'unishield'>('xiotz')
  const [error, setError] = useState('')

  const form = useForm({
    defaultValues: {
      username: '',
      password: '',
    },
    onSubmit: async ({ value }) => {
      setError('')
      try {
        await login.mutateAsync({
          brand,
          username: value.username.trim(),
          password: value.password,
        })
        void navigate({ to: '/report' })
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Login failed')
      }
    },
  })

  async function pickBrand(next: 'xiotz' | 'unishield') {
    try {
      await setBrand.mutateAsync(next)
      setBrandLocal(next)
      setStep('form')
      setError('')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Brand selection failed')
    }
  }

  if (step === 'picker') {
    return (
      <div className="login-view">
        <div className="platform-card fade-up">
          <Eyebrow>Select your platform</Eyebrow>
          <MixedHeadline
            as="h1"
            size="display"
            before="Intelligent"
            emph="Cyber"
            after="Operation Center"
          />
          <p className="lede" style={{ margin: '0 auto' }}>
            Continue with your branded workspace.
          </p>
          <div className="brand-actions fade-up fade-up-delay-1">
            <Button variant="primary" block onClick={() => void pickBrand('xiotz')}>
              Continue as xIoTz
            </Button>
            <Button variant="secondary" block onClick={() => void pickBrand('unishield')}>
              Continue as UniShield
            </Button>
          </div>
          {error ? <p className="login-error">{error}</p> : null}
        </div>
      </div>
    )
  }

  const logoSrc =
    brand === 'xiotz'
      ? '/branding/xIoTz/xIoTz_header_login.svg'
      : '/branding/UniShield/UniShield_Login_Logo.png'

  return (
    <div className="login-view">
      <div className="login-card fade-up" data-brand={brand}>
        <img className="login-logo" src={logoSrc} alt="Brand logo" />
        <Button
          variant="ghost"
          size="sm"
          style={{ marginBottom: 12 }}
          onClick={() => setStep('picker')}
        >
          Change Platform
        </Button>
        <Eyebrow>Authenticate</Eyebrow>
        <MixedHeadline as="h1" size="section" before="Sign" emph="in" />
        <p className="lede">Authenticate against the configured Elasticsearch endpoint.</p>
        <form
          className="fade-up fade-up-delay-1"
          style={{ marginTop: 20 }}
          onSubmit={(e) => {
            e.preventDefault()
            e.stopPropagation()
            void form.handleSubmit()
          }}
        >
          <form.Field name="username">
            {(field) => (
              <div className="field">
                <label htmlFor="login-username">Username</label>
                <input
                  id="login-username"
                  autoComplete="username"
                  required
                  value={field.state.value}
                  onChange={(e) => field.handleChange(e.target.value)}
                />
              </div>
            )}
          </form.Field>
          <form.Field name="password">
            {(field) => (
              <div className="field">
                <label htmlFor="login-password">Password</label>
                <input
                  id="login-password"
                  type="password"
                  autoComplete="current-password"
                  required
                  value={field.state.value}
                  onChange={(e) => field.handleChange(e.target.value)}
                />
              </div>
            )}
          </form.Field>
          <details style={{ margin: '10px 0 14px' }}>
            <summary className="text-secondary" style={{ cursor: 'pointer' }}>
              Terms &amp; Conditions
            </summary>
            <p className="hint">
              By logging in, you acknowledge full responsibility for actions performed within this
              platform and agree to comply with all security and organizational policies.
            </p>
          </details>
          <Button type="submit" variant="primary" block disabled={login.isPending}>
            Login
          </Button>
          <p className="login-error">{error}</p>
        </form>
      </div>
    </div>
  )
}
