import { useEffect, useRef, useState } from 'react'
import { Navigate } from 'react-router'
import { useQuery } from '@tanstack/react-query'
import { Building2, ChevronRight } from 'lucide-react'
import { ApiError, type Business } from '../../api/client'
import { type Session, useAuth } from '../../app/session'
import { Button, Card, LoadingIndicator } from '../../components/ui'

function useRole(session: Session, id: string, detail: boolean) {
  return useQuery({
    queryKey: ['membership', session.user.id, id, detail],
    queryFn: ({ signal }) => session.api.role(id, session.user.id, signal),
    retry: false, gcTime: 0,
  })
}

function BusinessRow({ session, business, select }: {
  session: Session, business: Business, select: () => void
}) {
  const role = useRole(session, business.id, false)
  const denied = role.error instanceof ApiError && [403,404].includes(role.error.status)
  if (denied) return <li>Workspace access unavailable.</li>
  const verified = !role.isFetching && !role.isError && role.data
  return <li>
    <button className="workspace-choice" disabled={!verified} onClick={select}>
      <Building2 aria-hidden />
      <span>{business.name}<small>{business.base_currency} · {role.isFetching ? 'Checking membership…' :
        verified || 'Membership unavailable'}</small></span>
      {verified && <ChevronRight aria-hidden />}
    </button>
    {role.isError && <Button variant="secondary" onClick={() => role.refetch()}>Retry membership check</Button>}
  </li>
}

function Directory({ session, select }: { session: Session, select: (business: Business) => void }) {
  const list = useQuery({
    queryKey: ['businesses', session.user.id],
    queryFn: ({ signal }) => session.api.list(signal),
    retry: false, gcTime: 0,
  })
  if (list.isFetching) return <LoadingIndicator label="Loading workspaces" />
  if (list.isError) return <div role="alert">
    <p>{list.error instanceof ApiError ? list.error.message : 'Unable to load workspaces.'}</p>
    <Button onClick={() => list.refetch()}>Try again</Button>
  </div>
  return <Card>
    <h2>Business finance</h2>
    {list.data?.length ? <ul>{list.data.map(business =>
      <BusinessRow key={business.id} session={session} business={business} select={() => select(business)} />
    )}</ul> : <p>No business memberships yet. Ask a business owner or administrator to add your account.</p>}
  </Card>
}

function Selected({ session, business }: { session: Session, business: Business }) {
  const role = useRole(session, business.id, true)
  if (role.isFetching) return <LoadingIndicator label="Verifying access" />
  if (role.isError || !role.data) return <p role="alert">Workspace access unavailable.</p>
  return <Card>
    <h2>{business.name}</h2>
    <p>Base currency · {business.base_currency}</p>
    <p>Membership · {role.data}</p>
    <p className="mt-4">Your membership is verified. Business settings and financial reporting are coming in a later release.</p>
  </Card>
}

export function Workspaces() {
  const { session, logout } = useAuth()
  const [selected, select] = useState<Business | null>(null)
  const heading = useRef<HTMLHeadingElement>(null)
  useEffect(() => { heading.current?.focus() }, [selected])
  if (!session) return <Navigate to="/login" replace />
  return <div className="wrap workspace-list">
    <div className="flex justify-between items-center gap-4 flex-wrap">
      <p>{session.user.email}</p>
      <Button variant="secondary" onClick={logout}>Sign out</Button>
    </div>
    <h1 tabIndex={-1} ref={heading}>{selected ? 'Business workspace' : 'Welcome to Fintrix'}</h1>
    {selected ? <>
      <Selected session={session} business={selected} />
      <Button variant="secondary" onClick={() => select(null)}>Back to workspaces</Button>
    </> : <>
      <p>How would you like to manage your finances?</p>
      <Directory session={session} select={select} />
      <Card><h2>Personal finance</h2><p>Coming soon · Budgets, spending and savings goals.</p></Card>
    </>}
    <p className="text-sm">Sessions last 15 minutes. Reloading this page signs you out.</p>
  </div>
}
