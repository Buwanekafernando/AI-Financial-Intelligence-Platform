import { useState, type ReactNode } from 'react'
import { Link, Routes, Route, Outlet, useNavigate } from 'react-router'
import { ArrowRight, Building2, ChevronRight, Eye, EyeOff, Menu, LockKeyhole, UserRound } from 'lucide-react'
import { ThemeToggle } from '../../app/theme'
import { FintrixLogo } from '../../components/brand'
import { Button, Input } from '../../components/ui'
import { Dialog, Select } from './controls'
import { Business } from './Business'
import { Performance } from './Charts'
import { businesses, memberships, report } from './fixtures'
import './lab.css'
import './polish.css'

const links=[
  ['public','Public homepage'],['login','Sign in'],['register','Registration'],['recovery','Recovery information'],
  ['workspaces','Workspace selection'],['business/onboarding','Business onboarding'],['business/dashboard','Executive dashboard'],
  ['business/statements','Financial statements'],['business/analysis','Financial analysis'],
]
const topics: Record<string,string>={
  Business:'Review statements, reconcile differences and compare approved financial results.',
  Personal:'Personal budgets, expenses and savings goals are planned for a future release.',
  Features:'Explore the example reporting workflow, profitability ratios and source evidence.',
  About:'Fintrix by Ceytrix is being designed for business owners and financial teams in Sri Lanka.',
}
function PublicLayout() {
  const [topic,set]=useState('')
  const nav=<><Link to="/preview/public" onClick={()=>set('')}>Home</Link>
    {Object.keys(topics).map(t=><button key={t} onClick={()=>set(t)}>{t}</button>)}
    <Link to="/preview/login">Sign In</Link><Link className="button primary" to="/preview/register">Get Started</Link></>
  return <>
    <header><div className="wrap publicBar">
      <Link to="/preview/public"><FintrixLogo/></Link>
      <nav aria-label="Public">{nav}</nav><ThemeToggle/>
      <button className="menuBtn" aria-label="Open navigation" onClick={()=>set('Navigation')}><Menu/></button>
    </div></header>
    <main className="wrap"><Outlet/></main>
    <footer><div className="wrap line"><FintrixLogo variant="footer"/><Link to="/preview">Preview index</Link></div></footer>
    {topic&&<Dialog title={topic} close={()=>set('')}>
      {topic==='Navigation'?<nav className="stack" onClick={e=>{if((e.target as HTMLElement).closest('a'))set('')}}>{nav}</nav>:
        <><p>{topics[topic]}</p><Link onClick={()=>set('')} to="/preview/workspaces">Explore workspaces →</Link></>}
    </Dialog>}
  </>
}

function Hero() {
  return <div className="split landing">
    <div><p className="eyebrow">Business finance · Design preview</p>
      <h1>Financial clarity.<br/><span>Intelligent decisions.</span></h1>
      <p>See how sales become profit, understand your cash position and trace each figure back to the statement behind it.</p>
      <div className="actions"><Link className="button primary" to="/preview/register">Get Started <ArrowRight size={18}/></Link>
        <Link to="/preview/business/dashboard">Explore the example</Link></div>
    </div>
    <div className="sample">
      <div className="line"><b>Ceytrix · FY 2025</b><span>Synthetic data</span></div>
      <p>Net profit</p><strong>LKR 240,000</strong>
      <Performance mini report={report('FY 2025','Approved','Owner')}/>
    </div>
  </div>
}

