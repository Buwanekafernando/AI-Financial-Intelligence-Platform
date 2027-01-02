import { Component, lazy, Suspense, type ReactNode } from 'react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter, Link, Route, Routes, Outlet } from 'react-router'
import { ThemeProvider, ThemeToggle } from './theme'
import { SessionProvider } from './session'
import { Account } from '../features/account/Account'
import { Workspaces } from '../features/account/Workspaces'
import { Site, Home, Information } from '../public/Site'
import { pages } from '../public/content'
import { FintrixLogo } from '../components/brand'
import { ErrorState, LoadingIndicator, PageHeader } from '../components/ui'

const Preview = import.meta.env.DEV ? lazy(() => import('../features/preview/Preview')) : null
const Lab = import.meta.env.DEV ? lazy(() => import('../features/preview/Lab')) : null
const client = new QueryClient()

class Boundary extends Component<{ children: ReactNode }> {
  state = { failed: false }
  static getDerivedStateFromError() { return { failed: true } }
  render() {
    return this.state.failed
      ? <ErrorState message="Fintrix could not load." retry={() => location.reload()} />
      : this.props.children
  }
}

function Base() {
  return <>
    <header><div className="wrap flex items-center justify-between gap-2">
      <Link to="/"><FintrixLogo /></Link><ThemeToggle />
    </div></header>
    <main className="wrap">
      <Outlet />
    </main>
    <footer><div className="wrap"><FintrixLogo variant="footer" /></div></footer>
  </>
}

export function App() {
  return <Boundary><ThemeProvider><QueryClientProvider client={client}><BrowserRouter>
      <SessionProvider><Suspense fallback={<LoadingIndicator />}>
        <Routes>
          {Lab && <Route path="/preview/*" element={<Lab />} />}
          <Route element={<Site />}>
            <Route index element={<Home />} />
            <Route path="login" element={<Account key="login" />} />
            <Route path="register" element={<Account key="register" creating />} />
            <Route path="workspaces" element={<Workspaces />} />
            {Object.keys(pages).map(slug =>
              <Route key={slug} path={slug} element={<Information slug={slug} />} />)}
          </Route>
          <Route element={<Base />}>
            {Preview && <Route path="/design-preview" element={<Preview />} />}
            <Route path="*" element={<PageHeader title="Page not found"><Link to="/">Return home</Link></PageHeader>} />
          </Route>
        </Routes>
      </Suspense></SessionProvider>
  </BrowserRouter></QueryClientProvider></ThemeProvider></Boundary>
}
