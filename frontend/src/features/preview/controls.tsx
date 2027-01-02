import { useLayoutEffect, useId, useRef, useState, type ReactNode } from 'react'
import { CircleAlert, X, ChevronRight, ArrowUpRight, ArrowDownRight } from 'lucide-react'
import { Link } from 'react-router'
import { Badge, Button } from '../../components/ui'

export function Select({label,value,options,onChange}:{
  label:string, value:string, options:readonly string[], onChange:(v:string)=>void
}) {
  return <label className="picker"><span>{label}</span>
    <select value={value} onChange={e=>onChange(e.target.value)}>
      {options.map(v=><option key={v}>{v}</option>)}
    </select>
  </label>
}

export function Dialog({title,close,children,side=''}:{
  title:string, close:()=>void, children:ReactNode, side?:string
}) {
  const ref=useRef<HTMLDialogElement>(null)
  const id=useId()
  useLayoutEffect(()=>{
    const node=ref.current!
    const previous=document.activeElement
    const root=document.scrollingElement
    const offset=root?.scrollTop
    node.showModal()
    return ()=>{
      node.close()
      if(previous instanceof HTMLElement && previous.isConnected) previous.focus({preventScroll:true})
      if(root && offset!==undefined && root.scrollTop!==offset) root.scrollTop=offset
    }
  },[])
  return <dialog ref={ref} aria-labelledby={id} className={side}
    onCancel={e=>{e.preventDefault(); close()}}>
    <div className="line"><h2 id={id}>{title}</h2><button aria-label="Close" onClick={close}><X /></button></div>
    {children}
  </dialog>
}

export function Confirm({close,confirm}:{close:()=>void,confirm:()=>void}) {
  return <Dialog title="Leave this preview?" close={close}>
    <p>Return to the sign-in example. No real session is active.</p>
    <div className="actions"><Button variant="secondary" onClick={close}>Stay</Button>
      <Button onClick={confirm}>Leave preview</Button></div>
  </Dialog>
}

export function Dropdown({label,children}:{label:ReactNode,children:ReactNode}) {
  const ref=useRef<HTMLDetailsElement>(null)
  return <details ref={ref} className="dropdown" onBlur={e=>{
    if(!e.currentTarget.contains(e.relatedTarget)) e.currentTarget.open=false
  }} onKeyDown={e=>{
    if(e.key==='Escape'){e.currentTarget.open=false; e.currentTarget.querySelector('summary')?.focus()}
  }}>
    <summary>{label}</summary><div onClick={()=>{
      ref.current!.open=false
      ref.current!.querySelector('summary')?.focus()
    }}>{children}</div>
  </details>
}

export function Tabs({labels,active,select}:{labels:string[],active:string,select:(s:string)=>void}) {
  return <div className="segments" role="group" aria-label="Chart view">
    {labels.map(s=><button key={s} aria-pressed={s===active} onClick={()=>select(s)}>{s}</button>)}
  </div>
}

export function Tooltip({text}:{text:string}) {
  const id=useId()
  const [open,set]=useState(false)
  return <span className="tip" onMouseLeave={()=>set(false)}>
    <button aria-label="About this report" aria-describedby={open?id:undefined}
      onClick={()=>set(true)} onFocus={()=>set(true)} onMouseEnter={()=>set(true)}
      onBlur={()=>set(false)} onKeyDown={e=>{if(e.key==='Escape')set(false)}}>ⓘ</button>
    {open && <span role="tooltip" id={id}>{text}</span>}
  </span>
}

export function Alert({children}:{children:ReactNode}) {
  return <div className="notice" role="status"><CircleAlert size={19} aria-hidden />{children}</div>
}
export function Skeleton() {
  return <div role="status">Loading report…<div className="skeleton" /></div>
}
export function Breadcrumbs({page}:{page:string}) {
  return <nav className="crumb" aria-label="Breadcrumb"><Link to="/preview/workspaces">Workspaces</Link>
    <ChevronRight size={15}/><span aria-current="page">{page}</span></nav>
}
export function DataTable({caption,headers,rows,size=10}:{
  caption:string,headers:string[],rows:ReactNode[][],size?:number
}) {
  const [page,set]=useState(0)
  const count=Math.ceil(rows.length/size)
  const index=Math.max(0,Math.min(page,count-1))
  return <>
    <div className="scroll" tabIndex={0} role="region" aria-label={caption}>
      <table className={headers.length>4?'stackTable':''}><caption className="sr-only">{caption}</caption>
        <thead><tr>{headers.map(h=><th scope="col" key={h}>{h}</th>)}</tr></thead>
        <tbody>{rows.slice(index*size,(index+1)*size).map(([head,...cells],i)=>
          <tr key={i}><th scope="row">{head}</th>{cells.map((x,j)=><td data-label={headers[j+1]} key={j}>{x}</td>)}</tr>)}</tbody>
      </table>
    </div>
    {count>1 && <nav className="actions" aria-label="Pagination">
      <button disabled={!index} onClick={()=>set(index-1)}>Previous</button>
      {index+1} / {count}
      <button disabled={index+1>=count} onClick={()=>set(index+1)}>Next</button>
    </nav>}
  </>
}

export function Status({value}:{value:string}) {
  return <Badge tone={value==='Approved'?'success':value==='Submitted'?'warning':'info'}>{value}</Badge>
}
export function Comparison({text}:{text:string}) {
  const Direction=text.startsWith('−')?ArrowDownRight:ArrowUpRight
  return <span className="delta"><Direction size={16} aria-hidden/>{text}</span>
}
