import { afterEach, expect, it, vi } from 'vitest'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { App } from '../app/App'
import darkLogo from '@brand/fintrix-dark.svg'
import lightLogo from '@brand/fintrix-light.svg'
import { FinancialMetricCard } from '../components/FinancialMetricCard'
import { Button, EmptyState, ErrorState } from '../components/ui'

afterEach(() => {
  cleanup()
  localStorage.clear()
  history.replaceState({}, '', '/')
})

it('renders the branded foundation', () => {
  render(<App />)
  screen.getByRole('heading', { name: 'Financial clarity. Intelligent decisions.' })
  screen.getByRole('img', { name: 'Fintrix by Ceytrix' })
})

it('changes theme and wordmark together', () => {
  render(<App />)
  const logo = screen.getByRole('img', { name: 'Fintrix' })
  fireEvent.click(screen.getByRole('button', { name: 'Dark' }))
  expect(document.documentElement.dataset.theme).toBe('dark')
  expect(logo.getAttribute('src')).toBe(darkLogo)
  fireEvent.click(screen.getByRole('button', { name: 'Light' }))
  expect(logo.getAttribute('src')).toBe(lightLogo)
})

it('restores the saved preference and supports returning to system', () => {
  localStorage.setItem('fintrix.theme', 'dark')
  render(<App />)
  expect(document.documentElement.dataset.theme).toBe('dark')
  fireEvent.click(screen.getByRole('button', { name: 'System' }))
  expect(localStorage.getItem('fintrix.theme')).toBe('system')
})

it('calls the action only when enabled and idle', () => {
  const run = vi.fn()
  const view = render(<Button onClick={run}>Test</Button>)
  const click = () => fireEvent.click(screen.getByRole('button'))
  click()
  expect(run).toHaveBeenCalledTimes(1)
  view.rerender(<Button disabled onClick={run}>Test</Button>)
  click()
  view.rerender(<Button loading onClick={run}>Test</Button>)
  click()
  expect(run).toHaveBeenCalledTimes(1)
})

it('keeps the exact negative monetary string', () => {
  render(<FinancialMetricCard label="Cash" kind="currency" currency="LKR" value="-9999999999999999.1234" />)
  screen.getByText('LKR')
  screen.getByText('-9999999999999999.1234')
})

it('distinguishes zero from unavailable', () => {
  render(<><FinancialMetricCard label="Profit" kind="percentage" value="0" />
    <FinancialMetricCard label="Liquidity" kind="ratio" value={null} reason="Missing balance" /></>)
  screen.getByText('0%')
  screen.getByText('Unavailable')
  screen.getByText('Missing balance')
})

it('renders a ratio with its supplied comparison', () => {
  render(<FinancialMetricCard label="Ratio" kind="ratio" value="2.60" comparison="Unchanged" />)
  screen.getByText('2.60×')
  screen.getByText('Unchanged')
})

it('distinguishes an empty result from a failure', () => {
  render(<><EmptyState message="Nothing here" /><ErrorState message="Failed" /></>)
  screen.getByText('Nothing here')
  expect(screen.getByRole('alert').textContent).toContain('Failed')
})

it('handles unknown routes', () => {
  history.replaceState({}, '', '/missing')
  render(<App />)
  screen.getByRole('heading', { name: 'Page not found' })
})

it('loads the development-only preview', async () => {
  history.replaceState({}, '', '/design-preview')
  render(<App />)
  await screen.findByText('Financial metrics', {}, { timeout: 5000 })
  screen.getByText('1,000,000')
  screen.getByText(/synthetic data only/)
})
