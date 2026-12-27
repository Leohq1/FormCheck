import { QueryClient, QueryClientProvider } from '@tanstack/react-query'
import { act, fireEvent, render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { MemoryRouter } from 'react-router-dom'
import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest'
import { ComparePage } from '@/pages/ComparePage'

// The drawing has its own tests; here it only has to get the right clip.
vi.mock('@/compare/Swing3D', () => ({
  Swing3D: ({ figure, videoUrl, pose }: { figure: { video_id: string }; videoUrl: string; pose: { fps: number } }) => (
    <div data-testid="figure">{`${figure.video_id} ${videoUrl} ${pose.fps}`}</div>
  ),
}))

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
        joint_or_segment: 'right_elbow',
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
    checks: [
      {
        fault_id: 'late_elbow_extension',
        label: 'Elbow extension at contact',
        key_moment: 'contact_point',
        status: 'fault',
        reason: null,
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
    expect(await screen.findByRole('radio', { name: 'Club smash (side-on)' })).toBeInTheDocument()

    const input = document.querySelector('input[type="file"]') as HTMLInputElement
    await userEvent.upload(input, new File(['abc'], 'swing.mp4', { type: 'video/mp4' }))
    await userEvent.click(screen.getByRole('button', { name: 'Compare my swing' }))

    expect(await screen.findByText('Coaching tips')).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'late elbow extension at contact' })).toBeInTheDocument()
    // Fault status is a text label, not colour alone.
    expect(screen.getByText('Needs work · Contact')).toBeInTheDocument()
    expect(screen.getByText(/Source: Overhead smash contact/)).toBeInTheDocument()
    expect(screen.getByLabelText('Your swing video with skeleton overlay')).toBeInTheDocument()
    expect(
      screen.getByLabelText('Club smash (side-on) video with skeleton overlay'),
    ).toHaveAttribute('src', 'http://localhost:8001/api/reference-videos/ref_smash/video')
    expect(screen.getAllByRole('button', { name: 'Contact' })).toHaveLength(2)

    // Asking opens in place, so the comparison stays on screen.
    await userEvent.click(screen.getByRole('button', { name: 'Ask about this' }))
    expect(screen.getByRole('textbox', { name: 'Your question' })).toHaveValue(
      'How do I straighten my elbow at contact on a smash?',
    )
    expect(screen.getByText('Coaching tips')).toBeInTheDocument()
  })

  it.each([
    [['ok', 'ok'], 'No major differences found.'],
    [['ok', 'not_assessed'], 'No major differences in 1 of 2 checks.'],
    [['not_assessed', 'not_assessed'], 'We couldn’t assess this swing.'],
  ])('with no tips and checks %j says "%s"', async (statuses, message) => {
    const result = routes['GET /api/comparison/cmp_1'] as object
    vi.stubGlobal('fetch', vi.fn(async (input: string, init?: RequestInit) => {
      const key = `${init?.method ?? 'GET'} ${new URL(input).pathname}`
      const checks = statuses.map((status, index) => ({
        fault_id: `check_${index}`,
        label: `Check ${index}`,
        key_moment: 'contact_point',
        status,
        reason: status === 'ok' ? null : 'Tracking dropped out around this moment.',
      }))
      const body = key.endsWith('cmp_1') ? { ...result, differences: [], tips: [], checks } : routes[key]
      return new Response(JSON.stringify(body), { status: 200 })
    }))
    renderPage()
    await screen.findByRole('radio', { name: 'Club smash (side-on)' })
    const input = document.querySelector('input[type="file"]') as HTMLInputElement
    await userEvent.upload(input, new File(['abc'], 'swing.mp4', { type: 'video/mp4' }))
    await userEvent.click(screen.getByRole('button', { name: 'Compare my swing' }))
    expect(await screen.findByRole('heading', { name: message })).toBeInTheDocument()
    expect(screen.queryAllByText('Not assessed')).toHaveLength(
      statuses.filter((status) => status === 'not_assessed').length,
    )
  })

  it('compares against the player the user picks', async () => {
    const player = (video_id: string, label: string) => ({
      video_id, label, shot_type: 'smash', video_url: `/api/reference-videos/${video_id}/video`,
    })
    const sent: string[] = []
    vi.stubGlobal('fetch', vi.fn(async (input: string, init?: RequestInit) => {
      const key = `${init?.method ?? 'GET'} ${new URL(input).pathname}`
      if (key === 'POST /api/compare') sent.push(JSON.parse(init?.body as string).reference_video_id)
      const body = key.endsWith('/reference-videos')
        ? { references: [player('ref_a', 'Player A'), player('ref_b', 'Player B')] }
        : key.includes('/pose/ref_') ? routes['GET /api/pose/ref_smash'] : routes[key]
      return new Response(JSON.stringify(body), { status: 200 })
    }))
    renderPage()
    expect(await screen.findByRole('heading', { name: 'Whose smash do you like more?' })).toBeInTheDocument()
    expect(screen.getByRole('radio', { name: 'Player A' })).toBeChecked()
    await userEvent.click(screen.getByRole('radio', { name: 'Player B' }))
    const input = document.querySelector('input[type="file"]') as HTMLInputElement
    await userEvent.upload(input, new File(['abc'], 'swing.mp4', { type: 'video/mp4' }))
    await userEvent.click(screen.getByRole('button', { name: 'Compare my swing' }))
    expect(await screen.findByLabelText('Player B video with skeleton overlay')).toBeInTheDocument()
    expect(sent).toEqual(['ref_b'])
  })

  it('marks a player whose clip is for private use only', async () => {
    const reference = {
      video_id: 'ref_smash', shot_type: 'smash', label: 'Player A',
      video_url: '/api/reference-videos/ref_smash/video',
    }
    routes['GET /api/reference-videos'] = {
      references: [
        { ...reference, private_use: true },
        { ...reference, video_id: 'ref_b', label: 'Player B' },
      ],
    }
    renderPage()
    expect(await screen.findByRole('radio', { name: 'Player A Private use' })).toBeInTheDocument()
    expect(screen.getByRole('radio', { name: 'Player B' })).toBeInTheDocument()
  })

  it('explains when no reference exists for the shot', async () => {
    routes['GET /api/reference-videos'] = { references: [] }
    renderPage()
    await waitFor(() =>
      expect(screen.getByText(/There’s no smash player to compare with yet/)).toBeInTheDocument(),
    )
  })
})

