import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from 'react'
import { useQueryClient } from '@tanstack/react-query'
import { ApiError, businessApi, currentUser, login, type User } from '../api/client'

export type Session = {
  user: User
  api: ReturnType<typeof businessApi>
  expires: number
}
type Auth = {
  session: Session | null
  expired: boolean
  signIn: (credentials: Parameters<typeof login>[0], signal: AbortSignal) => Promise<void>
  logout: () => void
}
const Context = createContext<Auth | null>(null)
export function useAuth() {
  const auth = useContext(Context)
  if (!auth) throw new Error('Session provider missing')
  return auth
}

// The server verifies the JWT. This claim only schedules local cleanup.
function expiration(token: string) {
  try {
    const payload = token.split('.')[1].replace(/-/g, '+').replace(/_/g, '/')
    const { exp } = JSON.parse(atob(payload))
    if (Number.isSafeInteger(exp) && exp * 1000 > Date.now()) return exp * 1000
  } catch { /* Fail closed on an unreadable expiry. */ }
  throw new ApiError(401, 'Invalid or expired session. Sign in again.')
}

export function SessionProvider({ children }: { children: ReactNode }) {
  const cache = useQueryClient()
  const active = useRef<AbortController | null>(null)
  const [session, setSession] = useState<Session | null>(null)
  const [expired, setExpired] = useState(false)

  const clear = useCallback(() => {
    active.current?.abort()
    active.current = null
    cache.clear()
  }, [cache])
  useEffect(() => clear, [clear])

  const end = useCallback((timeout: boolean) => {
    clear()
    setSession(null)
    setExpired(timeout)
  }, [clear])

  useEffect(() => {
    if (!session) return
    const check = () => {
      if (Date.now() >= session.expires) end(true)
    }
    const timer = window.setTimeout(() => end(true), Math.max(0, session.expires - Date.now()))
    document.addEventListener('visibilitychange', check)
    window.addEventListener('pageshow', check)
    return () => {
      clearTimeout(timer)
      document.removeEventListener('visibilitychange', check)
      window.removeEventListener('pageshow', check)
    }
  }, [session, end])

  async function signIn(credentials: Parameters<typeof login>[0], signal: AbortSignal) {
    const { access_token: token, token_type } = await login(credentials, signal)
    if (token_type !== 'bearer') throw new ApiError(401)
    const user = await currentUser(token, signal)
    signal.throwIfAborted()
    const expires = expiration(token)
    if (!user?.id || !user.email) throw new ApiError(401)
    clear()
    const controller = new AbortController()
    active.current = controller
    setExpired(false)
    setSession({ user, expires, api: businessApi(token, controller.signal, () => end(true)) })
  }
  return <Context.Provider value={{ session, expired, signIn, logout: () => end(false) }}>
    {children}
  </Context.Provider>
}
