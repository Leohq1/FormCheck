import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { ComparePage } from '@/pages/ComparePage'

const pose = {
  video_id: 'x',
  fps: 30,
  frame_count: 1,
  width: 640,
  height: 360,
  frames: [{ frame_index: 0, timestamp_ms: 0, landmarks: [] }],
}

const routes: Record<string, unknown> = {
  'GET /api/reference-videos': {
    references: [
      {
        video_id: 'ref_smash',
        shot_type: 'smash',
        label: 'Club smash (side-on)',
        video_url: '/api/reference-videos/ref_smash/video',
      },
    ],
  },
  'POST /api/upload': { video_id: 'vid_1', status: 'processing' },
  'GET /api/pose/vid_1': { video_id: 'vid_1', status: 'done', pose_data: pose, error: null },
  'GET /api/pose/ref_smash': {
    video_id: 'ref_smash',
    status: 'done',
    pose_data: pose,
    error: null,
  },
  'POST /api/compare': { comparison_id: 'cmp_1', status: 'processing' },
  'GET /api/comparison/cmp_1': {
    comparison_id: 'cmp_1',
    status: 'done',
    user_video_id: 'vid_1',
    reference_video_id: 'ref_smash',
    shot_type: 'smash',
    key_moment: 'contact_point',
    key_moments: [{ name: 'contact_point', user_frame: 0, reference_frame: 0 }],
    frame_mapping: [{ user_frame: 0, reference_frame: 0 }],
    differences: [
      {
        joint_or_segment: 'hitting_elbow',
        metric: 'angle_deg',
        key_moment: 'contact_point',
        user_value: 142,
        reference_value: 165,
        delta: -23,
        semantic_description: 'late elbow extension at contact',
        fault_id: 'late_elbow_extension',
        fault_tags: ['arm_extension'],
        phase: 'estimated_contact',
        severity: 1.5,
      },
    ],
    tips: [
      {
        fault: 'late elbow extension at contact',
        tip_text: 'At contact, your elbow angle measured 142° versus 165°.',
        source_citations: ['Overhead smash contact. KNSU, 2019'],
        grounded: true,
      },
    ],
    error: null,
  },
}

function renderPage() {
  const client = new QueryClient({ defaultOptions: { queries: { retry: false } } })
  return render(
    <QueryClientProvider client={client}>
      <MemoryRouter>
        <ComparePage />
      </MemoryRouter>
    </QueryClientProvider>,
  )
}

describe('ComparePage', () => {
  beforeEach(() => {
    vi.stubGlobal('URL', Object.assign(URL, { createObjectURL: () => 'blob:x', revokeObjectURL: () => {} }))
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: string, init?: RequestInit) => {
        const path = new URL(input).pathname
        const body = routes[`${init?.method ?? 'GET'} ${path}`]
        return new Response(JSON.stringify(body ?? { detail: 'missing' }), {
          status: body ? 200 : 404,
          headers: { 'Content-Type': 'application/json' },
        })
      }),
    )
  })

  afterEach(() => {
    vi.unstubAllGlobals()
  })

  it('uploads, compares and shows both videos with labelled tips', async () => {
    renderPage()
    expect(await screen.findByRole('option', { name: 'Club smash (side-on)' })).toBeInTheDocument()

    const input = document.querySelector('input[type="file"]') as HTMLInputElement
    await userEvent.upload(input, new File(['abc'], 'swing.mp4', { type: 'video/mp4' }))
    await userEvent.click(screen.getByRole('button', { name: 'Compare my swing' }))

    expect(await screen.findByText('Coaching tips')).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'late elbow extension at contact' })).toBeInTheDocument()
    // Fault status is a text label, not colour alone.
    expect(screen.getByText(/Needs work/)).toBeInTheDocument()
    expect(screen.getByText(/Source: Overhead smash contact/)).toBeInTheDocument()
    expect(screen.getByLabelText('Your swing video with skeleton overlay')).toBeInTheDocument()
    expect(
      screen.getByLabelText('Club smash (side-on) video with skeleton overlay'),
    ).toHaveAttribute('src', 'http://localhost:8001/api/reference-videos/ref_smash/video')
    expect(screen.getAllByRole('button', { name: 'Contact' })).toHaveLength(2)
  })

  it('explains when no reference exists for the shot', async () => {
    routes['GET /api/reference-videos'] = { references: [] }
    renderPage()
    await waitFor(() =>
      expect(screen.getByText(/No smash reference has been pre-processed yet/)).toBeInTheDocument(),
    )
  })
})