describe('ComparePage with the 3D view', () => {
  const reference = {
    video_id: 'ref_smash',
    shot_type: 'smash',
    label: 'Player A',
    video_url: '/api/reference-videos/ref_smash/video',
  }
  const COMPARE = 'Compare my swing'
  const SEE_3D = 'See my swing in 3D'
  const MAKING = 'Making your 3D view…'
  const FAILED = 'We couldn’t make a 3D view for this clip.'
  const NO_SWING = 'We couldn’t find a clear overhead swing in this clip, so there’s no 3D view.'
  const slow = { timeout: 3000 }
  const INTRO =
    'Pick a player, then upload one side-on clip. We line the two swings up and point out the biggest differences.'

  type Reply = { status?: number; body?: unknown } | 'network error'
  let api: Record<string, (body?: string) => Reply>
  let calls: string[]
  let uploads: number
  let liveUrls: Set<string>

  const ok = (body: unknown): Reply => ({ body })
  const view = (id: string, status: string, extra: object = {}) =>
    ok({ video_id: id, status, reason: null, pose_3d: null, error: null, ...extra })
  const done = (id: string) =>
    view(id, 'done', {
      pose_3d: {
        video_id: id,
        racket_side: 'right',
        contact_frame: 0,
        joint_ids: [],
        key_moments: {},
        frames: [{ frame_index: 0, timestamp_ms: 0, joints: [] }],
      },
    })
  const count = (key: string) => calls.filter((call) => call === key).length

  beforeEach(() => {
    calls = []
    uploads = 0
    liveUrls = new Set()
    let urls = 0
    vi.spyOn(URL, 'createObjectURL').mockImplementation(() => {
      const url = `blob:clip-${(urls += 1)}`
      liveUrls.add(url)
      return url
    })
    vi.spyOn(URL, 'revokeObjectURL').mockImplementation((url) => {
      // Nothing on the page may still be using it.
      expect(document.body.innerHTML).not.toContain(url)
      liveUrls.delete(url)
    })
    api = {
      'GET /api/health': () => ok({ status: 'ok', pose_3d: true }),
      'GET /api/reference-videos': () => ok({ references: [reference] }),
      'POST /api/upload': () => ok({ video_id: `vid_${(uploads += 1)}`, status: 'processing' }),
      'POST /api/compare': () => ok({ comparison_id: 'cmp_1', status: 'processing' }),
      'GET /api/comparison/cmp_1': () => ok(routes['GET /api/comparison/cmp_1']),
      'GET /api/pose/ref_smash': () => ok(routes['GET /api/pose/ref_smash']),
      'GET /api/pose/vid_1': () => ok(routes['GET /api/pose/vid_1']),
      'GET /api/pose/vid_2': () => ok(routes['GET /api/pose/vid_1']),
      'GET /api/pose3d/vid_1': () => done('vid_1'),
      'GET /api/pose3d/vid_2': () => done('vid_2'),
    }
    vi.stubGlobal(
      'fetch',
      vi.fn(async (input: string, init?: RequestInit) => {
        const key = `${init?.method ?? 'GET'} ${input.replace('http://localhost:8001', '')}`
        calls.push(key)
        const reply = api[key]?.() ?? { status: 404, body: { detail: 'Unknown video_id.' } }
        if (reply === 'network error') throw new TypeError('Failed to fetch')
        return new Response(JSON.stringify(reply.body), { status: reply.status ?? 200 })
      }),
    )
  })

  afterEach(() => {
    vi.useRealTimers()
    vi.restoreAllMocks()
    vi.unstubAllGlobals()
  })

  const button = (name: string) => screen.getByRole('button', { name })
  const chooseClip = async (name = 'swing.mp4') => {
    const input = document.querySelector('input[type="file"]') as HTMLInputElement
    await userEvent.upload(input, new File(['abc'], name, { type: 'video/mp4' }))
  }
  /** Open the page, choose a clip and press a button. */
  const go = async (name: string) => {
    const page = renderPage()
    await screen.findByRole('button', { name })
    await chooseClip()
    await userEvent.click(button(name))
    return page
  }
  const card = () => screen.queryByRole('heading', { name: 'Your swing in 3D' })

  it.each<[string, () => Reply]>([
    ['is off', () => ok({ status: 'ok', pose_3d: false })],
    ['is missing from health', () => ok({ status: 'ok' })],
    ['cannot be read because health fails', () => ({ status: 500, body: {} })],
    ['cannot be read because health is unreachable', () => 'network error'],
  ])('is the same page as before when 3D %s', async (_, health) => {
    api['GET /api/health'] = health
    const { container, unmount } = renderPage()
    await screen.findByRole('radio', { name: 'Player A' })
    await waitFor(() => expect(count('GET /api/health')).toBe(1))
    expect(screen.getAllByRole('button').map((item) => item.textContent)).toEqual([COMPARE])
    await chooseClip()
    await userEvent.click(button(COMPARE))
    await screen.findByText('Coaching tips')
    expect(screen.getAllByRole('heading').map((item) => item.textContent)).toEqual([
      'Compare your swing',
      'Your reference',
      'Side by side',
      'What we checked',
      'Coaching tips',
      'late elbow extension at contact',
    ])
    expect(container.textContent).not.toMatch(/3D/)
    expect(screen.getByText(INTRO)).toBeInTheDocument()
    expect(calls.some((call) => call.includes('pose3d'))).toBe(false)
    unmount()

    api['GET /api/reference-videos'] = () => ok({ references: [] })
    const empty = renderPage()
    await screen.findByText(/There’s no smash player to compare with yet/)
    expect(screen.getByText(INTRO)).toBeInTheDocument()
    expect(empty.container.querySelector('.desk-note')).toHaveTextContent(
      'There’s no smash player to compare with yet. The setup guide in services/compare/README.md shows how to add the pro clips or your own.',
    )
    expect(screen.getAllByRole('button').map((item) => item.textContent)).toEqual([COMPARE])
    await userEvent.click(button(COMPARE))
    expect(screen.getByRole('alert')).toHaveTextContent('No smash reference is available.')
  })

  it('shows a failed comparison as before when 3D is off', async () => {
    api['GET /api/health'] = () => ok({ pose_3d: false })
    api['POST /api/compare'] = () => ({ status: 400, body: { detail: 'Comparison refused.' } })
    await go(COMPARE)
    expect(await screen.findByRole('alert')).toHaveTextContent('Comparison refused.')
    expect(screen.queryByText('Side by side')).not.toBeInTheDocument()
    expect(card()).not.toBeInTheDocument()
  })

  it('shows the comparison while 3D is still being made, then the figure', async () => {
    let ready = false
    api['GET /api/pose3d/vid_1'] = () => (ready ? done('vid_1') : view('vid_1', 'processing'))
    await go(COMPARE)
    expect(await screen.findByText('Coaching tips')).toBeInTheDocument()
    const status = screen.getByText(MAKING)
    expect(status).toHaveAttribute('role', 'status')
    expect(screen.getByText(/about half a minute/)).toBeInTheDocument()
    expect(screen.getAllByRole('heading', { level: 2 }).map((item) => item.textContent)).toEqual([
      'Your reference',
      'Side by side',
      'What we checked',
      'Your swing in 3D',
      'Coaching tips',
    ])

    ready = true
    expect(await screen.findByTestId('figure', {}, slow)).toHaveTextContent('vid_1 blob:clip-1 30')
    // The same element changes, which is what makes screen readers announce it.
    expect(status).toHaveTextContent('Your 3D view is ready.')
    expect(screen.queryByText(/about half a minute/)).not.toBeInTheDocument()
  })

  describe('when the figure arrives', () => {
    const scrollBy = vi.fn()
    const scrollIntoView = vi.fn()
    /** Where the title of the 3D card and the top of the tips are, before and after. */
    let at = { title: 0, tips: 0 }
    let shown = false

    beforeEach(() => {
      scrollBy.mockReset()
      scrollIntoView.mockReset()
      shown = false
      vi.stubGlobal('scrollBy', scrollBy)
      vi.stubGlobal('innerHeight', 800)
      Object.defineProperty(document.documentElement, 'scrollHeight', {
        value: 5000,
        configurable: true,
      })
      Element.prototype.scrollIntoView = scrollIntoView
      vi.spyOn(Element.prototype, 'getBoundingClientRect').mockImplementation(function (
        this: Element,
      ) {
        const grown = document.querySelector('[data-testid="figure"]') ? 1000 : 0
        const top = this.classList.contains('desk-advice') ? at.tips + grown : at.title
        return { top, bottom: top + 20 } as DOMRect
      })
      api['GET /api/pose3d/vid_1'] = () => (shown ? done('vid_1') : view('vid_1', 'processing'))
    })

    afterEach(() => {
      Reflect.deleteProperty(Element.prototype, 'scrollIntoView')
      Reflect.deleteProperty(document.documentElement, 'scrollHeight')
    })

    const arrive = async (name: string, places: typeof at) => {
      at = places
      await go(name)
      await screen.findByText(MAKING)
      scrollIntoView.mockClear()
      shown = true
      await screen.findByTestId('figure', {}, slow)
    }

    it('brings a card the player is waiting at to the top', async () => {
      await arrive(SEE_3D, { title: 400, tips: 0 })
      expect(scrollIntoView).toHaveBeenCalledExactlyOnceWith({ block: 'start', behavior: 'smooth' })
      expect(scrollIntoView.mock.contexts[0]).toHaveClass('desk-view3d')
      // Keyboard focus stays where the player left it.
      expect(button(SEE_3D)).toHaveFocus()
    })

    it('leaves the page alone when the player has scrolled away from the card', async () => {
      await arrive(SEE_3D, { title: 900, tips: 0 })
      expect(scrollIntoView).not.toHaveBeenCalled()
      expect(scrollBy).not.toHaveBeenCalled()
    })

    it('keeps the tips in place for someone reading them', async () => {
      await arrive(COMPARE, { title: -300, tips: -150 })
      expect(scrollBy).toHaveBeenCalledExactlyOnceWith({ top: 1000, behavior: 'instant' })
      expect(scrollIntoView).not.toHaveBeenCalled()
      await waitFor(() => expect(document.documentElement.style.overflowAnchor).toBeFalsy())
    })

    it('keeps the tips in place when they start low on the screen', async () => {
      await arrive(COMPARE, { title: 300, tips: 500 })
      expect(scrollBy).toHaveBeenCalledExactlyOnceWith({ top: 1000, behavior: 'instant' })
    })

    it('lets the card grow downwards for someone still above the tips', async () => {
      await arrive(COMPARE, { title: 300, tips: 650 })
      expect(scrollBy).not.toHaveBeenCalled()
      expect(scrollIntoView).not.toHaveBeenCalled()
    })
  })

  it('shows only the 3D view from the quiet button', async () => {
    await go(SEE_3D)
    expect(await screen.findByTestId('figure')).toBeInTheDocument()
    expect(screen.getByText(INTRO)).toBeInTheDocument()
    expect(calls).not.toContain('POST /api/compare')
    expect(screen.queryByText('Side by side')).not.toBeInTheDocument()
    expect(screen.queryByText('Coaching tips')).not.toBeInTheDocument()
  })

  it('makes 3D the main button when there is no player to compare with', async () => {
    api['GET /api/reference-videos'] = () => ok({ references: [] })
    const { container } = renderPage()
    expect(
      await screen.findByText(
        'There’s no smash player to compare with yet. You can still see your own swing in 3D.',
      ),
    ).toBeInTheDocument()
    expect(container.textContent).not.toMatch(/python|pre-processed/)
    expect(
      screen.getByText('Upload one side-on clip and see your swing as a 3D figure you can turn.'),
    ).toBeInTheDocument()
    expect(screen.queryByText(INTRO)).not.toBeInTheDocument()
    expect(screen.getAllByRole('button').map((item) => item.textContent)).toEqual([SEE_3D])
    expect(button(SEE_3D)).toHaveAttribute('type', 'submit')

    await userEvent.click(button(SEE_3D))
    expect(screen.getByRole('alert')).toHaveTextContent(/^Choose a video file to upload\.$/)
    await chooseClip()
    await userEvent.click(button(SEE_3D))
    expect(await screen.findByTestId('figure')).toBeInTheDocument()
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
    expect(calls).not.toContain('POST /api/compare')
  })

  it.each<[string, () => Reply, string]>([
    ['failed', () => view('vid_1', 'failed', { error: 'Internal detail.' }), FAILED],
    ['no_swing', () => view('vid_1', 'unavailable', { reason: 'no_swing' }), NO_SWING],
    ['no_pose', () => view('vid_1', 'unavailable', { reason: 'no_pose' }), FAILED],
    ['done without a figure', () => view('vid_1', 'done'), FAILED],
    ['404', () => ({ status: 404, body: { detail: 'Unknown video_id.' } }), FAILED],
  ])('says so in plain words when 3D answers %s', async (_, reply, message) => {
    api['GET /api/pose3d/vid_1'] = reply
    const { container } = await go(COMPARE)
    expect(await screen.findByText(message)).toHaveAttribute('role', 'status')
    expect(screen.getByText('Coaching tips')).toBeInTheDocument()
    expect(screen.queryByTestId('figure')).not.toBeInTheDocument()
    expect(container.textContent).not.toMatch(/Internal detail|Unknown video_id|Could not reach/)
    expect(count('GET /api/pose3d/vid_1')).toBe(1)
  })

  it('shows no card when the service has turned 3D off', async () => {
    api['GET /api/pose3d/vid_1'] = () => view('vid_1', 'unavailable', { reason: 'off' })
    await go(COMPARE)
    expect(await screen.findByText('Coaching tips')).toBeInTheDocument()
    await waitFor(() => expect(card()).not.toBeInTheDocument())
    expect(count('GET /api/pose3d/vid_1')).toBe(1)
  })

  it('gives an answer when 3D is off and nothing else is on show', async () => {
    api['GET /api/pose3d/vid_1'] = () => view('vid_1', 'unavailable', { reason: 'off' })
    await go(SEE_3D)
    expect(await screen.findByText(FAILED)).toHaveAttribute('role', 'status')
    expect(card()).toBeInTheDocument()
  })

  it('still shows 3D when the comparison fails', async () => {
    api['GET /api/comparison/cmp_1'] = () =>
      ok({ ...(routes['GET /api/comparison/cmp_1'] as object), status: 'failed', error: 'Too short.' })
    await go(COMPARE)
    expect(await screen.findByTestId('figure')).toBeInTheDocument()
    expect(screen.getByRole('alert')).toHaveTextContent('Too short.')
    expect(screen.queryByText('Side by side')).not.toBeInTheDocument()
    expect(screen.queryByText('Coaching tips')).not.toBeInTheDocument()
  })

  it.each([COMPARE, SEE_3D])('shows the error and no card when "%s" finds no pose', async (name) => {
    api['GET /api/pose/vid_1'] = () =>
      ok({ video_id: 'vid_1', status: 'failed', pose_data: null, error: 'No person found.' })
    await go(name)
    expect(await screen.findByRole('alert')).toHaveTextContent('No person found.')
    expect(card()).not.toBeInTheDocument()
    expect(calls.some((call) => call.includes('pose3d'))).toBe(false)
    expect(liveUrls.size).toBe(0)
  })

  it('never shows the first clip for the second, and frees its video', async () => {
    const page = await go(SEE_3D)
    expect(await screen.findByTestId('figure')).toHaveTextContent('vid_1 blob:clip-1')
    expect([...liveUrls]).toEqual(['blob:clip-1'])

    api['GET /api/pose3d/vid_2'] = () => view('vid_2', 'processing')
    await chooseClip('second.mp4')
    await userEvent.click(button(SEE_3D))
    expect(await screen.findByText(MAKING)).toBeInTheDocument()
    expect(screen.queryByTestId('figure')).not.toBeInTheDocument()
    expect([...liveUrls]).toEqual(['blob:clip-2'])

    api['GET /api/pose3d/vid_2'] = () => done('vid_2')
    expect(await screen.findByTestId('figure', {}, slow)).toHaveTextContent('vid_2 blob:clip-2')
    page.unmount()
    expect(liveUrls.size).toBe(0)
  })

  it('ignores a late answer for the first clip', async () => {
    let answerFirst: (response: Response) => void = () => {}
    const replies = fetch
    vi.stubGlobal('fetch', (input: string, init?: RequestInit) =>
      input.endsWith('/pose3d/vid_1')
        ? new Promise<Response>((resolve) => (answerFirst = resolve))
        : replies(input, init),
    )
    api['GET /api/pose3d/vid_2'] = () => view('vid_2', 'processing')
    await go(SEE_3D)
    await screen.findByText(MAKING)
    await userEvent.click(button(SEE_3D))
    await waitFor(() => expect(count('GET /api/pose3d/vid_2')).toBeGreaterThan(0))
    const late = done('vid_1') as { body: unknown }
    await act(async () => answerFirst(new Response(JSON.stringify(late.body))))
    expect(screen.queryByTestId('figure')).not.toBeInTheDocument()
    expect(screen.getByText(MAKING)).toBeInTheDocument()
  })

  it.each([
    ['3D', 'GET /api/pose3d/vid_1', () => view('vid_1', 'processing')],
    ['pose', 'GET /api/pose/vid_1', () => view('vid_1', 'processing')],
    ['comparison', 'GET /api/comparison/cmp_1', () => ok({ status: 'processing' })],
  ])('stops asking for the %s when the player leaves', async (_, key, processing) => {
    api[key] = processing
    const page = await go(COMPARE)
    await waitFor(() => expect(count(key)).toBe(2), slow)
    page.unmount()
    const before = calls.length
    await new Promise((resolve) => setTimeout(resolve, 1700))
    expect(calls).toHaveLength(before)
    expect(liveUrls.size).toBe(0)
  })

  const pass = (ms: number) => act(() => vi.advanceTimersByTimeAsync(ms))
  /** Start a 3D-only run on a clock the test moves. */
  const goOnFakeClock = async () => {
    vi.useFakeTimers()
    renderPage()
    await pass(50)
    const input = document.querySelector('input[type="file"]') as HTMLInputElement
    fireEvent.change(input, {
      target: { files: [new File(['abc'], 'swing.mp4', { type: 'video/mp4' })] },
    })
    fireEvent.click(button(SEE_3D))
    await pass(50)
  }

  it.each<[string, Reply]>([
    ['the network drops', 'network error'],
    ['the service errors', { status: 503, body: {} }],
  ])('keeps waiting through short gaps when %s', async (_, lost) => {
    let reply: () => Reply = () => lost
    api['GET /api/pose3d/vid_1'] = () => reply()
    await goOnFakeClock()
    // Two gaps, together longer than the limit: contact in between starts the count again.
    await pass(4_000)
    expect(screen.getByText(MAKING)).toBeInTheDocument()
    reply = () => view('vid_1', 'processing')
    await pass(1_000)
    reply = () => lost
    await pass(4_000)
    expect(screen.getByText(MAKING)).toBeInTheDocument()
    reply = () => done('vid_1')
    await pass(1_000)
    expect(screen.getByTestId('figure')).toBeInTheDocument()
  })

  it('gives up on 3D after about five seconds without contact', async () => {
    api['GET /api/pose3d/vid_1'] = () => 'network error'
    await goOnFakeClock()
    await pass(4_000)
    expect(screen.getByText(MAKING)).toBeInTheDocument()
    await pass(2_000)
    expect(screen.getByText(FAILED)).toHaveAttribute('role', 'status')
    const asked = count('GET /api/pose3d/vid_1')
    await pass(10_000)
    expect(count('GET /api/pose3d/vid_1')).toBe(asked)
  })

  it('gives up on 3D after five minutes', async () => {
    api['GET /api/pose3d/vid_1'] = () => view('vid_1', 'processing')
    await goOnFakeClock()
    await pass(4.8 * 60_000)
    expect(screen.getByText(MAKING)).toBeInTheDocument()
    await pass(0.4 * 60_000)
    expect(screen.getByText(FAILED)).toBeInTheDocument()
  })

  it('locks both buttons and the clip during a run, and Enter means the main button', async () => {
    api['GET /api/pose/vid_1'] = () => view('vid_1', 'processing')
    const { container } = renderPage()
    await screen.findByRole('button', { name: SEE_3D })
    // Browsers press the first submit button on Enter, so there must be only one.
    expect(button(SEE_3D)).toHaveAttribute('type', 'button')
    expect(button(COMPARE)).toHaveAttribute('type', 'submit')
    await chooseClip()
    await userEvent.click(button(SEE_3D))
    expect(button('Working…')).toBeDisabled()
    expect(button('Working…')).toHaveAttribute('type', 'button')
    expect(button(COMPARE)).toBeDisabled()
    expect(container.querySelector('input[type="file"]')).toBeDisabled()
    expect(uploads).toBe(1)
  })
})
