import { useEffect, useState } from 'react'
import { Link } from 'react-router'
import { FileSearch, Banknote, ChartNoAxesCombined, Wallet, Waves, ChevronRight } from 'lucide-react'
import { Card, Button } from '../../components/ui'
import { Alert, Comparison, DataTable, Dialog, Status, Select, Tabs } from './controls'
import { movements, metrics, statementRows, statements, type Metric, type Report } from './fixtures'

import { CashFlow, Margins, Performance } from './Charts'

const icons=[ChartNoAxesCombined,Banknote,Wallet,Waves]
const path='/preview/business/'
function Amount({metric:m}:{metric:Metric}) {
  if(m.value===null) return <span className="muted">Unavailable</span>
  return <span className="amount">{m.unit==='LKR' && <small>LKR </small>}{m.value}{m.unit!=='LKR'&&m.unit}</span>
}

function DataDetails({report:r,source}:{report:Report,source?:string}) {
  return <details className="metadata"><summary>Data details</summary>
    <dl className="facts">
      <div><dt>Reporting context</dt><dd>Ceytrix · {r.period} · LKR</dd></div>
      <div><dt>Approved revisions</dt><dd>{r.states.map((s,i)=>s==='Approved'?statements[i]+' '+r.data.revision:null).filter(Boolean).join(', ')||'None'}</dd></div>
      <div><dt>Approval date</dt><dd>{r.approved?'10 Jan '+(r.data.year==='2025'?'2026':'2025')+' · Time unavailable':'Not approved'}</dd></div>
      <div><dt>Example retrieval</dt><dd>12 Jan 2026, 09:30 UTC+05:30</dd></div>
      {source&&<div><dt>Source reference</dt><dd><code>{source}</code></dd></div>}
      <div><dt>Calculation version</dt><dd>v1 · Standalone · Synthetic demonstration</dd></div>
    </dl>
  </details>
}

export function EvidencePanel({metric:m,report:r,close}:{metric:Metric,report:Report,close:()=>void}) {
  const y=r.data
  const index=metrics(r).findIndex(v=>v.label===m.label)
  const previous=r.prior&&m.value!==null?metrics({...r,data:r.prior,prior:undefined})[index]:undefined
  const [absolute,relative]=movements[index]
  const inputs=[
    [['Reported sales',y.revenue]],
    [['Profit before tax',y.operating],['Income tax','−'+y.tax]],
    [['Cash and equivalents',y.cash]],
    [['Operating activities',y.ocf]],
    [['Revenue',y.revenue],['Cost of goods sold','−'+y.cost]],
    [['Gross profit',y.gross],['Other operating income','0'],['Operating expenses','−'+y.expenses]],
    [['Gross profit',y.gross],['Revenue',y.revenue]],
    [['Operating profit',y.operating],['Revenue',y.revenue]],
    [['Net profit',y.profit],['Revenue',y.revenue]],
    [['Current assets',y.current],['Current liabilities',y.payable]],
    [['Cash',y.cash],['Receivables',y.receivables],['Current liabilities',y.payable]],
    [['Operating cash flow',y.ocf],['Capital expenditure','−'+y.capex]],
  ][index]
  return <Dialog side="right evidence" title="Financial evidence" close={close}>
    <div className="metricHeading"><h3>{m.label}</h3><div className="big"><Amount metric={m}/></div></div>
    <p>{m.definition}</p>
    <h3>How this was calculated</h3>
    <p>{m.formula}</p>
    {m.value===null?<p>No approved inputs</p>:<dl className="breakdown">
      {inputs.map(([label,v])=><div key={label}><dt>{label}</dt><dd>LKR {v}</dd></div>)}
    </dl>}
    <h3>Period comparison</h3>
    {previous?<dl className="breakdown">
      <div><dt>FY {r.prior?.year} · R1</dt><dd><Amount metric={previous}/></dd></div>
      <div><dt>{r.period}</dt><dd><Amount metric={m}/></dd></div>
      {absolute&&<div><dt>Change</dt><dd>{m.unit==='LKR'?'LKR ':''}{absolute}</dd></div>}
      {relative&&<div><dt>Relative change</dt><dd>{relative}</dd></div>}
    </dl>:<p>Comparison unavailable</p>}
    <dl className="facts">
      <div><dt>Source · {r.period}</dt><dd>{statements[m.source]}</dd></div>
      <div><dt>Revision</dt><dd>{r.states[m.source]==='Missing'?'Not available':y.revision}</dd></div>
      <div><dt>Approval status</dt><dd>{r.states[m.source]}</dd></div>
    </dl>
    <p>{m.reason??'Approved source available.'} {m.limit}</p>
    <DataDetails report={r} source={m.value!==null?m.inputs:undefined}/>
  </Dialog>
}

