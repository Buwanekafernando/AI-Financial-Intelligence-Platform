import { useId, useState, type ReactNode } from 'react'
import { Alert, DataTable } from './controls'
import { statementRows, type Report, type Year } from './fixtures'

// Coordinates only. Display and table values always come from the original strings.
function coordinate(amount:string) {
  return amount?.trim()?Number(amount.replaceAll(',','').replace('−','-')):NaN
}
export function scale(values:number[]) {
  const low=Math.min(0,...values), high=Math.max(0,...values)
  const raw=(high-low || 1)/4
  const power=10**Math.floor(Math.log10(raw))
  const step=([1,2,2.5,5,10].find(n=>n*power>=raw)??10)*power
  const start=Math.floor(low/step)
  const end=Math.ceil(high/step)
  const count=end-start||1
  return {
    ticks:Array.from({length:count+1},(_,i)=>(start+i)*step),
    position:(n:number)=>100*(n/step-start)/count,
  }
}

export function waterfall(values:number[]) {
  let running=0
  return values.map((amount,i)=>{
    const total=i===0||i===values.length-1
    const from=total?0:running
    running=from+amount
    return {from,to:running,total}
  })
}

const moneyFormat=new Intl.NumberFormat('en',{notation:'compact',maximumFractionDigits:2})
const performance=[
  ['Revenue','revenue'],['Gross profit','gross'],['Operating profit','operating'],['Net profit','profit']
] as const
const margins=[['Gross','grossMargin'],['Operating','opMargin'],['Net','margin']] as const
const cashLabels=['Opening','Operating','Investing','Financing','FX','Closing']

function Figure({title,description,years,children,rows,headers,note,variant}:{
  title:string,description:string,years:Year[],children:ReactNode,rows:string[][],headers:string[],note?:string,variant:string
}) {
  const id=useId()
  return <figure className={'panel viz '+variant} aria-labelledby={id} aria-describedby={id+'-desc'}>
    <figcaption><h3 id={id}>{title}</h3>
      <div className="legend">{variant==='margins'?'%':'LKR'}
        {variant==='waterfall'?' · FY '+years[0].year:years.map((y,i)=>
          <span key={y.year}>FY {y.year}{years.length>1&&
            <small> · {variant==='margins'?(i?'lower':'upper'):(i?'right':'left')}</small>}</span>)}
      </div>
    </figcaption>
    <p className="sr-only" id={id+'-desc'}>{description} Focus or tap a group for exact values.</p>
    {children}
    {note&&<p className="muted">{note}</p>}
    <details><summary>View {title.toLowerCase()} values</summary>
      <DataTable caption={title+' values'} headers={headers} rows={rows}/>
    </details>
  </figure>
}

function Mark({description,children}:{description:string,children:ReactNode}) {
  const [open,set]=useState(false)
  return <button className="mark" aria-label={description}
    onMouseEnter={()=>set(true)} onMouseLeave={()=>set(false)}
    onFocus={()=>set(true)} onBlur={()=>set(false)} onClick={()=>set(true)}
    onKeyDown={e=>{if(e.key==='Escape')set(false)}}>
      {children}
      {open&&<span className="valueTip" role="tooltip">{description}</span>}
    </button>
}

function Axis({domain,horizontal=false}:{domain:ReturnType<typeof scale>,horizontal?:boolean}) {
  return <div className="axis" aria-hidden>
    {domain.ticks.map(t=><span key={t} className={t===0?'baseline':''}
      style={{[horizontal?'left':'bottom']:domain.position(t)+'%'}}>
      <i>{moneyFormat.format(t)}{horizontal?'%':''}</i></span>)}
  </div>
}

function Bar({a,b,kind='current',horizontal=false}:{a:number,b:number,kind?:string,horizontal?:boolean}) {
  const start=Math.min(a,b)+'%', length=Math.abs(a-b)+'%'
  return <svg className={'bar '+kind} width="100%" height="100%" aria-hidden>
    <rect x={horizontal?start:0} y={horizontal?0:100-Math.max(a,b)+'%'}
      width={horizontal?length:'100%'} height={horizontal?'100%':length} rx="3"/>
  </svg>
}

