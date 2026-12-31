import { Component, lazy, Suspense, type ReactNode } from 'react'
import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { BrowserRouter, Link, Route, Routes } from 'react-router'
import { ThemeProvider, ThemeToggle } from './theme'
import { FintrixLogo } from '../components/brand'
import { ErrorState, LoadingIndicator, PageHeader } from '../components/ui'

const Preview = import.meta.env.DEV ? lazy(() => import('../features/preview/Preview')) : null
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

export function App() {
  return <Boundary><ThemeProvider><QueryClientProvider client={client}><BrowserRouter>
    <header><div className="wrap flex items-center justify-between gap-2">
      <Link to="/"><FintrixLogo /></Link><ThemeToggle />
    </div></header>
    <main className="wrap">
      <Suspense fallback={<LoadingIndicator />}>
        <Routes>
          <Route path="/" element={<PageHeader title="Financial clarity. Intelligent decisions.">
            {Preview && <Link to="/design-preview">Open design preview →</Link>}
          </PageHeader>} />
          {Preview && <Route path="/design-preview" element={<Preview />} />}
          <Route path="*" element={<PageHeader title="Page not found"><Link to="/">Return home</Link></PageHeader>} />
        </Routes>
      </Suspense>
    </main>
    <footer className="wrap"><FintrixLogo variant="footer" /></footer>
  </BrowserRouter></QueryClientProvider></ThemeProvider></Boundary>
}