function Access({register=false}:{register?:boolean}) {
  const [visible,toggle]=useState(false)
  const [error,setError]=useState('')
  const [loading,setLoading]=useState(false)
  const navigate=useNavigate()
  return <div className="split access">
    <div><p className="eyebrow">Fintrix by Ceytrix</p><h1>{register?'Take control of your financial future.':'Welcome back to Fintrix.'}</h1>
      <p>{register?'Create your Fintrix account and start building a clearer picture of your finances.':'Your financial workspace, insights and business performance in one place.'}</p></div>
    <section className="panel stack">
      <LockKeyhole/><h2>{register?'Create your account':'Sign in to Fintrix'}</h2>
      <p>Preview only. Use the example address and fixed sample password. Never enter real credentials.</p>
      <Input label="Example email" type="email" autoComplete="off" defaultValue="owner@example.test"
        error={error} onChange={e=>setError(e.target.value==='owner@example.test'?'':'Use owner@example.test for the preview.')}/>
      <div className="password">
        <Input label="Sample password" autoComplete="off" readOnly type={visible?'text':'password'} value="Synthetic preview only"/>
        <button aria-label={visible?'Hide password':'Show password'} onClick={()=>toggle(!visible)}>{visible?<EyeOff/>:<Eye/>}</button>
      </div>
      {register?<small>Example length meets the 15–128 character requirement.</small>:<Link to="/preview/recovery">Account recovery information</Link>}
      <Button loading={loading} disabled={!!error} onClick={()=>{
        setLoading(true)
      }}>{register?'Preview registration':'Preview sign in'}</Button>
      {loading&&<><p role="status">Local simulation paused. No details sent.</p>
        <Button onClick={()=>navigate(register?'/preview/login':'/preview/workspaces')}>Continue preview</Button></>}
      <Link to={register?'/preview/login':'/preview/register'}>{register?'Already registered? Sign in':'Create an account'}</Link>
    </section>
  </div>
}

function WorkspaceCard({title,children}:{title:string,children:ReactNode}) {
  return <section className="panel stack"><h2>{title}</h2>{children}</section>
}
function Workspaces({choose}:{choose:(s:string)=>void}) {
  return <div className="workspace stack">
    <p className="eyebrow">Workspace selection · Synthetic examples</p>
    <h1>Welcome to Fintrix</h1><p>How would you like to manage your finances?</p>
    <div className="split">
      <WorkspaceCard title="Business Finance"><Building2/>
        <p>Manage financial statements, analyse business performance, monitor financial ratios and review financial reports.</p>
        <Link to="/preview/business/onboarding">Explore business setup →</Link></WorkspaceCard>
      <WorkspaceCard title="Personal Finance"><UserRound/>
        <p>Manage income and expenses, create monthly budgets, track savings goals and manage debts.</p>
        <strong>Coming Soon</strong><small className="sr-only">Planned · unavailable</small></WorkspaceCard>
    </div>
    <h2>Example workspaces</h2>
    {businesses.map((b,i)=><Link className="panel company" aria-label={b} aria-description={memberships[i]+' · LKR'} key={b} to="/preview/business/dashboard" onClick={()=>choose(b)}>
      <span aria-hidden>{['C','ET','ER'][i]}</span><div>{b}<p className="muted">{memberships[i]} · LKR</p></div><ChevronRight/></Link>)}
  </div>
}

function Onboard() {
  const [name,set]=useState('Ceytrix')
  const [currency,change]=useState('LKR')
  const [review,show]=useState(false)
  return <section className="workspace panel stack">
    <p className="eyebrow">Business setup · Synthetic preview</p><h1>Business details</h1>
    <Input label="Example business name" value={name} maxLength={150} onChange={e=>set(e.target.value)}/>
    <Select label="Base currency" options={['LKR','INR','USD','EUR','GBP']} value={currency} onChange={change}/>
    <p>Currency is fixed after the first statement. No business will be saved.</p>
    <Button disabled={!name.trim()} onClick={()=>show(true)}>Review details</Button>
    {review&&<Dialog title="Review business" close={()=>show(false)}>
      <p>{name.trim()} · {currency}</p><Link to="/preview/workspaces">Return to examples without saving</Link></Dialog>}
  </section>
}

export default function Lab() {
  const [business,choose]=useState(businesses[0])
  return <div className="lab"><Routes>
    <Route element={<PublicLayout/>}>
      <Route index element={<div className="stack"><h1>Preview index</h1><Link to="/design-preview">Design system</Link>
        {links.map(([url,label])=><Link key={url} to={'/preview/'+url}>{label}</Link>)}</div>}/>
      <Route path="public" element={<Hero/>}/>
      <Route path="login" element={<Access key="login"/>}/>
      <Route path="register" element={<Access key="register" register/>}/>
      <Route path="recovery" element={<section><h1>Account recovery</h1><p>Recovery is planned. This preview cannot send reset messages.</p><Link to="/preview/login">Return to sign in</Link></section>}/>
      <Route path="workspaces" element={<Workspaces choose={choose}/>}/>
      <Route path="business/onboarding" element={<Onboard/>}/>
      <Route path="*" element={<h1>Page not found</h1>}/>
    </Route>
    <Route path="business/:page" element={<Business business={business} choose={choose}/>}/>
  </Routes></div>
}