export function Performance({report:r,mini=false}:{report:Report,mini?:boolean}) {
  if(r.states[0]!=='Approved')return <Alert>Performance requires an approved income statement.</Alert>
  const years=r.prior?[r.prior,r.data]:[r.data]
  const values=years.flatMap(y=>performance.map(([,key])=>coordinate(y[key])))
  if(!values.every(Number.isFinite))return <Alert>Performance amounts incomplete.</Alert>
  const domain=scale(values)
  return <Figure title="Financial performance" variant={mini?'columns mini':'columns'} years={years}
    description="Annual revenue and profits from approved income statements. Columns start at zero, earlier year first."
    headers={['LKR',...years.map(y=>'FY '+y.year)]}
    rows={performance.map(([label,key])=>[label,...years.map(y=>y[key])])}>
    <div className="plot">
      <Axis domain={domain}/>
      {performance.map(([label,key])=>
        <Mark key={key} description={label+' · '+years.map(y=>'FY '+y.year+' LKR '+y[key]).join(' / ')}>
          {years.map(y=><Bar key={y.year} a={domain.position(0)} b={domain.position(coordinate(y[key]))}
            kind={y===r.prior?'prior':'current'}/>)}
          <span className="category">{label}</span>
        </Mark>)}
    </div>
  </Figure>
}

export function CashFlow({report:r}:{report:Report}) {
  if(r.states[2]!=='Approved')return <Alert>Approved cash flow unavailable.</Alert>
  const rows=statementRows(r.data)[2].slice(0,6)
  const values=rows.map(([,v])=>coordinate(v))
  if(!values.every(Number.isFinite))return <Alert>Cash bridge incomplete.</Alert>
  const steps=waterfall(values)
  const domain=scale(steps.flatMap(s=>[s.from,s.to]))
  return <Figure title="Cash flow waterfall" variant="waterfall" years={[r.data]}
    description="Opening and closing balances start at zero. Intermediate steps show signed cash movements."
    note="Statement cash at period end · No live bank connection" headers={['Cash bridge','LKR']} rows={rows}>
    <div className="plot">
      <Axis domain={domain}/>
      {steps.map(({from,to,total},i)=>{
        const [label,v]=rows[i]
        const sign=total?'':from===to?'0':to>from?'+':'−'
        return <Mark key={label} description={label+' · LKR '+v}>
          <Bar a={domain.position(from)} b={domain.position(to)} kind={total?'total':to<from?'outflow':'current'}/>
          {sign&&<b style={{bottom:domain.position(Math.max(from,to))+'%'}}>{sign}</b>}
          {i<steps.length-1&&<i className="connector" style={{bottom:domain.position(to)+'%'}}/>}
          <span className="category">{cashLabels[i]}</span>
        </Mark>
      })}
    </div>
  </Figure>
}

export function Margins({report:r}:{report:Report}) {
  if(r.states[0]!=='Approved')return <Alert>Profit margins require an approved income statement.</Alert>
  const years=r.prior?[r.prior,r.data]:[r.data]
  const values=years.flatMap(y=>margins.map(([,key])=>coordinate(y[key])))
  if(!values.every(Number.isFinite))return <Alert>Margin comparison unavailable.</Alert>
  const domain=scale(values)
  return <Figure title="Profit margins" variant="margins" years={years}
    description="Gross, operating and net profit as percentages of revenue. Earlier year above current year."
    note={r.prior?'Net margin · '+r.data.marginMovement+' vs FY '+r.prior.year:'No eligible comparison period.'}
    headers={['Margin',...years.map(y=>'FY '+y.year)]}
    rows={margins.map(([label,key])=>[label,...years.map(y=>y[key]+'%')])}>
    <div className="plot">
      <Axis domain={domain} horizontal/>
      {margins.map(([label,key])=><Mark key={key} description={label+' margin · '+years.map(y=>'FY '+y.year+' '+y[key]+'%').join(' / ')}>
        <span className="category">{label}</span>
        {years.map(y=><Bar horizontal key={y.year} a={domain.position(0)} b={domain.position(coordinate(y[key]))}
          kind={y===r.prior?'prior':'current'}/>)}
      </Mark>)}
    </div>
  </Figure>
}
