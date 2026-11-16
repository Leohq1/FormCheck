import { useMutation, useQuery } from '@tanstack/react-query'
import { useEffect, useMemo, useState, type FormEvent } from 'react'
import { CompareApiError, compareApi, pollUntilSettled } from '@/compare/api'
import { KEY_MOMENT_LABELS } from '@/compare/overlay'
import { PoseOverlayVideo } from '@/compare/PoseOverlayVideo'
import type { ComparisonResponse, PoseData, ReferenceVideo, ShotType } from '@/compare/types'
import { VideoDropzone } from '@/components/VideoDropzone'
import { validateVideoFile } from '@/lib/videoValidation'

const SHOT_LABELS: Record<ShotType, string> = { smash: 'Smash', clear: 'Clear' }

interface Outcome {
  comparison: ComparisonResponse
  userPose: PoseData
  userUrl: string
  reference: ReferenceVideo
  referencePose: PoseData | null
}

function errorText(error: unknown): string {
  if (error instanceof CompareApiError || error instanceof Error) return error.message
  return 'Something went wrong.'
}

/**
 * Design doc core flow: upload your swing, compare it with a reference swing,
 * and review both videos side by side (independent scrubbers, skeleton overlays)
 * with coaching tips alongside.
 */
export function ComparePage() {
  const [shotType, setShotType] = useState<ShotType>('smash')
  const [file, setFile] = useState<File | null>(null)
  const [referenceId, setReferenceId] = useState<string>('')
  const [step, setStep] = useState('')
  const [formErrors, setFormErrors] = useState<string[]>([])

  const references = useQuery({
    queryKey: ['compare-references'],
    queryFn: compareApi.referenceVideos,
  })
  const available = useMemo(
    () => (references.data ?? []).filter((item) => item.shot_type === shotType),
    [references.data, shotType],
  )
  const chosenReference =
    available.find((item) => item.video_id === referenceId) ?? available[0] ?? null

  const run = useMutation({
    mutationFn: async (): Promise<Outcome> => {
      if (!file || !chosenReference) throw new Error('Choose a video and a reference.')
      const reference = chosenReference
      setStep('Uploading your video…')
      const uploaded = await compareApi.upload(file, shotType)
      setStep('Detecting your pose…')
      const pose = await pollUntilSettled(() => compareApi.pose(uploaded.video_id))
      if (pose.status === 'failed' || !pose.pose_data) {
        throw new Error(pose.error ?? 'Pose detection failed.')
      }
      setStep('Aligning with the reference and generating tips…')
      const started = await compareApi.compare(uploaded.video_id, reference.video_id)
      const comparison = await pollUntilSettled(() =>
        compareApi.comparison(started.comparison_id),
      )
      if (comparison.status === 'failed') {
        throw new Error(comparison.error ?? 'Comparison failed.')
      }
      const referencePose = await compareApi.pose(reference.video_id)
      // Played from the user's own file; the server already deleted its copy.
      const clipUrl = URL.createObjectURL(file)
      return {
        comparison,
        userPose: pose.pose_data,
        userUrl: clipUrl,
        reference,
        referencePose: referencePose.pose_data,
      }
    },
    onSettled: () => setStep(''),
  })

  const handleSubmit = (event: FormEvent) => {
    event.preventDefault()
    const errors = [...validateVideoFile(file).errors]
    if (!chosenReference) errors.push(`No ${SHOT_LABELS[shotType].toLowerCase()} reference is available.`)
    setFormErrors(errors)
    if (errors.length === 0) run.mutate()
  }

  const outcome = run.data
  useEffect(() => {
    const url = outcome?.userUrl
    return () => {
      if (url) URL.revokeObjectURL(url)
    }
  }, [outcome?.userUrl])
  const moments = outcome?.comparison.key_moments ?? []

  return (
    <div className="space-y-10">
      <header className="max-w-2xl space-y-3">
        <h1 className="text-balance font-[family-name:var(--font-display)] text-4xl font-semibold leading-[1.08] tracking-[-0.02em] text-[var(--color-ink)] sm:text-5xl">
          Compare with a reference
        </h1>
        <p className="max-w-xl text-base leading-relaxed text-[var(--color-muted)] sm:text-lg">
          Upload one side-on clip of your swing. We detect your pose, align it with a
          reference player&apos;s swing, and turn the differences into coaching tips.
        </p>
      </header>

      <form className="coach-panel space-y-5 p-5 sm:p-6" onSubmit={handleSubmit} noValidate>
        <fieldset className="space-y-2">
          <legend className="text-sm font-medium text-[var(--color-ink)]">Shot</legend>
          <div className="flex gap-4">
            {(Object.keys(SHOT_LABELS) as ShotType[]).map((value) => (
              <label key={value} className="flex items-center gap-2 text-sm text-[var(--color-ink)]">
                <input
                  type="radio"
                  name="shot_type"
                  value={value}
                  checked={shotType === value}
                  onChange={() => {
                    setShotType(value)
                    setReferenceId('')
                  }}
                />
                {SHOT_LABELS[value]}
              </label>
            ))}
          </div>
        </fieldset>

        <div className="space-y-2">
          <label htmlFor="reference" className="block text-sm font-medium text-[var(--color-ink)]">
            Reference swing
          </label>
          {references.isLoading ? (
            <p className="text-sm text-[var(--color-muted)]">Loading references…</p>
          ) : references.isError ? (
            <p role="alert" className="text-sm text-[var(--color-danger)]">
              {errorText(references.error)}
            </p>
          ) : available.length === 0 ? (
            <p className="text-sm text-[var(--color-muted)]">
              No {SHOT_LABELS[shotType].toLowerCase()} reference has been pre-processed yet.
              Run <code>python -m formcheck_compare.preprocess_reference</code> first.
            </p>
          ) : (
            <select
              id="reference"
              value={chosenReference?.video_id ?? ''}
              onChange={(event) => setReferenceId(event.target.value)}
              className="w-full rounded border border-[var(--color-border)] bg-[var(--color-surface)] p-2 text-[var(--color-ink)]"
            >
              {available.map((item) => (
                <option key={item.video_id} value={item.video_id}>
                  {item.label}
                </option>
              ))}
            </select>
          )}
        </div>

        <VideoDropzone file={file} onFileChange={setFile} />

        {formErrors.length > 0 ? (
          <ul role="alert" className="list-disc pl-5 text-sm text-[var(--color-danger)]">
            {formErrors.map((message) => (
              <li key={message}>{message}</li>
            ))}
          </ul>
        ) : null}
        {run.isError ? (
          <p role="alert" className="text-sm text-[var(--color-danger)]">
            {errorText(run.error)}
          </p>
        ) : null}

        <button
          type="submit"
          disabled={run.isPending}
          className="rounded bg-[var(--color-accent)] px-5 py-2.5 font-semibold text-white disabled:opacity-60"
        >
          {run.isPending ? 'Working…' : 'Compare my swing'}
        </button>
        {step ? (
          <p aria-live="polite" className="text-sm text-[var(--color-muted)]">
            {step}
          </p>
        ) : null}
      </form>

      {outcome ? (
        <>
          <section className="space-y-4" aria-labelledby="videos-heading">
            <h2
              id="videos-heading"
              className="font-[family-name:var(--font-display)] text-2xl font-semibold text-[var(--color-ink)]"
            >
              Side by side
            </h2>
            <p className="text-sm text-[var(--color-muted)]">
              Each video has its own scrubber. Use the buttons to jump to the matched moments.
            </p>
            <div className="grid gap-4 sm:grid-cols-2">
              <PoseOverlayVideo
                label="Your swing"
                src={outcome.userUrl}
                pose={outcome.userPose}
                moments={moments.map((m) => ({ name: m.name, frame: m.user_frame }))}
              />
              <PoseOverlayVideo
                label={outcome.reference.label}
                src={compareApi.mediaUrl(outcome.reference.video_url)}
                pose={outcome.referencePose}
                moments={moments.map((m) => ({ name: m.name, frame: m.reference_frame }))}
                color="#5ad1ff"
              />
            </div>
          </section>

          <section className="space-y-4" aria-labelledby="tips-heading">
            <h2
              id="tips-heading"
              className="font-[family-name:var(--font-display)] text-2xl font-semibold text-[var(--color-ink)]"
            >
              Coaching tips
            </h2>
            {outcome.comparison.tips.length === 0 ? (
              <p className="coach-panel p-5 text-[var(--color-ink)]">
                <strong>No major differences found.</strong> Your swing matched the reference
                within the checked ranges.
              </p>
            ) : (
              <ol className="space-y-4">
                {outcome.comparison.tips.map((tip, index) => {
                  const difference = outcome.comparison.differences[index]
                  return (
                    <li key={tip.fault} className="coach-panel space-y-2 p-5">
                      <p className="text-xs font-semibold uppercase tracking-wide text-[var(--color-accent)]">
                        Needs work
                        {difference
                          ? ` · ${KEY_MOMENT_LABELS[difference.key_moment] ?? difference.key_moment}`
                          : ''}
                      </p>
                      <h3 className="text-lg font-semibold capitalize text-[var(--color-ink)]">
                        {tip.fault}
                      </h3>
                      <p className="text-[var(--color-ink)]">{tip.tip_text}</p>
                      {tip.source_citations.length > 0 ? (
                        <p className="text-xs text-[var(--color-muted)]">
                          Source: {tip.source_citations.join('; ')}
                        </p>
                      ) : (
                        <p className="text-xs text-[var(--color-muted)]">
                          No source passage — measurement only.
                        </p>
                      )}
                    </li>
                  )
                })}
              </ol>
            )}
          </section>
        </>
      ) : null}
    </div>
  )
}
