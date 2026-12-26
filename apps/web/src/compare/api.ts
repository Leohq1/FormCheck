import type {
  AskResponse,
  CompareResponse,
  ComparisonResponse,
  HealthResponse,
  Pose3DResponse,
  PoseResponse,
  PracticeRequest,
  PracticeResponse,
  ReferenceVideo,
  ShotType,
  UploadResponse,
} from '@/compare/types'

const DEFAULT_BASE = 'http://localhost:8001'

export function compareApiBase(): string {
  const configured = import.meta.env.VITE_COMPARE_API_BASE_URL as string | undefined
  return (configured || DEFAULT_BASE).replace(/\/$/, '')
}

export class CompareApiError extends Error {
  readonly status: number

  constructor(message: string, status: number) {
    super(message)
    this.status = status
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response
  try {
    response = await fetch(`${compareApiBase()}${path}`, init)
  } catch {
    throw new CompareApiError(
      'Could not reach the comparison service. Is it running?',
      0,
    )
  }
  if (!response.ok) {
    let detail = `Request failed (${response.status}).`
    try {
      const body = (await response.json()) as { detail?: unknown }
      if (typeof body.detail === 'string') detail = body.detail
    } catch {
      // Keep the generic message.
    }
    throw new CompareApiError(detail, response.status)
  }
  return (await response.json()) as T
}

export const compareApi = {
  referenceVideos: () =>
    request<{ references: ReferenceVideo[] }>('/api/reference-videos').then(
      (body) => body.references,
    ),
  upload: (video: File, shotType: ShotType) => {
    const form = new FormData()
    form.append('video', video)
    form.append('shot_type', shotType)
    return request<UploadResponse>('/api/upload', { method: 'POST', body: form })
  },
  pose: (videoId: string) => request<PoseResponse>(`/api/pose/${encodeURIComponent(videoId)}`),
  pose3d: (videoId: string) =>
    request<Pose3DResponse>(`/api/pose3d/${encodeURIComponent(videoId)}`),
  health: () => request<HealthResponse>('/api/health'),
  compare: (userVideoId: string, referenceVideoId: string) =>
    request<CompareResponse>('/api/compare', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        user_video_id: userVideoId,
        reference_video_id: referenceVideoId,
      }),
    }),
  comparison: (comparisonId: string) =>
    request<ComparisonResponse>(`/api/comparison/${encodeURIComponent(comparisonId)}`),
  ask: (question: string) =>
    request<AskResponse>('/api/ask', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question }),
    }),
  practiceSession: (body: PracticeRequest) =>
    request<PracticeResponse>('/api/practice-session', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(body),
    }),
  mediaUrl: (path: string) => `${compareApiBase()}${path}`,
}

/** Poll ``fetchOnce`` until its status leaves "processing". */
export async function pollUntilSettled<T extends { status: string }>(
  fetchOnce: () => Promise<T>,
  { intervalMs = 750, timeoutMs = 180_000, signal }: {
    intervalMs?: number
    timeoutMs?: number
    signal?: AbortSignal
  } = {},
): Promise<T> {
  const deadline = Date.now() + timeoutMs
  for (;;) {
    if (signal?.aborted) throw new CompareApiError('Cancelled.', 0)
    const result = await fetchOnce()
    // The caller may have left while the request was out.
    if (signal?.aborted) throw new CompareApiError('Cancelled.', 0)
    if (result.status !== 'processing') return result
    if (Date.now() > deadline) {
      throw new CompareApiError('Processing is taking too long; try a shorter clip.', 0)
    }
    await new Promise((resolve) => setTimeout(resolve, intervalMs))
  }
}
