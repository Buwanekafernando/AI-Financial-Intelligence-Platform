import { useEffect, useRef, useState } from 'react'
import { Link, NavLink, Outlet, useLocation } from 'react-router'
import { ArrowRight, Building2, Wallet, ChartNoAxesCombined, Menu, X } from 'lucide-react'
import { ThemeToggle } from '../app/theme'
import { useAuth } from '../app/session'
import { FintrixLogo } from '../components/brand'
import { pages } from './content'
import './site.css'

export function Site() {
  const { session } = useAuth()
  const { pathname } = useLocation()
  const [open, setOpen] = useState(false)
  const toggle = useRef<HTMLButtonElement>(null)
  const main = useRef<HTMLElement>(null)
  const previous = useRef(pathname)
  const page = pages[pathname.split('/')[1].toLowerCase()]
  useEffect(() => {
    const titles: Record<string,string> = { '/login': 'Sign in', '/register': 'Register', '/workspaces': 'Workspaces' }
    document.title = (page?.label ?? titles[pathname] ?? 'Financial clarity. Intelligent decisions.') + ' | Fintrix by Ceytrix'
    if (previous.current !== pathname) {
      previous.current = pathname
      main.current?.focus({ preventScroll: true })
      document.documentElement.scrollTop = 0
    }
    return () => { document.title = 'Fintrix by Ceytrix' }
  }, [page, pathname])
  return <div className="site">
    <meta name="description" content={page?.description ?? 'Explore business financial reporting, cash flow and profit with Fintrix by Ceytrix.'} />
    <a className="sr-only focus:not-sr-only" href="#content">Skip to content</a>
    <header onKeyDown={e => {
      if (open && e.key === 'Escape') { setOpen(false); toggle.current?.focus() }
    }}>
      <div className="wrap site-bar">
        <Link to="/" onClick={() => setOpen(false)}><FintrixLogo /></Link>
        <ThemeToggle />
        <button ref={toggle} className="site-menu" aria-expanded={open} aria-controls="links"
          aria-label="Menu" onClick={() => setOpen(!open)}>{open ? <X/> : <Menu/>}</button>
        <nav id="links" aria-label="Main" data-open={open} onClick={event => {
          if (open && event.target instanceof HTMLAnchorElement) {
            main.current?.focus()
            setOpen(false)
          }
        }}>
          <NavLink to="/">Home</NavLink>
          {['business','personal','features','about'].map(key =>
            <NavLink key={key} to={'/'+key}>{pages[key].label}</NavLink>)}
          {session ? <NavLink className="join" to="/workspaces">Workspaces</NavLink> : <>
            <NavLink to="/login">Sign In</NavLink>
            <NavLink className="join" to="/register">Get Started</NavLink>
          </>}
        </nav>
      </div>
    </header>
    <main ref={main} id="content" tabIndex={-1}><Outlet /></main>
    <footer><div className="wrap flex items-center justify-between flex-wrap gap-4">
      <FintrixLogo variant="footer" />
      <nav aria-label="Policies"><Link to="/privacy">Privacy</Link><Link to="/security">Security</Link></nav>
    </div></footer>
  </div>
}

function Explore({ business = false }) {
  return <Link className="button primary" to={business ? '/business' : '/features'}>
    {business ? 'Explore business finance' : 'Explore features'} <ArrowRight size={18} />
  </Link>
}

export function Information({ slug }: { slug: string }) {
  const page = pages[slug]
  return <article className="wrap">
    <p className="eyebrow">Fintrix / {page.label}</p>
    <h1>{page.title}</h1>
    <p className="intro">{page.description}</p>
    <div className="site-grid">
      {page.sections.map(([heading, body]) => <section key={heading}>
        <h2>{heading}</h2><p>{body}</p>
      </section>)}
    </div>
    <Explore business={slug === 'features'} />
  </article>
}

// Public illustration only. Heights are display coordinates relative to the series peak.
const sample = {
  Revenue: [320000, 400000, 360000, 480000, 520000, 600000],
  'Net profit': [48000, 80000, 54000, 96000, 104000, 120000],
}
const months = ['Jan','Feb','Mar','Apr','May','Jun']
const format = new Intl.NumberFormat('en-US')
function Illustration() {
  const [profit, setProfit] = useState(false)
  const label = profit ? 'Net profit' : 'Revenue'
  const values = sample[label]
  return <figure className="card sample">
    <figcaption>Business overview <span>Fictional example</span></figcaption>
    <div className="flex gap-2 my-4">
      <button aria-pressed={!profit} onClick={() => setProfit(false)}>Revenue</button>
      <button aria-pressed={profit} onClick={() => setProfit(true)}>Net profit</button>
    </div>
    <p aria-live="polite">June 2025 · {label}<strong>LKR {format.format(values[5])}</strong></p>
    <ol aria-label={label + ' by month in LKR, 2025'}>
      {values.map((value,i) => <li key={months[i]}>
        <span>{format.format(value / 1000)}k</span>
        <i style={{height: 112 * value / Math.max(...values)}}/>
        {months[i]}
      </li>)}
    </ol>
  </figure>
}

const paths = [
  { icon: Building2, slug: 'business', title: 'Business reporting', copy: 'Sales are up, but cash is tight. Follow the difference through your statements.' },
  { icon: ChartNoAxesCombined, slug: 'features', title: 'Financial analysis', copy: 'Find out which ratios explain a change in performance and where the figures come from.' },
  { icon: Wallet, slug: 'personal', title: 'Personal finance', copy: 'Coming soon. See the plans for monthly spending, debt and savings goals.' },
]

export function Home() {
  return <>
    <div className="wrap site-lead">
      <div>
        <p className="eyebrow">Business finance by Ceytrix</p>
        <h1>Financial clarity. <span>Intelligent decisions.</span></h1>
        <p className="intro">Understand what your business earns, where the cash goes and why your profit changes from one period to the next.</p>
        <Explore business />
      </div>
      <Illustration />
    </div>
    <div className="site-band">
      <div className="wrap site-grid">
        {paths.map(({icon: Icon, slug, title, copy}) => <section key={slug}>
          <Icon className="text-primary mb-5" />
          <h2><Link to={'/'+slug}>{title} <ArrowRight size={18}/></Link></h2><p>{copy}</p>
        </section>)}
      </div>
    </div>
    <div className="wrap site-bottom">
      <section>
        <h2>How Fintrix works</h2>
        <p>The reporting engine is built. The connected workspace is still in development.</p>
        <ol className="list-decimal pl-5 my-6 space-y-3">
          <li>Choose a reporting period and prepare the three financial statements.</li>
          <li>Check for differences and submit a revision for approval.</li>
          <li>Compare approved results and trace ratios back to their sources.</li>
        </ol>
        <Explore />
      </section>
      <section>
        <h2>Frequently asked questions</h2>
        <details><summary>Can I connect my business?</summary><p>Sign in to see existing memberships. Business creation and connected reporting are still in development.</p></details>
        <details><summary>Who can approve a statement?</summary><p>Business owners and administrators can approve submitted revisions. Learn about <Link to="/security">access controls</Link> and <Link to="/privacy">website privacy</Link>.</p></details>
        <details><summary>Does AI calculate the figures?</summary><p>No. The reporting engine uses fixed financial formulas. AI explanations and forecasting are planned for later.</p></details>
      </section>
    </div>
  </>
}
