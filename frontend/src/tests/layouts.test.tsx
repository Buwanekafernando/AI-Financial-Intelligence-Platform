import { afterEach, beforeAll, expect, it } from 'vitest'
import { cleanup, fireEvent, render, screen, within } from '@testing-library/react'
import { App } from '../app/App'
import { businesses, years, report, metrics } from '../features/preview/fixtures'
import { FinancialMetricCard } from '../components/FinancialMetricCard'

beforeAll(()=>{
  // jsdom has no modal top layer. Edge covers native trapping and Escape.
  HTMLDialogElement.prototype.showModal=function(){ this.open=true; this.querySelector('button')?.focus() }
  HTMLDialogElement.prototype.close=function(){this.open=false}
})
afterEach(()=>{
  cleanup()
  localStorage.clear()
  history.replaceState({},'','/')
})

async function open(route='business/dashboard') {
  history.replaceState({},'','/preview/'+route)
  render(<App/>)
  await screen.findByText('Preview index',{},{timeout:5000})
}
function button(name:string) { return screen.getByRole('button',{name}) }
function select(label:string,value:string) {
  fireEvent.change(screen.getByLabelText(label),{target:{value}})
}
function controls(label:string,value:string){
  fireEvent.click(button('Preview controls'))
  select(label,value)
  fireEvent.click(button('Done'))
}
function navigate(label:string){
  fireEvent.click(screen.getByRole('link',{name:label}))
}
const scenario=(value:string)=>controls('Scenario',value)

