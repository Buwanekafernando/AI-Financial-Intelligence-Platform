import { afterEach, expect, it } from 'vitest'
import { cleanup, fireEvent, render, screen } from '@testing-library/react'
import { App } from '../app/App'

afterEach(() => {
  cleanup()
  history.replaceState({}, '', '/')
  localStorage.clear()
})

it.each(['Business','Personal','Features','About','Privacy','Security'])('opens %s directly with landmarks and metadata', label => {
  history.replaceState({}, '', '/' + label.toLowerCase())
  render(<App />)
  expect(document.title).toContain(label)
  expect(document.head.querySelector('meta[name="description"]')?.getAttribute('content')).toBeTruthy()
  screen.getByRole('heading', { level: 1 })
  screen.getByRole('navigation', { name: 'Main' })
  expect(screen.getByRole('link', { name: 'Skip to content' }).getAttribute('href')).toBe('#content')
})

it('closes the mobile disclosure on Escape and on route selection', async () => {
  render(<App />)
  const menu = screen.getByRole('button', { name: 'Menu' })
  fireEvent.click(menu)
  expect(menu.getAttribute('aria-expanded')).toBe('true')
  fireEvent.keyDown(menu, { key: 'Escape' })
  expect(document.activeElement).toBe(menu)
  fireEvent.click(menu)
  fireEvent.click(screen.getByRole('link', { name: 'Personal' }))
  expect(menu.getAttribute('aria-expanded')).toBe('false')
  await screen.findByText(/Planned for a future release/)
  expect(document.activeElement).toBe(screen.getByRole('main'))
  expect(screen.queryByRole('form')).toBeNull()
})

it('retains appearance across routes and labels AI plans', () => {
  render(<App />)
  fireEvent.click(screen.getByRole('button', { name: 'Dark' }))
  fireEvent.click(screen.getByRole('link', { name: 'Features' }))
  screen.getByText('Planned · AI executive insights')
  screen.getByText('Built into the backend')
  expect(document.documentElement.dataset.theme).toBe('dark')
})

it('switches fictional measures without exposing preview navigation or records', () => {
  render(<App />)
  screen.getByText('Fictional example')
  screen.getByText('LKR 600,000')
  fireEvent.click(screen.getByRole('button', { name: 'Net profit' }))
  screen.getByText('LKR 120,000')
  expect(document.querySelector('a[href*="preview"]')).toBeNull()
  expect(document.body.textContent).not.toContain('Example Trading Company')
})

it('returns from an unknown nested path to the public site', () => {
  history.replaceState({}, '', '/business/missing')
  render(<App />)
  fireEvent.click(screen.getByRole('link', { name: 'Return home' }))
  screen.getByText('Fictional example')
})
