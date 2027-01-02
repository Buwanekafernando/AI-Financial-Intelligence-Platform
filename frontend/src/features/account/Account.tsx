import { useEffect, useRef, useState, type FormEvent } from 'react'
import { Link, Navigate, useLocation, useNavigate } from 'react-router'
import { Eye, EyeOff, LockKeyhole } from 'lucide-react'
import { ApiError, register } from '../../api/client'
import { useAuth } from '../../app/session'
import { Button, Card, Input } from '../../components/ui'
import './account.css'

export function Account({ creating = false }: { creating?: boolean }) {
  const { session, signIn, expired } = useAuth()
  const navigate = useNavigate()
  const location = useLocation()
  const [visible, setVisible] = useState(false)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const pending = useRef<AbortController | null>(null)
  useEffect(() => () => pending.current?.abort(), [])

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    if (pending.current) return
    const form = event.currentTarget
    const email: HTMLInputElement = form.elements.namedItem('email') as HTMLInputElement
    const password = form.elements.namedItem('password') as HTMLInputElement
    if (!email.validity.valid) {
      email.focus()
      return setError('Enter a valid email address.')
    }
    const length = Array.from(password.value).length
    if (length < 15 || length > 128) {
      password.focus()
      return setError('Use 15 to 128 characters for your password.')
    }
    const controller = new AbortController()
    pending.current = controller
    setError('')
    setBusy(true)
    try {
      const credentials = { email: email.value.trim(), password: password.value }
      password.value = ''
      setVisible(false)
      if (creating) {
        await register(credentials, controller.signal)
        if (!controller.signal.aborted) navigate('/login', { replace: true, state: { registered: true } })
      } else await signIn(credentials, controller.signal)
    } catch (err) {
      if (!controller.signal.aborted) setError(err instanceof ApiError ? err.message : 'Please try again.')
    } finally {
      pending.current = null
      if (!controller.signal.aborted) setBusy(false)
    }
  }

  if (session) return <Navigate replace to="/workspaces" />
  return <div className="wrap account-layout">
    <div>
      <p className="eyebrow">Fintrix by Ceytrix</p>
      <h1>{creating ? 'Take control of your financial future.' : 'Welcome back to Fintrix.'}</h1>
      <p className="intro">{creating ? 'Create your Fintrix account and start building a clearer picture of your finances.' :
        'Your financial workspace, insights and business performance in one place.'}</p>
    </div>
    <Card>
      <LockKeyhole className="text-primary mb-4" aria-hidden />
      <h2>{creating ? 'Create your account' : 'Sign in to Fintrix'}</h2>
      <form method="post" noValidate onSubmit={submit} className="grid gap-4">
        {!creating && (location.state?.registered
          ? <p role="status">Account created. Sign in to continue.</p>
          : expired && <p role="status">Your session expired. Sign in again.</p>)}
        <Input label="Email" type="email" name="email" required autoComplete="username" disabled={busy} />
        <div>
          <div className="password-field">
            <Input label="Password" name="password" required disabled={busy} aria-describedby="policy"
              autoComplete={creating ? 'new-password' : 'current-password'} type={visible ? 'text' : 'password'} />
            <button type="button" disabled={busy} aria-label={visible ? 'Hide password' : 'Show password'}
              onClick={() => setVisible(!visible)}>{visible ? <EyeOff size={19}/> : <Eye size={19}/>}</button>
          </div>
          <p id="policy" className="text-sm mt-2">15 to 128 characters. Password recovery is unavailable.</p>
        </div>
        {error && <div className="text-error" role="alert">{error}</div>}
        <Button type="submit" loading={busy}>{creating ? 'Create account' : 'Sign in'}</Button>
        <p className="text-sm">{creating ? <>Already registered? <Link to="/login">Sign in</Link></> :
          <>New to Fintrix? <Link to="/register">Create an account</Link></>}</p>
      </form>
    </Card>
  </div>
}
