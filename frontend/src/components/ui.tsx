import { useId, type ComponentProps, type ReactNode } from 'react'
import { LoaderCircle, Inbox, CircleAlert } from 'lucide-react'

export function LoadingIndicator({ label = 'Loading' }: { label?: string }) {
  return <span role="status" className="inline-flex items-center gap-2"><LoaderCircle className="motion-safe:animate-spin" size={18} aria-hidden />{label}</span>
}

export function Button({ variant = 'primary', loading, disabled, children, className = '', ...props }:
  ComponentProps<'button'> & { variant?: 'primary' | 'secondary', loading?: boolean }) {
  return <button type="button" {...props} disabled={disabled || loading} aria-busy={loading}
    className={`button ${variant} ${className}`}>{loading ? <LoadingIndicator /> : children}</button>
}

export function Input({ label, error, id, ...props }: ComponentProps<'input'> & { label: string, error?: string }) {
  const uid = useId()
  return <div className="grid min-w-0 gap-2">
    <label htmlFor={id ?? uid}>{label}</label>
    <input {...props} id={id ?? uid} aria-invalid={!!error} aria-describedby={error ? uid+'-error' : props['aria-describedby']} />
    {error && <span className="text-error" id={uid+'-error'}>{error}</span>}
  </div>
}

export function Card({ className = '', ...props }: ComponentProps<'div'>) {
  return <div {...props} className={`card ${className}`} />
}

export function Badge({ tone, children }: { tone: 'success' | 'warning' | 'error' | 'info', children: ReactNode }) {
  return <span className="badge" data-tone={tone}>{children}</span>
}

export function PageHeader({ title, children }: { title: string, children?: ReactNode }) {
  return <div><h1>{title}</h1><div className="mt-3 text-muted">{children}</div></div>
}

export function EmptyState({ message }: { message: string }) {
  return <div className="state"><Inbox aria-hidden />{message}</div>
}

export function ErrorState({ message, retry }: { message: string, retry?: () => void }) {
  return <div role="alert" className="state text-error"><CircleAlert aria-hidden />{message}
    {retry && <Button variant="secondary" onClick={retry}>Try again</Button>}</div>
}
