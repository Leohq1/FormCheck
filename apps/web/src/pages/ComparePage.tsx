import { useMutation, useQuery } from '@tanstack/react-query'
import { useEffect, useMemo, useState, type FormEvent } from 'react'
import { AskBox } from '@/ask/AskBox'
import { questionForFault } from '@/ask/questions'
import { CompareApiError, compareApi, pollUntilSettled } from '@/compare/api'
import { KEY_MOMENT_LABELS } from '@/compare/overlay'
import { PoseOverlayVideo } from '@/compare/PoseOverlayVideo'
import { ReferencePicker } from '@/compare/ReferencePicker'
import type { Check, ComparisonResponse, PoseData, ReferenceVideo, ShotType } from '@/compare/types'
import { VideoDropzone } from '@/components/VideoDropzone'
import { validateVideoFile } from '@/lib/videoValidation'

const SHOT_LABELS: Record<ShotType, string> = { smash: 'Smash', clear: 'Clear' }
const CHECK_LABELS: Record<Check['status'], string> = {
  ok: 'Similar',
  fault: 'Needs work',
  not_assessed: 'Not assessed',
}

/** Bring fresh results into view when they first appear. */
function showResults(heading: HTMLElement | null) {
  heading?.scrollIntoView?.({ block: 'center' })
}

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

  const checks = outcome?.comparison.checks ?? []
  const missed = checks.filter((check) => check.status === 'not_assessed').length

  return (
    <div className="desk-grid">
      <header className="desk-intro">
        <h1>Compare your swing</h1>
        <p>
          Pick a player, then upload one side-on clip. We line the two swings up and point out the
          biggest differences.
        </p>
      </header>

      <form className="desk-grid" onSubmit={handleSubmit} noValidate>
        <section className="desk-card desk-pick" aria-labelledby="reference-heading">
          <div className="desk-pick__head">
            <h2 id="reference-heading">
              {available.length > 1
                ? `Whose ${SHOT_LABELS[shotType].toLowerCase()} do you like more?`
                : 'Your reference'}
            </h2>
            <fieldset disabled={run.isPending}>
              <legend className="sr-only">Shot</legend>
              <div className="desk-segment">
                {(Object.keys(SHOT_LABELS) as ShotType[]).map((value) => (
                  <label key={value}>
                    <input
                      type="radio"
                      name="shot_type"
                      value={value}
                      checked={shotType === value}
                      onChange={() => setShotType(value)}
                    />
                    {SHOT_LABELS[value]}
                  </label>
                ))}
              </div>
            </fieldset>
          </div>
          {references.isLoading ? (
            <p className="desk-note">Loading references…</p>
          ) : references.isError ? (
            <p role="alert" className="desk-error">
              {errorText(references.error)}
            </p>
          ) : available.length === 0 ? (
            <p className="desk-note">
              No {SHOT_LABELS[shotType].toLowerCase()} reference has been pre-processed yet. Run{' '}
              <code>python -m formcheck_compare.preprocess_reference</code> first.
            </p>
          ) : (
            <ReferencePicker
              references={available}
              selectedId={chosenReference?.video_id ?? null}
              onSelect={setReferenceId}
              disabled={run.isPending}
            />
          )}
        </section>

        <div className="desk-upload">
          <VideoDropzone
            file={file}
            onFileChange={setFile}
            disabled={run.isPending}
            prompt="Drop your swing clip here"
          />
        </div>

        <div className="desk-card desk-setup">
          {chosenReference ? (
            <p className="desk-versus">
              You <span>vs</span> {chosenReference.label}
            </p>
          ) : null}

          {formErrors.length > 0 ? (
            <ul role="alert" className="desk-error">
              {formErrors.map((message) => (
                <li key={message}>{message}</li>
              ))}
            </ul>
          ) : null}
          {run.isError ? (
            <p role="alert" className="desk-error">
              {errorText(run.error)}
            </p>
          ) : null}

          <div className="desk-setup__submit">
            <button type="submit" className="desk-button" disabled={run.isPending}>
              {run.isPending ? 'Working…' : 'Compare my swing'}
            </button>
            <p aria-live="polite" className="desk-note">
              {step}
            </p>
          </div>
        </div>
      </form>

      {outcome ? (
        <>
          <section className="desk-card desk-watch" aria-labelledby="videos-heading">
            <h2 id="videos-heading" ref={showResults}>
              Side by side
            </h2>
            <p className="desk-note">
              Each video has its own scrubber. The buttons jump to the matched moments.
            </p>
            <div className="desk-videos">
              <PoseOverlayVideo
                label="Your swing"
                src={outcome.userUrl}
                pose={outcome.userPose}
                moments={moments.map((m) => ({ name: m.name, frame: m.user_frame }))}
                color="#ff9a62"
              />
              <PoseOverlayVideo
                label={outcome.reference.label}
                src={compareApi.mediaUrl(outcome.reference.video_url)}
                pose={outcome.referencePose}
                moments={moments.map((m) => ({ name: m.name, frame: m.reference_frame }))}
                color="#a5e37d"
              />
            </div>
            {checks.length > 0 ? (
              <div className="desk-watch__checks">
                <h2>What we checked</h2>
                <ul className="desk-checks">
                  {checks.map((check) => (
                    <li key={check.fault_id}>
                      <span>
                        {check.label}
                        {check.reason ? <small>{check.reason}</small> : null}
                      </span>
                      <span className="desk-status" data-status={check.status}>
                        {CHECK_LABELS[check.status]}
                      </span>
                    </li>
                  ))}
                </ul>
              </div>
            ) : null}
          </section>

          <section className="desk-card desk-advice" aria-labelledby="tips-heading">
            <h2 id="tips-heading">Coaching tips</h2>
            {outcome.comparison.tips.length === 0 ? (
              <NoTips total={checks.length} missed={missed} />
            ) : (
              <ol className="desk-tips">
                {outcome.comparison.tips.map((tip, index) => {
                  const difference = outcome.comparison.differences[index]
                  return (
                    <li key={tip.fault} className="desk-inset">
                      <span className="desk-status" data-status="fault">
                        Needs work
                        {difference
                          ? ` · ${KEY_MOMENT_LABELS[difference.key_moment] ?? difference.key_moment}`
                          : ''}
                      </span>
                      <h3>{tip.fault}</h3>
                      <p>{tip.tip_text}</p>
                      <p className="desk-note">
                        {tip.source_citations.length > 0
                          ? `Source: ${tip.source_citations.join('; ')}`
                          : 'Measurement only, no source passage.'}
                      </p>
                      {difference ? (
                        <AskAboutTip
                          question={questionForFault(
                            difference.fault_id,
                            outcome.comparison.shot_type,
                          )}
                        />
                      ) : null}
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

/** Opens in place: leaving this page would throw away the comparison. */
function AskAboutTip({ question }: { question: string }) {
  const [open, setOpen] = useState(false)
  if (open) return <AskBox initialQuestion={question} autoFocus />
  return (
    <button type="button" className="desk-button desk-button--quiet" onClick={() => setOpen(true)}>
      Ask about this
    </button>
  )
}

/** Never let "we could not see it" read as "it was fine". */
function NoTips({ total, missed }: { total: number; missed: number }) {
  const [title, detail] =
    total > 0 && missed === total
      ? [
          'We couldn’t assess this swing.',
          'Your racket arm wasn’t tracked at the key moments. Try a brighter, sharper clip filmed side-on.',
        ]
      : missed > 0
        ? [
            `No major differences in ${total - missed} of ${total} checks.`,
            'The rest couldn’t be assessed, so this isn’t a clean bill of health. See the list below.',
          ]
        : ['No major differences found.', 'Your swing matched the reference within the checked ranges.']
  return (
    <div className="desk-tips">
      <div className="desk-inset">
        <h3>{title}</h3>
        <p>{detail}</p>
      </div>
    </div>
  )
}