it('links the public layout to the business example and switches theme',async()=>{
  await open('public')
  fireEvent.click(button('Dark'))
  expect(document.documentElement.dataset.theme).toBe('dark')
  navigate('Explore the example')
  button('Inspect Revenue')
})
it('has no active personal finance entry or balances in selection',async()=>{
  await open('workspaces')
  screen.getByText('Planned · unavailable')
  expect(screen.queryByRole('link',{name:/personal/i})).toBeNull()
  expect(document.body.textContent).not.toContain('1,000,000')
  navigate(businesses[1])
  screen.getByText('No reporting periods in this workspace.')
})
it('shows an onboarding review without saving a business',async()=>{
  await open('business/onboarding')
  select('Base currency','USD')
  fireEvent.click(button('Review details'))
  screen.getByText('Ceytrix · USD')
  expect(localStorage.length).toBe(0)
})
it('keeps sidebar destinations named when collapsed',async()=>{
  await open()
  fireEvent.click(button('Collapse sidebar'))
  button('Expand sidebar')
  navigate('Financial Statements')
  expect(location.pathname).toBe('/preview/business/statements')
})
it('closes the mobile drawer after route selection',async()=>{
  await open()
  fireEvent.click(button('Open navigation'))
  fireEvent.click(within(screen.getByRole('dialog')).getByRole('link',{name:'Financial Ratios'}))
  expect(screen.queryByRole('dialog')).toBeNull()
  expect(location.pathname).toContain('/analysis')
})
it('shows the pinned cash source and restores focus after cancellation',async()=>{
  await open()
  const trigger=button('Inspect Closing cash')
  trigger.focus()
  fireEvent.click(trigger)
  const dialog=screen.getByRole('dialog',{name:'Financial evidence'})
  within(dialog).getByText('BS_CASH · 300,000')
  within(dialog).getByText('Balance sheet')
  within(dialog).getByText('R2')
  expect(dialog.contains(document.activeElement)).toBe(true)
  fireEvent(dialog,new Event('cancel',{cancelable:true}))
  expect(document.activeElement).toBe(trigger)
})
it('clears data during loading and after switching mid-refresh',async()=>{
  await open()
  fireEvent.click(button('Preview controls'))
  fireEvent.click(button('Simulate 5-second refresh'))
  screen.getByText(/Loading report/)
  expect(screen.queryByText('1,000,000')).toBeNull()
  select('Business',businesses[2])
  expect(document.body.textContent).not.toContain('240,000')
  screen.getByText('No reporting periods in this workspace.')
})
it('replaces the whole period including comparison and revision',async()=>{
  await open()
  select('Financial period','FY 2024')
  expect(button('Inspect Revenue').textContent).toContain('800,000')
  expect(document.body.textContent).not.toContain('1,000,000')
  expect(document.body.textContent).not.toContain('+25%')
  fireEvent.click(button('Inspect Revenue'))
  within(screen.getByRole('dialog')).getByText('R1')
})
it('shows a local failure and retries only the synthetic fixture',async()=>{
  await open()
  scenario('Error')
  screen.getByRole('alert')
  fireEvent.click(button('Try again'))
  button('Inspect Revenue')
})
it('never shows unapproved cash in the partial balance KPI',async()=>{
  await open()
  scenario('Partial approval')
  screen.getByText('2 of 3 approved')
  expect(button('Inspect Closing cash').textContent).toContain('Unavailable')
  fireEvent.click(button('Inspect Closing cash'))
  within(screen.getByRole('dialog')).getByText('No approved inputs')
})
it('withholds missing cash flow and its derived measures',async()=>{
  await open()
  scenario('Missing financial data')
  expect(button('Inspect Operating cash flow').textContent).toContain('Unavailable')
  expect(document.body.textContent).not.toContain('200,000')
  screen.getByText('Approved cash flow unavailable.')
})
it('keeps read-only and unresolved access safe',async()=>{
  await open()
  controls('Role','Viewer')
  expect(screen.queryByText('Create financial statement')).toBeNull()
  expect(screen.queryByText('Audit History')).toBeNull()
  controls('Role','Unresolved')
  screen.getByRole('alert')
  expect(document.body.textContent).not.toContain('1,000,000')
})
it.each(['Owner','Administrator'])('permits %s to preview review decisions',async role=>{
  await open()
  controls('Role',role)
  scenario('Awaiting review')
  fireEvent.click(button('Review'))
  button('Preview approval')
})
it('analyst can prepare but cannot approve or reopen',async()=>{
  await open()
  controls('Role','Analyst')
  scenario('Draft')
  fireEvent.click(button('Prepare'))
  button('Preview submission')
  fireEvent.click(button('Close'))
  scenario('Awaiting review')
  expect(screen.queryByText('Review')).toBeNull()
  navigate('Financial Periods')
  expect(screen.queryByText('Preview reopen')).toBeNull()
})
it('limits period reopening to owners',async()=>{
  await open('business/periods')
  button('Preview reopen')
  controls('Role','Administrator')
  expect(screen.queryByText('Preview reopen')).toBeNull()
})
it('distinguishes margin points from revenue growth and suppresses absent comparisons',()=>{
  const list=metrics(report('FY 2025','Approved','Owner'))
  expect(list[0].comparison).toBe('+25%')
  expect(list[8].comparison).toBe('+4 percentage points')
  expect(metrics(report('FY 2025','No comparison','Owner')).every(m=>!m.comparison)).toBe(true)
})
it('exposes a compact expansion control and prioritizes revenue and profit',async()=>{
  await open()
  const toggle=button('Show cash and additional metrics')
  expect([...document.querySelectorAll('.tile')].slice(0,2).map(x=>x.getAttribute('aria-label'))).toEqual(['Inspect Revenue','Inspect Net profit'])
  fireEvent.click(toggle)
  expect(toggle.getAttribute('aria-expanded')).toBe('true')
})
it('preserves large values, explicit zero and missing values',()=>{
  render(<><FinancialMetricCard label="Excluded" value={null} notApplicable reason="Exclusion recorded" kind="ratio"/>
    {['9999999999999999.1234','0',null].map(value=>
    <FinancialMetricCard key={String(value)} label="Test" value={value} kind="currency" currency="LKR"/>)}</>)
  for(const v of ['9999999999999999.1234','0','Unavailable','N/A']) screen.getByText(v)
})
it('ties both years across the three statements using exact integer checks',()=>{
  const n=(s:string)=>BigInt(s.replaceAll(',','').replace('−','-'))
  for(const y of years){
    expect(n(y.revenue)-n(y.cost)).toBe(n(y.gross))
    expect(n(y.gross)-n(y.expenses)).toBe(n(y.operating))
    expect(n(y.operating)-n(y.tax)).toBe(n(y.profit))
    expect(n(y.profit)*100n).toBe(n(y.margin)*n(y.revenue))
    expect(n(y.cash)+n(y.receivables)+n(y.inventory)).toBe(n(y.current))
    expect(n(y.current)+n(y.fixed)).toBe(n(y.payable)+n(y.longDebt)+n(y.equity))
    expect(n(y.opening)+n(y.ocf)+n(y.investing)+n(y.financing)).toBe(n(y.cash))
    expect(n(y.ocf)-n(y.capex)).toBe(n(y.free))
    expect(n(y.current)*100n).toBe(n(y.payable)*n(y.ratio.replace('.','')))
    expect((n(y.cash)+n(y.receivables))*100n).toBe(n(y.payable)*n(y.quick.replace('.','')))
  }
  expect(years[0].opening).toBe(years[1].cash)
  const [now,old]=years
  const change=(key:'equity'|'longDebt'|'receivables'|'inventory'|'payable'|'fixed')=>n(now[key])-n(old[key])
  expect(change('equity')).toBe(n(now.profit))
  expect(change('longDebt')).toBe(n(now.financing))
  const depreciation=5000n // Included in FY 2025 operating expenses
  expect(change('fixed')).toBe(n(now.capex)-depreciation)
  expect(n(now.profit)+depreciation-change('receivables')-change('inventory')+change('payable')).toBe(n(now.ocf))
})
it.each(['login','register'])('keeps %s password read-only without form submission or storage',async route=>{
  await open(route)
  const password=screen.getByLabelText('Sample password') as HTMLInputElement
  expect(password.readOnly).toBe(true)
  expect(password.form).toBeNull()
  fireEvent.click(button('Show password'))
  expect(password.type).toBe('text')
  fireEvent.click(button(route==='login'?'Preview sign in':'Preview registration'))
  button('Continue preview')
  expect(localStorage.length).toBe(0)
  expect(sessionStorage.length).toBe(0)
})
it('keeps unknown preview paths outside reporting',async()=>{
  await open('not-a-page')
  screen.getByText('Page not found')
  expect(screen.queryByText('1,000,000')).toBeNull()
})