export function MetricCards({report:r,analysis=false}:{report:Report,analysis?:boolean}) {
  const [selected,set]=useState<Metric>()
  const [chart,setChart]=useState('Performance')
  const list=metrics(r)
  const [expanded,expand]=useState(analysis)
  return <>
    <div className={'kpis '+(expanded?'expanded':'')}>
      {list.slice(0,4).map((m,i)=>{
        const Icon=icons[i]
        return <button key={m.label} className="tile" onClick={()=>set(m)} aria-label={'Inspect '+m.label}
          aria-haspopup="dialog" aria-describedby={'amount-'+i}>
          <span className="line"><span className="inline-flex items-center gap-2"><Icon size={18}/>{m.label}</span><FileSearch size={17}/></span>
          <strong id={'amount-'+i}><Amount metric={m}/></strong>
          <span className="context">{m.comparison?<>{i<2?<Comparison text={m.comparison}/>:<span>{m.comparison}</span>} {i<2?'vs':'in'} FY 2024</>:m.reason??'No comparison'}</span>
        </button>
      })}
    </div>
    <button className="compact" aria-expanded={expanded} onClick={()=>expand(!expanded)}>
      {expanded?'Show fewer metrics':'Show cash and additional metrics'}</button>
    <div className="chartSwitch"><Tabs labels={['Performance','Cash flow','Margins']} active={chart} select={setChart}/></div>
    <div className="visuals" data-active={chart}><Performance report={r}/><CashFlow report={r}/><Margins report={r}/></div>
    <div className={'secondaryMetrics '+(expanded?'expanded':'')}>
      {['Operating results','Profit margins','Liquidity & cash'].map((title,i)=>
        <section key={title} className="panel"><h3>{title}</h3>
          {[list.slice(4,6),list.slice(6,9),list.slice(9)][i].map(m=>
            <button className="metricRow" key={m.label} onClick={()=>set(m)}>
              {m.label}<span><Amount metric={m}/><ChevronRight size={14}/></span>
            </button>)}
        </section>)}
    </div>
    {selected && <EvidencePanel metric={selected} report={r} close={()=>set(undefined)}/>}
  </>
}

