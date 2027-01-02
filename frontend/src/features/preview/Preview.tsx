import { useState } from 'react'
import { Link } from 'react-router'
import { CheckCircle2, Clock3, FilePenLine, CircleAlert } from 'lucide-react'
import { Badge, Button, Card, EmptyState, ErrorState, Input, LoadingIndicator, PageHeader } from '../../components/ui'
import { FinancialMetricCard } from '../../components/FinancialMetricCard'

const profits = [
  ['Revenue', '1,000,000'], ['Gross profit', '600,000'],
  ['Operating profit', '350,000'], ['Net profit', '240,000'],
]

export default function Preview() {
  const [name, setName] = useState('')
  const [saved, setSaved] = useState(false)
  return <>
    <section className="hero">
      <div>
        <p className="eyebrow">Fintrix / Design preview</p>
        <PageHeader title="Financial clarity. Intelligent decisions.">
          Component examples with synthetic data only.
          <p className="mt-3"><Link to="/preview">Explore application layouts →</Link></p>
        </PageHeader>
      </div>
      <svg viewBox="0 0 400 220" aria-hidden="true" fill="none">
        {Array.from({ length: 22 }, (_, i) =>
          <path key={i} d={`M0 ${170+i*2} L${125+i*3} ${45+i*5} L${236+i*2} ${125+i*3} L400 ${-40+i*6}`}
            stroke={i === 13 ? 'var(--gold)' : 'currentColor'} strokeWidth={i === 13 ? 4 : 1.4} />)}
      </svg>
    </section>
    <section>
      <h2>Financial metrics</h2>
      <div className="gallery grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {profits.map(([label, value]) => <FinancialMetricCard key={label} label={label} value={value} kind="currency" currency="LKR" />)}
        <FinancialMetricCard label="Net profit margin" kind="percentage" value="24" comparison="+4 percentage points vs. FY 2024" />
        <FinancialMetricCard label="Current ratio" kind="ratio" value="2.60" />
        <FinancialMetricCard label="Net cash movement" kind="currency" currency="LKR" value="−15,000" />
        <FinancialMetricCard label="Return on assets" kind="percentage" value={null} reason="Missing opening balance" />
      </div>
    </section>
    <section className="grid gap-6 md:grid-cols-2">
      <Card>
        <h2>Form controls</h2>
        <Input label="Example report name" placeholder="Quarterly review" value={name}
          onChange={e => { setName(e.target.value); setSaved(false) }} />
        <div className="mt-4 flex flex-wrap gap-3">
          <Button onClick={() => setSaved(true)}>Preview name</Button>
          <Button variant="secondary" onClick={() => { setName(''); setSaved(false) }}>Reset</Button>
          <Button disabled>Submit</Button>
        </div>
        {saved && <p role="status" className="mt-4">{name.trim() || 'Quarterly review'}</p>}
      </Card>
      <Card>
        <h2>Statement status</h2>
        <div className="flex flex-wrap gap-3">
          <Badge tone="info"><FilePenLine />Draft</Badge>
          <Badge tone="warning"><Clock3 />Submitted</Badge>
          <Badge tone="success"><CheckCircle2 />Approved</Badge>
          <Badge tone="error"><CircleAlert />Rejected</Badge>
        </div>
        <p className="mt-6 text-muted">Example account code</p>
        <code>IS_REVENUE</code>
      </Card>
    </section>
    <section>
      <h2>Feedback states</h2>
      <div className="grid gap-4 md:grid-cols-3">
        <Card className="state"><LoadingIndicator label="Loading example" /></Card>
        <Card><EmptyState message="No statements yet" /></Card>
        <Card><ErrorState message="Example request failed" /></Card>
      </div>
    </section>
  </>
}
