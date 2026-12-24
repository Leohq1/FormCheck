import { expect, test } from '@playwright/test'

test('landing leads to the comparison page', async ({ page }) => {
  await page.goto('/')
  await page.getByRole('link', { name: /compare my smash/i }).click()
  await expect(page.getByRole('heading', { name: /compare your swing/i })).toBeVisible()
})

test('ask the coach shows an answer from the service', async ({ page }) => {
  await page.route('**/api/ask', (route) =>
    route.fulfill({
      headers: { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*' },
      json: {
        kind: 'no_answer',
        message: 'I don’t have a good source for that.',
        urgent: null,
        note: null,
        passages: [],
        suggestion: null,
      },
    }),
  )
  await page.goto('/')
  await page.getByRole('link', { name: 'Ask the coach' }).click()
  await page.getByRole('textbox', { name: 'Your question' }).fill('Something odd')
  await page.getByRole('button', { name: 'Ask', exact: true }).click()
  await expect(page.getByText('I don’t have a good source for that.')).toBeVisible()
})

test('asking about a tip keeps the comparison open', async ({ page }) => {
  const pose = { fps: 30, frame_count: 1, width: 640, height: 360, frames: [] }
  const done = { status: 'done', error: null }
  const replies: Record<string, unknown> = {
    'reference-videos': {
      references: [{ video_id: 'ref', shot_type: 'smash', label: 'Club smash', video_url: '/x.mp4' }],
    },
    upload: { video_id: 'vid', status: 'processing' },
    'pose/vid': { ...done, video_id: 'vid', pose_data: { ...pose, video_id: 'vid' } },
    'pose/ref': { ...done, video_id: 'ref', pose_data: { ...pose, video_id: 'ref' } },
    compare: { comparison_id: 'cmp', status: 'processing' },
    'comparison/cmp': {
      ...done,
      comparison_id: 'cmp',
      user_video_id: 'vid',
      reference_video_id: 'ref',
      shot_type: 'smash',
      key_moment: null,
      key_moments: [],
      frame_mapping: [],
      checks: [],
      differences: [{ fault_id: 'limited_leg_loading', key_moment: 'racket_up' }],
      tips: [{ fault: 'limited knee bend', tip_text: 'Tip.', source_citations: [], grounded: false }],
    },
    ask: {
      kind: 'answer',
      message: null,
      urgent: null,
      note: 'Sources disagree here.',
      suggestion: null,
      passages: ['First passage', 'Second passage'].map((title) => ({
        source_id: title,
        title,
        text: 'Bend your knees before you jump.',
        source: 'A. Coach, 2020, p. 1',
        evidence_type: 'teaching material',
        license: 'CC BY 4.0',
        url: 'https://example.test/',
      })),
    },
  }
  await page.route('http://localhost:8001/**', (route) => {
    const json = replies[new URL(route.request().url()).pathname.replace('/api/', '')]
    return route.fulfill({
      status: json ? 200 : 404,
      headers: { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*' },
      json: json ?? { detail: 'missing' },
    })
  })
  await page.goto('/compare')
  await page.locator('input[type="file"]').setInputFiles({
    name: 'smash.mp4',
    mimeType: 'video/mp4',
    buffer: Buffer.from('mock'),
  })
  await page.getByRole('button', { name: 'Compare my swing' }).click()
  await page.getByRole('button', { name: 'Ask about this' }).click()
  await page.getByRole('button', { name: 'Ask', exact: true }).click()
  await expect(page.getByRole('heading', { name: 'Second passage' })).toBeVisible()
  await expect(page.getByRole('heading', { name: 'Coaching tips' })).toBeVisible()
  await page.locator('.desk-advice').screenshot({ path: test.info().outputPath('tip-desktop.png') })
  await page.setViewportSize({ width: 375, height: 812 })
  await page.locator('.desk-advice').screenshot({ path: test.info().outputPath('tip-mobile.png') })
})

test('earlier prototype: upload to results happy path', async ({ page }) => {
  // This page draws an animated WebGL background, which is slow without a GPU.
  test.setTimeout(120_000)
  await page.goto('/upload')
  await expect(
    page.getByRole('heading', { name: /send your clip to the coach/i }),
  ).toBeVisible()

  await page.locator('input[type="file"]').setInputFiles({
    name: 'clear.mp4',
    mimeType: 'video/mp4',
    buffer: Buffer.from('mock-overhead-clear-bytes'),
  })
  await page.getByRole('combobox', { name: /dominant hand/i }).click()
  await page.getByRole('option', { name: /right/i }).click()
  await page.getByRole('combobox', { name: /camera view/i }).click()
  await page.getByRole('option', { name: /^side/i }).click()
  await page.getByRole('checkbox').check()
  await page.getByRole('button', { name: /analyze clip/i }).click()

  await expect(page.getByRole('heading', { name: /coach debrief/i })).toBeVisible({
    timeout: 60_000,
  })
  await expect(page.getByText(/reach through contact/i).first()).toBeVisible({ timeout: 15_000 })
})

test('a session suggested by the coach can be saved and found again', async ({ page }) => {
  const part = { minutes: 10, steps: ['Do it.'], watch: null, players: 1, kit: [], sources: [] }
  const session = {
    title: 'Clear practice',
    summary: 'Builds deeper clears.',
    minutes: 30,
    players: 'partner',
    level: null,
    note: null,
    picked_by: 'rules',
    parts: [
      { ...part, kind: 'warmup', name: 'Warm-up' },
      { ...part, kind: 'drill', name: 'Clears-only rally' },
      { ...part, kind: 'cooldown', name: 'Cool-down' },
    ],
  }
  await page.route('**/api/ask', (route) =>
    route.fulfill({
      headers: { 'Access-Control-Allow-Origin': '*', 'Access-Control-Allow-Headers': '*' },
      json: {
        kind: 'answer',
        answer: 'Hit it higher.',
        message: null,
        urgent: null,
        note: null,
        passages: [],
        suggestion: null,
        session,
      },
    }),
  )
  await page.goto('/ask')
  await page.getByRole('textbox', { name: 'Your question' }).fill('Why are my clears short?')
  await page.getByRole('button', { name: 'Ask', exact: true }).click()
  await page.getByRole('button', { name: 'Save' }).click()
  await page.getByRole('link', { name: 'View session' }).click()
  await expect(page.getByRole('heading', { name: 'Clears-only rally' })).toBeVisible()
  await page.goto('/')
  await page.getByRole('link', { name: 'Practice' }).click()
  await expect(page.getByRole('heading', { name: 'Clears-only rally' })).toBeHidden()
  await page.getByRole('button', { name: 'Clear practice', exact: true }).click()
  await expect(page.getByRole('heading', { name: 'Clears-only rally' })).toBeVisible()
})
