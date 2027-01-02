import { afterEach, expect, it, vi } from 'vitest'
import { act, cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react'
import { QueryClient } from '@tanstack/react-query'
import { App } from '../app/App'

const email = 'member@example.com'
const business = { id: 'biz', name: 'Test Workshop', base_currency: 'LKR' }
const member = { user_id: 'me', business_id: 'biz', role: 'analyst' }
const json = (body: unknown, status = 200) => Response.json(body, { status })
function token() {
  return json({ token_type: 'bearer', access_token: 'test.' + btoa(JSON.stringify({ exp: Math.floor(Date.now()/1000)+900 })) + '.test' })
}
function open(route = '/login') {
  const fetch = vi.fn<typeof window.fetch>()
  vi.stubGlobal('fetch', fetch)
  history.replaceState({}, '', route)
  render(<App />)
  return fetch
}
function submit() {
  fireEvent.change(screen.getByLabelText('Email'), { target: { value: email } })
  fireEvent.change(screen.getByLabelText('Password'), { target: { value: crypto.randomUUID() } })
  fireEvent.click(screen.getByRole('button', { name: /^(Sign in|Create account)$/ }))
}
function authenticated() {
  return open().mockResolvedValueOnce(token()).mockResolvedValueOnce(json({ email, id: 'me' }))
}
afterEach(() => {
  cleanup()
  vi.restoreAllMocks()
  vi.unstubAllGlobals()
  history.replaceState({}, '', '/')
  localStorage.clear()
})

it('requires login and ignores external return paths', async () => {
  const fetch = open('/workspaces?next=https://example.com')
  await screen.findByText('Sign in to Fintrix')
  expect(location.pathname).toBe('/login')
  expect(fetch).not.toHaveBeenCalled()
})

it('validates locally and translates 422 fields without reflecting server input', async () => {
  const fetch = open('/register').mockResolvedValueOnce(json({ detail: [{ loc: ['body','password'], msg: 'private input' }] }, 422))
  fireEvent.click(screen.getByRole('button', { name: 'Create account' }))
  screen.getByText('Enter a valid email address.')
  expect(fetch).not.toHaveBeenCalled()
  submit()
  await screen.findByText('Use 15 to 128 characters for your password.')
  expect(document.body.textContent).not.toContain('private input')
  expect(fetch).toHaveBeenCalledTimes(1)
})

it('registers once and asks for an explicit login', async () => {
  const fetch = open('/register').mockResolvedValueOnce(json({ id: 'me', email }, 201))
  submit()
  fireEvent.submit(document.querySelector('form')!)
  await screen.findByText(/Account created/)
  expect(fetch).toHaveBeenCalledTimes(1)
  expect(fetch.mock.calls[0][0]).toBe('/api/v1/auth/register')
  expect(location.pathname).toBe('/login')
})

it.each([401,409,503,0])('reports a safe login failure for %i without retries', async status => {
  const fetch = open()
  if (status) fetch.mockResolvedValueOnce(json({ detail: 'private input' }, status))
  else fetch.mockRejectedValueOnce(new Error('private input'))
  submit()
  const alert = await screen.findByRole('alert')
  expect(alert.textContent).not.toContain('private input')
  expect(fetch).toHaveBeenCalledTimes(1)
  expect((screen.getByLabelText('Password') as HTMLInputElement).value).toBe('')
})

it('loads only the matching paginated role and verifies again on selection', async () => {
  const fetch = authenticated().mockResolvedValueOnce(json([business]))
    .mockResolvedValueOnce(json(Array(100).fill({ ...member, user_id: 'other' })))
    .mockResolvedValueOnce(json([member])).mockResolvedValueOnce(json([], 403))
  submit()
  const choice = await screen.findByRole('button', { name: /Test Workshop.*analyst/i })
  expect(fetch.mock.calls.map(([url]) => url)).toEqual(['/api/v1/auth/login','/api/v1/auth/me',
    '/api/v1/businesses?limit=100&offset=0','/api/v1/businesses/biz/members?limit=100&offset=0',
    '/api/v1/businesses/biz/members?limit=100&offset=100'])
  expect(new Headers(fetch.mock.calls[1][1]?.headers).has('Authorization')).toBe(true)
  expect(location.pathname).toBe('/workspaces')
  expect(document.body.textContent).not.toContain('1,000,000')
  expect(sessionStorage.length + localStorage.length).toBe(0)
  fireEvent.click(choice)
  await screen.findByText('Workspace access unavailable.')
  expect(screen.queryByText(business.name)).toBeNull()
})

it.each([[], [{ ...member, role: 'unknown' }], [{ ...member, business_id: 'wrong' }]].map(rows => ({ rows })))(
  'blocks unresolved or mismatched membership %#', async ({ rows }) => {
    authenticated().mockResolvedValueOnce(json([business])).mockResolvedValueOnce(json(rows))
    submit()
    expect((await screen.findByRole('button', { name: /Membership unavailable/ }) as HTMLButtonElement).disabled).toBe(true)
  })

it('expires on a private 401', async () => {
  authenticated().mockResolvedValueOnce(json({}, 401))
  submit()
  await screen.findByText(/Your session expired/)
  expect(screen.queryByText(email)).toBeNull()
})

it('checks expiration after a suspended tab resumes', async () => {
  authenticated().mockResolvedValueOnce(json([]))
  submit()
  await screen.findByText(/No business memberships/)
  vi.spyOn(Date,'now').mockReturnValue(Date.now()+901000)
  fireEvent(document, new Event('visibilitychange'))
  await screen.findByText(/Your session expired/)
})

it('clears queries, aborts pending work and ignores a late response after logout', async () => {
  localStorage.setItem('fintrix.theme','dark')
  const clear = vi.spyOn(QueryClient.prototype,'clear')
  let resolve!: (response: Response) => void
  const fetch = authenticated().mockReturnValueOnce(new Promise(done => { resolve = done }))
  submit()
  await screen.findByText('Loading workspaces')
  clear.mockClear()
  fireEvent.click(screen.getByRole('button', { name: 'Sign out' }))
  await screen.findByText('Sign in to Fintrix')
  expect(fetch.mock.calls[2][1]?.signal?.aborted).toBe(true)
  expect(clear).toHaveBeenCalled()
  const cache = clear.mock.instances[0] as QueryClient
  expect(cache.getQueryCache().getAll()).toHaveLength(0)
  await act(async () => resolve(json([business])))
  expect(document.body.textContent).not.toContain(email)
  expect(screen.queryByText(business.name)).toBeNull()
  expect(localStorage.getItem('fintrix.theme')).toBe('dark')
})

it('discards delayed detail access after returning to the directory', async () => {
  let resolve!: (response: Response) => void
  const fetch = authenticated().mockResolvedValueOnce(json([business])).mockResolvedValueOnce(json([member]))
    .mockReturnValueOnce(new Promise(done => { resolve = done })).mockResolvedValueOnce(json([]))
  submit()
  fireEvent.click(await screen.findByRole('button', { name: /Test Workshop.*analyst/i }))
  await waitFor(() => expect(fetch).toHaveBeenCalledTimes(5))
  fireEvent.click(screen.getByText('Back to workspaces'))
  await screen.findByText(/No business memberships/)
  await act(async () => resolve(json([member])))
  expect(screen.queryByText(business.name)).toBeNull()
  expect(fetch.mock.calls[4][1]?.signal?.aborted).toBe(true)
})
