import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter, Route, Routes } from 'react-router-dom'
import { afterEach, describe, expect, it, vi } from 'vitest'
import type { AskResponse } from '@/compare/types'
import { AskPage } from '@/pages/AskPage'
import { PracticePage } from '@/pages/PracticePage'
import { session } from '@/test/practiceSession'

const empty: AskResponse = {
  kind: 'answer',
  message: null,
  urgent: null,
  note: null,
  passages: [],
  suggestion: null,
}
const passage = {
  source_id: 'a',
  title: 'Clears that lack force',
  text: 'Hit it flat.\n\nThen step in.',
  source: 'A. Coach, 1993, p. 4',
  evidence_type: 'teaching material',
  license: 'CC BY 4.0',
  url: 'https://example.test/a',
}

function setup(reply: Partial<AskResponse> | { detail: string }, status = 200) {
  const fetchMock = vi.fn(async (_url: string, _init?: RequestInit) =>
    new Response(JSON.stringify('detail' in reply ? reply : { ...empty, ...reply }), { status }),
  )
  vi.stubGlobal('fetch', fetchMock)
  render(
    <QueryClientProvider client={new QueryClient()}>
      <MemoryRouter initialEntries={['/ask']}>
        <Routes>
          <Route path="ask" element={<AskPage />} />
          <Route path="practice" element={<PracticePage />} />
        </Routes>
      </MemoryRouter>
    </QueryClientProvider>,
  )
  return fetchMock
}

async function ask(text: string) {
  await userEvent.type(screen.getByRole('textbox', { name: 'Your question' }), `${text}{Enter}`)
}

describe('AskPage', () => {
  afterEach(() => {
    vi.unstubAllGlobals()
    localStorage.clear()
  })

  it('shows passages with their source and any disagreement', async () => {
    const fetchMock = setup({ passages: [passage], note: 'Sources disagree here.' })
    await ask('Why is my clear short?')
    expect(await screen.findByRole('heading', { name: passage.title })).toBeInTheDocument()
    expect(screen.getByText(/Summarised from A. Coach, 1993/)).toBeInTheDocument()
    expect(screen.getByRole('link', { name: 'Open source' })).toHaveAttribute('href', passage.url)
    expect(screen.getByText('Sources disagree here.')).toBeInTheDocument()
    expect(JSON.parse(String(fetchMock.mock.calls[0][1]?.body))).toEqual({
      question: 'Why is my clear short?',
    })
  })

  it('answers directly, folds the sources away and offers related questions', async () => {
    const fetchMock = setup({
      answer: 'Watch the shuttle onto the strings.',
      steps: ['Balance before you swing.'],
      written_by: 'prepared',
      passages: [passage],
      related: ['why do I keep missing the shuttle'],
    })
    await ask('Why do I hit the frame?')
    expect(await screen.findByText('Watch the shuttle onto the strings.')).toBeVisible()
    expect(screen.getByText('Balance before you swing.')).toBeVisible()
    expect(screen.queryByText(/Written by AI/)).not.toBeInTheDocument()
    expect(screen.getByText(passage.title)).not.toBeVisible()
    await userEvent.click(screen.getByText('1 source'))
    expect(screen.getByText(passage.title)).toBeVisible()
    await userEvent.click(screen.getByRole('button', { name: 'Why do I keep missing the shuttle?' }))
    expect(fetchMock).toHaveBeenCalledTimes(2)
  })

  it('says when AI wrote the answer and where questions go', async () => {
    setup({ answer: 'Slow the racket.', written_by: 'ai', passages: [passage] })
    await ask('How slow is a drop?')
    expect(await screen.findByText(/Written by AI/)).toBeInTheDocument()
    expect(screen.getByText(/may be sent to an external AI provider/)).toBeInTheDocument()
  })

  it('shows when to get help for an injury', async () => {
    setup({ kind: 'injury', message: 'See a doctor.', urgent: 'Get urgent help if…' })
    await ask('my knee hurts')
    expect(await screen.findByText('See a doctor.')).toBeInTheDocument()
    expect(screen.getByText('Get urgent help if…')).toBeInTheDocument()
  })

  it('asks an example question in one click', async () => {
    const fetchMock = setup({ kind: 'no_answer', message: 'No good source.' })
    await userEvent.click(screen.getByRole('button', { name: 'What is a split step?' }))
    expect(await screen.findByText('No good source.')).toBeInTheDocument()
    expect(fetchMock).toHaveBeenCalledOnce()
  })

  it('offers a practice session to save or open', async () => {
    setup({ answer: 'Hit it higher.', session })
    await ask('Why are my clears short?')
    const card = await screen.findByRole('region', { name: 'Suggested practice session' })
    expect(card).toHaveTextContent('Clears-only rally')
    expect(card).not.toHaveTextContent('Cool-down')
    await userEvent.click(screen.getByRole('button', { name: 'Save' }))
    expect(await screen.findByRole('button', { name: 'Saved' })).toBeDisabled()
    await userEvent.click(screen.getByRole('link', { name: 'View session' }))
    expect(screen.getByRole('heading', { name: 'Clear practice' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Rename Clear practice' })).toBeInTheDocument()
  })

  it('shows no session card when there is none', async () => {
    setup({ answer: 'It is in.', session: null })
    await ask('Is the line in?')
    await screen.findByText('It is in.')
    expect(screen.queryByText('Practise this')).not.toBeInTheDocument()
  })

  it('shows the service error', async () => {
    setup({ detail: 'Keep the question under 300 characters.' }, 400)
    await ask('x')
    expect(await screen.findByRole('alert')).toHaveTextContent('under 300 characters')
  })
})
