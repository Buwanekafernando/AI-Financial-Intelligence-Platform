import { Card, LoadingIndicator } from './ui'

type Metric = {
  label: string
  reason?: string
  comparison?: string
  loading?: boolean
} & ({ value: string | null, notApplicable?: false } | { value: null, notApplicable: true, reason: string })
  & ({ kind: 'currency', currency: string } | { kind: 'percentage' | 'ratio' })

// Values and comparison labels arrive formatted. Never parse money as a JS number.
export function FinancialMetricCard(props: Metric) {
  const { label, value, reason, comparison, loading, kind } = props
  return <Card>
    <dl>
      <dt className="text-muted">{label}</dt>
      <dd className="metric">{loading ? <LoadingIndicator /> : value === null ? (props.notApplicable ? 'N/A' : 'Unavailable') :
        <>{kind === 'currency' && <small>{props.currency} </small>}{value}
          {kind === 'percentage' ? '%' : kind === 'ratio' ? '×' : ''}</>}</dd>
    </dl>
    {!loading && <p className="text-muted text-sm">{value === null ? reason : comparison}</p>}
  </Card>
}
