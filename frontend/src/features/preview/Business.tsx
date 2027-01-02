import { useEffect, useState, type ReactNode } from 'react'
import { Link, NavLink, useNavigate, useParams } from 'react-router'
import { LayoutDashboard, CalendarDays, Files, ListChecks, ChartPie, ChartColumn, Building2, Users,
  History, User, PanelLeft, Menu, SlidersHorizontal, ChevronDown, type LucideIcon } from 'lucide-react'
import { FintrixLogo } from '../../components/brand'
import { ThemeToggle } from '../../app/theme'
import { Button, ErrorState } from '../../components/ui'
import { Alert, Breadcrumbs, Confirm, DataTable, Dialog, Dropdown, Select, Skeleton } from './controls'
import { businesses, memberships, periods, roles, scenarios, report, type Report } from './fixtures'
import { Dashboard, StatementTable } from './Finance'

const base='/preview/business/'
type Item=[string,string,LucideIcon]
const groups:[string,Item[]][]=[
  ['Overview',[['dashboard','Dashboard',LayoutDashboard]]],
  ['Financial management',[['periods','Financial Periods',CalendarDays],['statements','Financial Statements',Files],['reconciliation','Reconciliation',ListChecks]]],
  ['Analytics',[['analysis','Financial Ratios',ChartPie],['comparison','Performance Comparison',ChartColumn]]],
  ['Workspace',[['information','Business Information',Building2],['team','Team Members',Users],['audit','Audit History',History]]],
]
function NavigationItem({item,close}:{item:Item,close:()=>void}) {
  const [slug,label,Icon]=item
  return <NavLink to={base+slug} title={label} aria-label={label} onClick={close}><Icon/><span>{label}</span></NavLink>
}

function Sidebar({collapsed,toggle,close,manager}:{
  collapsed:boolean,toggle?:()=>void,close:()=>void,manager:boolean
}) {
  const {page}=useParams()
  const [folded,setFolded]=useState<string[]>([])
  return <nav className="rail" aria-label="Business navigation">
    {toggle&&<div className="line">{!collapsed&&<Link to="/preview"><FintrixLogo/></Link>}
      <button onClick={toggle} aria-label={collapsed?'Expand sidebar':'Collapse sidebar'}><PanelLeft/></button></div>}
    {groups.map(([group,items])=>{
      // Always reveal the current route, including after browser history navigation.
      const canFold=!collapsed && items.length>1 && !items.some(([slug])=>slug===page)
      const expanded=!canFold || !folded.includes(group)
      return <div key={group}>
        <h2>{canFold?<button aria-expanded={expanded} onClick={()=>setFolded(current=>
          expanded?[...current,group]:current.filter(name=>name!==group))}>{group}<ChevronDown/></button>:group}</h2>
        {expanded&&items.filter(([slug])=>slug!=='audit'||manager).map(item=>
          <NavigationItem key={item[0]} item={item} close={close}/>)}
      </div>
    })}
  </nav>
}

function ProfileMenu({role,leave}:{role:string,leave:()=>void}) {
  return <Dropdown label={<><User size={18}/><span>Profile · {role}</span><ChevronDown size={14}/></>}>
    <Link to={base+'profile'}>Profile</Link>
    <Link to={base+'settings'}>Settings</Link>
    <Link to="/preview/workspaces">Switch workspace</Link>
    <button onClick={leave}>Sign Out</button>
  </Dropdown>
}

function Drawer({close,children}:{close:()=>void,children:ReactNode}) {
  return <Dialog title="Navigation" side="left" close={close}>{children}</Dialog>
}

function ContextSelectors({business,change,period,setPeriod}:{
  business:string,change:(s:string)=>void,period:string,setPeriod:(s:string)=>void
}) {
  return <div className="contexts">
    <Select label="Business" value={business} options={businesses} onChange={change}/>
    {business===businesses[0]&&period&&<Select label="Financial period" value={period} options={periods} onChange={setPeriod}/>}
  </div>
}

