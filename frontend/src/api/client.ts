import { apiBaseUrl } from '../app/config'

export type User = { id: string, email: string }
export type Business = { id: string, name: string, base_currency: string }
export type Member = { user_id: string, business_id: string, role: string }
type Credentials = { email: string, password: string }

const messages: Record<number, string> = {
  0: 'Unable to reach Fintrix. Check your connection and try again.',
  401: 'Sign-in failed. Check your email and password.',
  403: 'You do not have permission to access this information.',
  404: 'This resource is unavailable.',
  409: 'Registration could not be completed. Try signing in if you already have an account.',
  422: 'Check the information you entered.',
}

export class ApiError extends Error {
  constructor(readonly status: number, message?: string) {
    super(message ?? messages[status] ?? 'Fintrix could not complete the request. Please try again later.')
  }
}

// Only translate known fields. Never render a submitted value or raw server message.
async function validation(response: Response) {
  const body = await response.json().catch(() => null)
  const field = body?.detail?.[0]?.loc?.[1]
  if (field === 'email') return 'Enter a valid email address.'
  if (field === 'password') return 'Use 15 to 128 characters for your password.'
}

type Options = { signal: AbortSignal, token?: string, credentials?: Credentials }

// JSON for identity and business metadata only. See README before adding decimal values.
async function request<T>(path: string, { signal, token, credentials }: Options): Promise<T> {
  try {
    const base = new URL(apiBaseUrl, window.location.origin)
    if (base.origin !== window.location.origin) throw new ApiError(500)
    const response = await fetch(base.pathname.replace(/\/$/, '') + path, {
      method: credentials ? 'POST' : 'GET',
      mode: 'same-origin', credentials: 'omit', redirect: 'error', cache: 'no-store', signal,
      headers: {
        Accept: 'application/json',
        ...(credentials && { 'Content-Type': 'application/json' }),
        ...(token && { Authorization: 'Bearer ' + token }),
      },
      body: credentials && JSON.stringify(credentials),
    })
    if (!response.ok) throw new ApiError(response.status, response.status === 422 ? await validation(response) : undefined)
    const result: T = await response.json()
    signal.throwIfAborted()
    return result
  } catch (error) {
    signal.throwIfAborted()
    if (error instanceof ApiError) throw error
    throw new ApiError(error instanceof SyntaxError ? 500 : 0)
  }
}

export const register = (credentials: Credentials, signal: AbortSignal) =>
  request<User>('/auth/register', { credentials, signal })
export const login = (credentials: Credentials, signal: AbortSignal) =>
  request<{ access_token: string, token_type: string }>('/auth/login', { credentials, signal })
export const currentUser = (token: string, signal: AbortSignal) =>
  request<User>('/auth/me', { token, signal })

export function businessApi(token: string, lifetime: AbortSignal, expired: () => void) {
  async function get<T>(path: string, scope: AbortSignal) {
    const signal = AbortSignal.any([lifetime, scope])
    signal.throwIfAborted()
    try {
      return await request<T>(path, { signal, token })
    } catch (error) {
      if (!signal.aborted && error instanceof ApiError && error.status === 401) expired()
      throw error
    }
  }
  return {
    async list(signal: AbortSignal) {
      const rows: Business[] = []
      for (let offset = 0; ; offset += 100) {
        const batch = await get<Business[]>('/businesses?limit=100&offset=' + offset, signal)
        rows.push(...batch)
        if (batch.length < 100) return rows
      }
    },
    async role(id: string, userId: string, signal: AbortSignal) {
      for (let offset = 0; ; offset += 100) {
        const members = await get<Member[]>('/businesses/' + encodeURIComponent(id) + '/members?limit=100&offset=' + offset, signal)
        const match = members.find(m => m.business_id === id && m.user_id === userId)
        if (match) return ['owner','admin','analyst','viewer'].includes(match.role) ? match.role : null
        if (members.length < 100) return null
      }
    },
  }
}
