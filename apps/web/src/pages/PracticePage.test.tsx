import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, within } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { PracticeResponse } from '@/compare/types'
import { PracticePage } from '@/pages/PracticePage'
import { session } from '@/test/practiceSession'
import { STORAGE_KEY, browserStore } from '@/practice/sessionStore'

const empty: PracticeResponse = { kind: 'session', message: null, urgent: null, session: null }

function setup(reply: Partial<PracticeResponse> = { session }) {
  const fetchMock = vi.fn(async (_url: string, _init?: RequestInit) =>
    new Response(JSON.stringify({ ...empty, ...reply })),
  )
  vi.stubGlobal('fetch', fetchMock)
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter>
        <PracticePage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return fetchMock
}

const mine = () => within(screen.getByRole('region', { name: 'My sessions' }))

async function build(text: string) {
  await userEvent.type(screen.getByRole('textbox', { name: /want to practise/ }), `${text}{Enter}`)
}

describe('PracticePage', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
    vi.restoreAllMocks()
    localStorage.clear()
  })

  it('sends only the options that were chosen and shows the session', async () => {
    const fetchMock = setup()
    await userEvent.click(screen.getByRole('button', { name: '30' }))
    await userEvent.click(screen.getByRole('button', { name: 'Beginner' }))
    await userEvent.click(screen.getByRole('button', { name: 'Beginner' }))
    await build('clears')
    const result = within(await screen.findByRole('region', { name: 'Clear practice' }))
    expect(JSON.parse(String(fetchMock.mock.calls[0][1]?.body))).toEqual({
      request: 'clears',
      minutes: 30,
    })
    expect(result.getByText('Clears-only rally step')).toBeInTheDocument()
    expect(result.getByText('Aim deep.')).toBeInTheDocument()
    expect(result.getByText('30–40')).toBeInTheDocument()
    expect(result.getByText('Bring:').parentElement).toHaveTextContent('Bring: marker')
    expect(screen.getByRole('heading', { name: 'Clear practice' })).toHaveFocus()
  })

  it('saves, renames, reopens and deletes a session', async () => {
    setup()
    expect(await screen.findByText(/Nothing saved yet/)).toBeInTheDocument()
    await build('clears')
    await userEvent.click(await screen.findByRole('button', { name: 'Save' }))
    await userEvent.click(await mine().findByRole('button', { name: 'Rename Clear practice' }))
    const name = screen.getByRole('textbox', { name: 'Session name' })
    await userEvent.clear(name)
    await userEvent.type(name, 'Tuesday club{Enter}')
    await userEvent.click(await mine().findByRole('button', { name: 'Tuesday club' }))
    expect(screen.getByRole('heading', { name: 'Tuesday club' })).toBeInTheDocument()
    expect((await browserStore.list())[0].name).toBe('Tuesday club')

    await userEvent.click(screen.getByRole('button', { name: 'Delete Tuesday club' }))
    expect(await browserStore.list()).toHaveLength(1)
    await userEvent.click(mine().getByRole('button', { name: 'Delete' }))
    expect(await screen.findByText(/Nothing saved yet/)).toBeInTheDocument()
    expect(await browserStore.list()).toEqual([])
  })

  it('shows when to get help instead of a session', async () => {
    setup({ kind: 'injury', message: 'See a doctor.', urgent: 'Get urgent help if…' })
    await build('my knee hurts')
    expect(await screen.findByText('See a doctor.')).toBeInTheDocument()
    expect(screen.getByText('Get urgent help if…')).toBeInTheDocument()
    expect(screen.queryByRole('button', { name: 'Save' })).not.toBeInTheDocument()
  })

  it('never overwrites saved data it cannot read', async () => {
    localStorage.setItem(STORAGE_KEY, '{"version":99,"sessions":[1]}')
    setup()
    expect(await screen.findByRole('alert')).toHaveTextContent('couldn’t be read')
    await build('clears')
    await userEvent.click(await screen.findByRole('button', { name: 'Save' }))
    expect(await screen.findAllByRole('alert')).toHaveLength(2)
    expect(localStorage.getItem(STORAGE_KEY)).toBe('{"version":99,"sessions":[1]}')
  })

  it('says so when the browser is full', async () => {
    setup()
    await build('clears')
    vi.spyOn(Storage.prototype, 'setItem').mockImplementation(() => {
      throw new Error('full')
    })
    await userEvent.click(await screen.findByRole('button', { name: 'Save' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('no room')
  })
})