function Section({slug,r,business}:{slug:string,r:Report,business:string}) {
  const [notice,set]=useState('')
  const year=r.data.year
  switch(slug) {
    case 'profile':return <p>Synthetic account · {r.role} in {business}</p>
    case 'settings':return <p>Use the Light, Dark or System controls in the header. Only appearance is saved locally.</p>
    case 'information':return <p>{business} · Base currency LKR · Standalone reporting</p>
    case 'team':return <DataTable caption="Synthetic team" headers={['Example member','Role']}
      rows={roles.slice(0,4).map((role,i)=>['Member '+(i+1),role])} size={3}/>
    case 'periods':return <><p>{r.period} · 1 Jan – 31 Dec {year} · Open</p>
      {r.manager&&<Button onClick={()=>set(r.states.some(s=>['Draft','Submitted'].includes(s))?
        'Resolve pending work before closing.':'Closing would make this period read-only. No changes made.')}>Preview close</Button>}
      <p>FY 2023 · Closed · Historical example</p>
      {r.role==='Owner'&&<Button onClick={()=>set('Reopening requires a recorded reason. The example remains closed.')}>Preview reopen</Button>}
      <p role="status">{notice}</p></>
    case 'audit':return r.manager?<DataTable headers={['Revision','Action','Date']} caption="Synthetic audit history"
      rows={r.states.flatMap((s,i)=>s==='Missing'?[]:[[('Statement '+(i+1)+' · '+r.data.revision),s,'10 Jan '+(year==='2025'?'2026':'2025')]])}/>:<Alert>Permission denied</Alert>
    case 'statements':return <StatementTable report={r}/>
    case 'reconciliation':return <><Alert>{r.scenario==='Reconciliation issue'?r.task:'No current validation run supplied. Check the statement version before review.'}</Alert><StatementTable report={r}/></>
    default:return <Dashboard report={r} analysis={slug!=='dashboard'}/>
  }
}

