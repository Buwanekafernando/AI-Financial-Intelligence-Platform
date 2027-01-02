import { afterEach, beforeAll, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { App } from '../app/App'
import { CashFlow, Margins, Performance, scale, waterfall } from '../features/preview/Charts'
import { report } from '../features/preview/fixtures'

const full=report('FY 2025','Approved','Owner')
beforeAll(()=>{
  HTMLDialogElement.prototype.showModal=function(){this.open=true}
  HTMLDialogElement.prototype.close=function(){this.open=false}
})
afterEach(()=>{
  cleanup()
  vi.unstubAllGlobals()
  history.replaceState({},'','/')
})
async function open(route='business/dashboard') {
  history.replaceState({},'','/preview/'+route)
  render(<App/>)
  await screen.findByText('Preview index',{},{timeout:8000})
}
const click=(name:string)=>fireEvent.click(screen.getByRole('button',{name}))
const select=(name:string,value:string)=>fireEvent.change(screen.getByLabelText(name),{target:{value}})
function scenario(value:string) {
  click('Preview controls')
  select('Scenario',value)
  click('Done')
}

it('matches grouped revenue geometry to exact table and keyboard tooltip values',()=>{
  render(<Performance report={full}/>)
  const figure=screen.getByRole('figure',{name:'Financial performance'})
  const revenue=within(figure).getByRole('button',{name:/Revenue/})
  expect([...revenue.querySelectorAll('rect')].map(el=>el.getAttribute('height'))).toEqual(['80%','100%'])
  fireEvent.focus(revenue)
  expect(screen.getByRole('tooltip').textContent).toContain('FY 2024 LKR 800,000 / FY 2025 LKR 1,000,000')
  fireEvent.keyDown(revenue,{key:'Escape'})
  expect(screen.queryByRole('tooltip')).toBeNull()
  fireEvent.click(screen.getByText('View financial performance values'))
  const table=screen.getByRole('table',{name:'Financial performance values'})
  within(table).getByText('350,000')
  within(table).getByText('600,000')
})
it('represents negative running balances and a zero movement without changing direction',()=>{
  const steps=waterfall([20,-40,0,5,0,-15])
  expect(steps.map(x=>[x.from,x.to])).toEqual([[0,20],[20,-20],[-20,-20],[-20,-15],[-15,-15],[0,-15]])
  expect(scale([-20,20]).position(0)).toBe(50)
})
it('keeps signed flows and zero FX in the cash evidence',()=>{
  render(<CashFlow report={full}/>)
  screen.getByRole('button',{name:'Investing · LKR −100,000'})
  screen.getByRole('button',{name:'FX effect · LKR 0'})
  expect(document.querySelectorAll('.connector')).toHaveLength(5)
})
it('allows negative and above-100% margins and identifies percentage points',()=>{
  const domain=scale([-40,150])
  expect(domain.position(-40)).toBeGreaterThanOrEqual(0)
  expect(domain.position(150)).toBeLessThanOrEqual(100)
  expect(domain.position(0)).toBeGreaterThan(0)
  render(<Margins report={full}/>)
  screen.getByRole('button',{name:/Net margin.*20%.*24%/})
  screen.getByText(/4 percentage points/)
})
it('retains one year without fabricating a baseline',()=>{
  render(<Performance report={report('FY 2025','No comparison','Owner')}/>)
  expect(document.querySelectorAll('.mark rect')).toHaveLength(4)
  expect(document.body.textContent).not.toContain('2024')
})
it('withholds a chart when an amount is missing instead of coercing it to zero',()=>{
  render(<Margins report={{...full,data:{...full.data,margin:''}}}/>)
  screen.getByText('Margin comparison unavailable.')
  expect(document.querySelector('rect')).toBeNull()
})
it('provides a signed breakdown and eligible comparative results',async()=>{
  await open()
  click('Inspect Net profit')
  const panel=within(screen.getByRole('dialog'))
  panel.getByText('LKR −110,000')
  panel.getByText('160,000')
  panel.getByText('LKR +80,000')
  panel.getByText('+50%')
  panel.getByText('Data details')
})
it('shows only paired source amounts for closing cash',async()=>{
  await open()
  click('Inspect Closing cash')
  const panel=within(screen.getByRole('dialog'))
  panel.getByText('150,000')
  expect(panel.queryByText('Relative change')).toBeNull()
  expect(panel.queryByText('Change')).toBeNull()
})
it('orders the business option first and scopes viewer onboarding to guidance',async()=>{
  await open('workspaces')
  expect(screen.getAllByRole('heading',{level:2})[0].textContent).toBe('Business Finance')
  screen.getByText('Coming Soon')
  const link=screen.getByRole('link',{name:'Example Retail Business'})
  expect(link.textContent).toContain('Viewer · LKR')
  fireEvent.click(link)
  screen.getByText("Let's set up your financial workspace")
  expect(screen.queryByRole('button',{name:'Create a reporting period'})).toBeNull()
})
it('removes identity, financial navigation and data on denial',async()=>{
  await open()
  scenario('Permission denied')
  screen.getByRole('alert')
  expect(document.body.textContent).not.toMatch(/Owner|Ceytrix|240,000|Financial Statements|Revenue/)
  fireEvent.click(screen.getByRole('link',{name:'Return to Workspaces'}))
  screen.getByText('Welcome to Fintrix')
})
it('filters submitted statements and excludes missing kinds from counts',async()=>{
  await open('business/statements')
  scenario('Awaiting review')
  expect(document.querySelector('.counts dd')?.textContent).toBe('1')
  select('Approval status','Submitted')
  expect(document.querySelectorAll('tbody tr')).toHaveLength(1)
  select('Statement type','Balance sheet')
  screen.getByText('No matching statements.')
  expect(document.querySelector('.counts dd')?.textContent).toBe('0')
})
it('uses expandable statement summaries and switches charts on a phone',async()=>{
  vi.stubGlobal('matchMedia',()=>({matches:true,addEventListener:()=>{},removeEventListener:()=>{}}))
  await open()
  click('Cash flow')
  expect(document.querySelector('.visuals')?.getAttribute('data-active')).toBe('Cash flow')
  const row=document.querySelector<HTMLDetailsElement>('.statementRow')!
  fireEvent.click(row.querySelector('summary')!)
  expect(row.open).toBe(true)
  fireEvent.click(within(row).getByText('View'))
  screen.getByText('Validation details')
})
it('isolates preview fixtures from the normal entry page',()=>{
  render(<App/>)
  expect(document.querySelector('.visuals')).toBeNull()
  expect(document.body.textContent).not.toContain('1,000,000')
})

it('folds inactive navigation groups and keeps the current module visible',async()=>{
  await open()
  click('Financial management')
  expect(screen.queryByRole('link',{name:'Financial Statements'})).toBeNull()
  click('Financial management')
  fireEvent.click(screen.getByRole('link',{name:'Financial Statements'}))
  expect(screen.getByRole('link',{name:'Financial Statements'}).getAttribute('aria-current')).toBe('page')
  expect(screen.queryByRole('button',{name:'Financial management'})).toBeNull()
})

it('keeps account destinations together in the profile menu',async()=>{
  await open()
  const rail=within(screen.getByRole('navigation',{name:'Business navigation'}))
  expect(rail.queryByRole('link',{name:'Settings'})).toBeNull()
  expect(rail.queryByRole('button',{name:'Sign Out'})).toBeNull()
  fireEvent.click(screen.getByText(/Profile · Owner/))
  screen.getByRole('link',{name:'Profile'})
  screen.getByRole('link',{name:'Settings'})
  click('Sign Out')
  screen.getByRole('dialog',{name:'Leave this preview?'})
})

it('puts calculation and comparison ahead of administrative data',async()=>{
  await open()
  click('Inspect Net profit')
  const dialog=screen.getByRole('dialog')
  const content=dialog.textContent!
  expect(content.indexOf('How this was calculated')).toBeLessThan(content.indexOf('Period comparison'))
  expect(content.indexOf('Period comparison')).toBeLessThan(content.indexOf('Approval status'))
  expect(dialog.querySelector('details')?.open).toBe(false)
})
