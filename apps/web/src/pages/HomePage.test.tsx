import { fireEvent, render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import { describe, expect, it } from 'vitest'
import { HomePage } from '@/pages/HomePage'

describe('HomePage', () => {
  it('sends visitors to the comparison flow and labels the example data', () => {
    render(<HomePage />, { wrapper: MemoryRouter })
    expect(screen.getByRole('link', { name: 'Compare my smash' })).toHaveAttribute('href', '/compare')
    expect(screen.getAllByText('Example')).toHaveLength(2)
  })

  it('updates both elbow readings when the swing is scrubbed', () => {
    render(<HomePage />, { wrapper: MemoryRouter })
    expect(screen.getByText('142 degrees')).toBeInTheDocument()
    expect(screen.getByText('165 degrees')).toBeInTheDocument()
    fireEvent.change(screen.getByRole('slider'), { target: { value: '0.27' } })
    expect(screen.getByText('80 degrees')).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Racket-up' })).toHaveAttribute('aria-pressed', 'true')
  })
})