export function Business({business,choose}:{business:string,choose:(v:string)=>void}) {
  const {page='dashboard'}=useParams()
  const title=page==='profile'?'Profile':page==='settings'?'Settings':
    groups.flatMap(([,items])=>items).find(([slug])=>page===slug)?.[1]
  const [collapsed,collapse]=useState(false)
  const [modal,setModal]=useState('')
  const [period,setPeriod]=useState(periods[0])
  const [role,setRole]=useState(memberships[businesses.indexOf(business)]??'Unresolved')
  const [scenario,setScenario]=useState(scenarios[0])
  const [pendingRole,pickRole]=useState(role)
  const [pendingScenario,pickScenario]=useState(scenario)
  function configure() {
    pickRole(role)
    pickScenario(scenario)
    setModal('controls')
  }
  // Cancel the simulated response when its source context changes.
  useEffect(()=>{
    if(scenario!=='Refreshing'||modal) return
    const timer=window.setTimeout(()=>setScenario('Approved'),5000)
    return ()=>window.clearTimeout(timer)
  },[business,period,scenario,role,modal])
  const navigate=useNavigate()
  const r=report(period,scenario,role)
  const close=()=>setModal('')
  const leave=()=>setModal('leave')
  function change(v:string) {
    choose(v)
    setRole(memberships[businesses.indexOf(v)]??"Unresolved")
    setPeriod(periods[0])
    setScenario(scenarios[0])
    navigate(base+'dashboard')
  }
  const denied=(!roles.includes(role)||role==='Unresolved')||scenario==='Permission denied'||(page==='audit'&&!r.manager)
  const empty=business!==businesses[0]||scenario==='Empty workspace'
  const sidebar={close,manager:r.manager&&!denied}
  if(denied) return <main className="wrap">
    <section className="welcome panel" role="alert">
      <FintrixLogo/><h1>You don't have access to this workspace.</h1>
      <p>Your current permissions do not allow you to view this information. Contact your workspace administrator or select another workspace.</p>
      <Link className="button primary" to="/preview/workspaces">Return to Workspaces</Link>
      <ThemeToggle/>
    </section>
  </main>
  if(!title) return <h1>Page not found</h1>
  return <div className={'shell '+(collapsed?'narrow':'')}>
    <a className="skip" href="#report">Skip to content</a>
    <aside><Sidebar {...sidebar} collapsed={collapsed} toggle={()=>collapse(!collapsed)}/></aside>
    <div className="surface">
      <header className="bar">
        <div className="mobileLine"><button aria-label="Open navigation" onClick={()=>setModal('nav')}><Menu/></button><FintrixLogo/></div>
        <ThemeToggle/>
        <ProfileMenu role={role} leave={leave}/>
        <ContextSelectors business={business} change={change} period={empty?'':period} setPeriod={setPeriod}/>
      </header>
      <main id="report" tabIndex={-1}>
        <div className="line"><Breadcrumbs page={title}/>
          <button className="tune" onClick={configure}><SlidersHorizontal size={16}/> Preview controls</button>
        </div>
        {page!=='dashboard'&&<h1>{title}</h1>}
        {page==='dashboard'&&(empty||['Loading','Refreshing','Error'].includes(scenario))&&<h1>Executive overview</h1>}
        {(page!=='dashboard'||empty||['Loading','Refreshing','Error'].includes(scenario))&&
          <p className="muted">{business} · Synthetic demonstration {!empty&&'· '+period}</p>}
        {scenario==='Loading'||scenario==='Refreshing'?<Skeleton/>:
          scenario==='Error'?<ErrorState message="Example report failed to load." retry={()=>setScenario('Approved')}/>:
          empty&&!['profile','settings','information','team'].includes(page)?
            <section className="welcome panel">
              <h2>Let's set up your financial workspace</h2>
              <p className="sr-only">No reporting periods in this workspace.</p>
              <p>Start by creating your first financial reporting period. You can then add your financial statements and review your business performance.</p>
              <ol>{['Create a reporting period','Add financial statements','Review financial performance'].map((step,i)=>
                <li key={step}><b>{i+1}</b>{step}</li>)}</ol>
              {r.editor?<Button onClick={()=>setModal('period')}>Create a reporting period</Button>:<p>Ask a preparer to set up reporting.</p>}
            </section>:
            <Section key={[business,period,page,scenario,role].join(':')} slug={page} r={r} business={business}/>}
      </main>
      <footer><FintrixLogo variant="footer"/><Link to="/preview">Preview index</Link></footer>
    </div>
    {modal==='period'&&empty&&r.editor&&<Dialog title="Reporting period preview" close={close}>
      <p>{business} · FY 2025 · 1 Jan – 31 Dec 2025</p><p>These inclusive dates become fixed after the first statement. No records will be created.</p>
      <Button onClick={close}>Done</Button>
    </Dialog>}
    {modal==='nav'&&<Drawer close={close}><Sidebar {...sidebar} collapsed={false}/></Drawer>}
    {modal==='controls'&&<Dialog title="Preview controls" close={close}>
      <p>Local scenarios only. Switching businesses resets the report. The two example companies start empty.</p>
      <Select label="Role" options={roles} value={pendingRole} onChange={pickRole}/>
        {business===businesses[0]?<Select label="Scenario" options={scenarios} value={pendingScenario} onChange={pickScenario}/>:
          <p>Choose Ceytrix to explore statement scenarios.</p>}
      <Button onClick={()=>{setRole(pendingRole);setScenario(pendingScenario);close()}}>Done</Button>
      {business===businesses[0]&&pendingRole===role&&pendingScenario===scenario&&<Button variant="secondary" onClick={()=>{setScenario('Refreshing');close()}}>Simulate 5-second refresh</Button>}
    </Dialog>}
    {modal==='leave'&&<Confirm close={close} confirm={()=>{choose(businesses[0]);navigate('/preview/login')}}/>}
  </div>
}