export function StatementTable({report:r,compact=false}:{report:Report,compact?:boolean}) {
  const [selected,set]=useState<number>()
  const [message,show]=useState('')
  const y=r.data
  const status=selected===undefined?'':r.states[selected]
  const action=(s:string)=>s==='Submitted'&&r.manager?'Review':s==='Draft'&&r.editor?'Prepare':'View'
  const rows=statementRows(y)
  if(r.scenario==='Reconciliation issue') rows[2][5][1]=y.year==='2025'?'300,001':'150,001'
  const [kind,setKind]=useState('All types')
  const [filter,setFilter]=useState('All statuses')
  const visible=statements.map((name,i)=>({name,state:r.states[i],i})).filter(({name,state})=>
    (kind==='All types'||kind===name)&&(filter==='All statuses'||filter===state))
  const total=visible.filter(x=>x.state!=='Missing').length
  const records=visible.map(({name,state,i})=>{
    const missing=state==='Missing'
    const open=missing&&!r.editor?'N/A':<button className="textAction" aria-description={name} aria-haspopup="dialog"
      onClick={()=>{set(i);show('')}}>{missing?'Create preview':action(state)}</button>
    return {name,state,open,revision:missing?'N/A':y.revision,updated:missing?'Unavailable':'10 Jan '+(y.year==='2025'?'2026':'2025')}
  })
  const [mobile,setMobile]=useState(()=>window.matchMedia?.('(max-width: 639px)').matches??false)
  useEffect(()=>{
    const query=window.matchMedia?.('(max-width: 639px)')
    const update=()=>setMobile(query.matches)
    query?.addEventListener('change',update)
    return ()=>query?.removeEventListener('change',update)
  },[])
  return <section className="panel statements">
    {compact?<h3>Financial statements</h3>:<>
      <dl className="counts" aria-live="polite">
        {['Total statements','Approved','Awaiting approval','Draft'].map((label,i)=>
          <div key={label}><dt>{label}</dt><dd>{i===0?total:visible.filter(v=>v.state===(i===2?'Submitted':label)).length}</dd></div>)}
      </dl>
      <div className="filters">
        <Select label="Statement type" value={kind} options={['All types',...statements]} onChange={setKind}/>
        <Select label="Approval status" value={filter} options={['All statuses','Approved','Submitted','Draft','Missing']} onChange={setFilter}/>
      </div>
    </>}
    {!records.length?<p role="status">No matching statements.</p>:mobile?records.map(v=>
      <details key={v.name} className="statementRow"><summary>{v.name} <Status value={v.state}/></summary>
        <p>{r.period} · {v.revision} · Updated {v.updated}</p>{v.open}
      </details>):
      <DataTable caption="Statement revisions" headers={['Statement type','Period','Revision','Status','Last updated','Action']}
        rows={records.map(v=>[v.name,r.period,v.revision,<Status value={v.state}/>,v.updated,v.open])}/>}
    {!compact&&<p className="muted">Counts follow the filters. Missing statements are excluded from the total.</p>}
    {selected!==undefined && <Dialog side="right" title={statements[selected]} close={()=>set(undefined)}>
      <p>{r.period} · LKR · Synthetic {status!=='Missing'&&y.revision} <Status value={status}/></p>
      {status==='Missing'?<p>Start a draft by selecting this statement type and adding account lines. Creation is unavailable in this preview.</p>:
        <DataTable caption="Statement preview" headers={['Component','LKR']} rows={rows[selected]}/>}
      {status!=='Missing'&&<details><summary>Validation details</summary>
        {status==='Draft'&&r.scenario==='Reconciliation issue'?r.task:status==='Approved'?'Approved revision. Historical validation findings are not included in this example.':'No current validation results supplied.'}
      </details>}
      {status==='Submitted'&&r.manager&&<Button onClick={()=>show('Approval requires server revalidation. This preview leaves the submission unchanged.')}>Preview approval</Button>}
      {status==='Draft'&&r.editor&&<Button onClick={()=>show(r.scenario==='Reconciliation issue'?'Blocked by closing cash mismatch of LKR 1.00.':'Submission requires validation of the reviewed version. No changes saved.')}>Preview submission</Button>}
      <p role="status">{message}</p>
    </Dialog>}
  </section>
}

export function Dashboard({report:r,analysis=false}:{report:Report,analysis?:boolean}) {
  const y=r.data
  const [create,set]=useState('')
  const [kind,choose]=useState(statements[0])
  return <>
    <div className="reportHeading">
      <div className="summary">
        {!analysis&&<h1>Executive overview</h1>}
        <Status value={r.approved+' of 3 approved'}/>
      </div>
      <p className="muted"><strong>Ceytrix · {r.period} · LKR</strong> · 31 Dec {y.year} · Synthetic demonstration</p>
      <DataDetails report={r}/>
    </div>
    {r.task&&<Alert>{r.task} <Link to={path+(r.approved===3?'periods':'statements')}>{r.approved===3?'Check periods':'Inspect statements'}</Link></Alert>}
    <MetricCards report={r} analysis={analysis}/>
    {!analysis&&<>
      <div className="actions">
        {r.editor&&<><Button onClick={()=>set('financial period')}>Create financial period</Button>
          <Button variant="secondary" onClick={()=>set('financial statement')}>Create financial statement</Button></>}
        <Link to={path+'analysis'}>View financial ratios</Link>
        <Link to={path+'comparison'}>Compare reporting periods</Link>
      </div>
      <StatementTable report={r} compact/>
    </>}
    {create&&<Dialog title={'Create '+create} close={()=>set('')}>
      <Card>Preview only · Ceytrix · {r.period}
        {create==='financial period'?<p>Next annual period · 1 Jan – 31 Dec 2026. Confirm inclusive dates before entering any statements.</p>:
          <><select aria-label="Statement type" value={kind} onChange={e=>choose(e.target.value)}>{statements.map(s=><option key={s}>{s}</option>)}</select>
            <p>{r.states[statements.indexOf(kind)]==='Missing'?'Eligible for first draft.':'Already exists. Review the current revision before starting a correction.'}</p></>}
      </Card><Button onClick={()=>set('')}>Done</Button>
    </Dialog>}
  </>
}
