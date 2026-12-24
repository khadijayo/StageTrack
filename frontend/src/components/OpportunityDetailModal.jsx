import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { opportunitiesApi } from '../api/endpoints'
import { useAuth } from '../context/AuthContext'
import { useLanguage } from '../context/LanguageContext'
import { formatDateShort } from './Badges'
import Icon from './Icon'

export default function OpportunityDetailModal({
  opportunityId,
  onClose,
  skillsMap = {},
  onApplied,
}) {
  const { user, isAuthenticated } = useAuth()
  const { lang, t } = useLanguage()

  const [detail, setDetail] = useState(null)
  const [eligibility, setEligibility] = useState(null)
  const [skillMatch, setSkillMatch] = useState(null)
  const [coverLetter, setCoverLetter] = useState('')
  const [loading, setLoading] = useState(true)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(false)

  useEffect(() => {
    if (!opportunityId) return
    let active = true
    setLoading(true)
    setError('')
    setSuccess(false)

    Promise.all([
      opportunitiesApi.detail(opportunityId),
      isAuthenticated && user?.role === 'STUDENT'
        ? opportunitiesApi.eligibility(opportunityId).catch(() => null)
        : Promise.resolve(null),
      isAuthenticated && user?.role === 'STUDENT'
        ? opportunitiesApi.skillMatch(opportunityId).catch(() => null)
        : Promise.resolve(null),
    ])
      .then(([opp, elig, match]) => {
        if (!active) return
        setDetail(opp)
        setEligibility(elig)
        setSkillMatch(match)
      })
      .catch((err) => {
        if (!active) return
        setError(err.message)
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [opportunityId, isAuthenticated, user?.role])

  if (!opportunityId) return null

  const handleApply = async (e) => {
    e.preventDefault()
    setSubmitting(true)
    setError('')
    try {
      await opportunitiesApi.apply(opportunityId, {
        opportunity: opportunityId,
        cover_letter: coverLetter,
      })
      setSuccess(true)
      onApplied?.(opportunityId)
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div
      role="dialog"
      aria-modal="true"
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-hero-bg/60 overflow-y-auto"
    >
      <div className="bg-light-surface border border-light-outline-variant rounded-lg w-full max-w-2xl p-6 shadow-xl flex flex-col gap-5 max-h-[90vh] overflow-y-auto">
        <div className="flex items-start justify-between gap-4 border-b border-light-outline-variant pb-4">
          <div>
            <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant">
              {detail?.company_name || 'StageTrack'}
            </p>
            <h2 className="font-headline text-headline-md text-light-on-surface mt-1">
              {detail?.title || t('common.loading')}
            </h2>
          </div>
          <button
            type="button"
            onClick={onClose}
            aria-label="Close"
            className="w-8 h-8 rounded hover:bg-light-surface-container flex items-center justify-center text-light-on-surface-variant"
          >
            <Icon name="close" />
          </button>
        </div>

        {loading && (
          <p className="font-body text-body-md text-light-on-surface-variant py-6 text-center">
            {t('common.loading')}
          </p>
        )}

        {!loading && detail && (
          <>
            <div className="flex flex-wrap gap-2">
              <span className="px-2.5 py-1 rounded-full bg-light-surface-container text-light-on-surface font-label text-label-sm">
                {t(`types.${detail.opportunity_type}`, detail.opportunity_type)}
              </span>
              <span className="px-2.5 py-1 rounded-full bg-light-surface-container text-light-on-surface-variant font-label text-label-sm">
                {t(`modes.${detail.work_arrangement}`, detail.work_arrangement)}
              </span>
              <span className="px-2.5 py-1 rounded-full bg-verified-bg text-verified-text font-label text-label-sm">
                {t(`scopes.${detail.applicant_scope}`, detail.applicant_scope)}
              </span>
              <span className="px-2.5 py-1 rounded-full bg-light-surface-container-high font-mono text-mono-sm text-light-on-surface tabular-nums">
                {t('opportunities.deadlineLabel')}: {formatDateShort(detail.application_deadline, lang)}
              </span>
              {detail.duration_weeks && (
                <span className="px-2.5 py-1 rounded-full bg-light-surface-container-high font-mono text-mono-sm text-light-on-surface tabular-nums">
                  {detail.duration_weeks} {t('opportunities.weeksUnit')}
                </span>
              )}
              <span className="px-2.5 py-1 rounded-full bg-light-surface-container-high font-mono text-mono-sm text-light-on-surface tabular-nums">
                {detail.positions} {t('opportunities.positionsLabel')}
              </span>
            </div>

            <div className="flex flex-col gap-3 font-body text-body-md text-light-on-surface">
              <p className="whitespace-pre-line">{detail.description}</p>
              {detail.responsibilities && (
                <div>
                  <h3 className="font-title text-title-md text-light-on-surface mb-1">
                    {lang === 'fr' ? 'Responsabilités' : 'Responsibilities'}
                  </h3>
                  <p className="text-body-sm text-light-on-surface-variant whitespace-pre-line">
                    {detail.responsibilities}
                  </p>
                </div>
              )}
              {detail.required_qualifications && (
                <div>
                  <h3 className="font-title text-title-md text-light-on-surface mb-1">
                    {lang === 'fr' ? 'Qualifications requises' : 'Required qualifications'}
                  </h3>
                  <p className="text-body-sm text-light-on-surface-variant whitespace-pre-line">
                    {detail.required_qualifications}
                  </p>
                </div>
              )}
            </div>

            {Array.isArray(detail.required_skills) && detail.required_skills.length > 0 && (
              <div className="flex flex-wrap gap-1.5">
                {detail.required_skills.map((sid) => (
                  <span
                    key={sid}
                    className="px-2.5 py-1 rounded-sm bg-light-surface-container text-light-on-surface font-label text-label-md"
                  >
                    {skillsMap[sid] || `#${sid}`}
                  </span>
                ))}
              </div>
            )}

            {eligibility && (
              <div
                className={`rounded-md p-4 border ${
                  eligibility.eligible
                    ? 'bg-verified-bg border-light-secondary/30 text-verified-text'
                    : 'bg-light-error-container border-light-error/30 text-light-on-error-container'
                }`}
              >
                <div className="flex items-center gap-2 font-label text-label-lg">
                  <Icon name={eligibility.eligible ? 'check_circle' : 'cancel'} />
                  <span>
                    {t('opportunities.eligibilityTitle')}:{' '}
                    {eligibility.eligible
                      ? t('opportunities.acceptingApplications')
                      : t('opportunities.applicationsClosed')}
                  </span>
                </div>
                {Array.isArray(eligibility.reasons) && eligibility.reasons.length > 0 && (
                  <ul className="mt-2 list-disc list-inside font-body text-body-sm">
                    {eligibility.reasons.map((r, idx) => (
                      <li key={idx}>{r}</li>
                    ))}
                  </ul>
                )}
              </div>
            )}

            {skillMatch && (
              <div className="rounded-md p-4 bg-light-surface-container-low border border-light-outline-variant flex flex-col gap-3">
                <div className="flex items-center justify-between gap-4">
                <div>
                  <p className="font-label text-label-md text-light-on-surface">
                    {t('opportunities.skillMatchTitle')}
                  </p>
                  <p className="font-body text-body-sm text-light-on-surface-variant">
                    {skillMatch.matched_skills?.length || 0} {t('opportunities.matchedSkills').toLowerCase()} ·{' '}
                    {skillMatch.missing_skills?.length || 0} {t('opportunities.missingSkills').toLowerCase()}
                  </p>
                </div>
                <span className="font-headline text-headline-md text-light-secondary tabular-nums">
                  {skillMatch.compatibility_percentage}%
                </span>
                </div>
                {(skillMatch.matched_skills?.length > 0 || skillMatch.missing_skills?.length > 0) && (
                  <div className="font-body text-body-sm text-light-on-surface-variant">
                    {skillMatch.matched_skills?.length > 0 && (
                      <p><span className="font-label text-light-on-surface">{t('opportunities.matchedSkills')}:</span>{' '}{skillMatch.matched_skills.map((skill) => skill.name).join(', ')}</p>
                    )}
                    {skillMatch.missing_skills?.length > 0 && (
                      <p className="mt-1"><span className="font-label text-light-on-surface">{t('opportunities.missingSkills')}:</span>{' '}{skillMatch.missing_skills.map((skill) => skill.name).join(', ')}</p>
                    )}
                  </div>
                )}
                <p className="font-body text-body-sm text-light-on-surface-variant">{t('opportunities.profileMatchNote')}</p>
              </div>
            )}

            {error && (
              <div
                role="alert"
                className="px-3 py-2.5 rounded bg-light-error-container text-light-on-error-container font-body text-body-sm flex items-center gap-2"
              >
                <Icon name="error" className="text-[18px]" />
                <span>{error}</span>
              </div>
            )}

            {success && (
              <div
                role="status"
                className="px-3 py-2.5 rounded bg-verified-bg text-verified-text font-body text-body-sm flex items-center gap-2"
              >
                <Icon name="check_circle" className="text-[18px]" />
                <span>
                  {lang === 'fr'
                    ? 'Votre candidature a été envoyée avec succès.'
                    : 'Your application has been submitted successfully.'}
                </span>
              </div>
            )}

            {isAuthenticated && user?.role === 'STUDENT' && !success && (
              <form onSubmit={handleApply} className="flex flex-col gap-3 pt-2 border-t border-light-outline-variant">
                <p className="font-body text-body-sm text-light-on-surface-variant">{t('opportunities.applicationEncouragement')}</p>
                <label className="font-label text-label-md text-light-on-surface">
                  {t('opportunities.coverLetter')}
                </label>
                <textarea
                  rows={3}
                  value={coverLetter}
                  onChange={(e) => setCoverLetter(e.target.value)}
                  placeholder={
                    lang === 'fr'
                      ? 'Expliquez brièvement votre intérêt et votre disponibilité...'
                      : 'Briefly share your motivation and availability...'
                  }
                  className="w-full px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md text-light-on-surface"
                />
                <div className="flex items-center justify-end gap-3">
                  <button
                    type="button"
                    onClick={onClose}
                    className="px-4 py-2 rounded border border-light-outline-variant font-label text-label-md text-light-on-surface hover:bg-light-surface-container"
                  >
                    {t('common.cancel')}
                  </button>
                  <button
                    type="submit"
                    disabled={submitting || (eligibility && !eligibility.eligible)}
                    className="px-5 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-lg hover:bg-light-primary-container disabled:opacity-50"
                  >
                    {submitting ? t('common.loading') : t('opportunities.submitApplication')}
                  </button>
                </div>
              </form>
            )}

            {!isAuthenticated && (
              <div className="pt-3 border-t border-light-outline-variant flex flex-wrap items-center justify-between gap-3">
                <p className="font-body text-body-sm text-light-on-surface-variant">
                  {lang === 'fr'
                  ? 'Connectez-vous en tant qu’étudiant pour consulter cette offre et postuler.'
                    : 'Sign in as a student to review this opportunity and apply.'}
                </p>
                <Link
                  to="/login"
                  className="px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-md hover:bg-light-primary-container"
                >
                  {t('nav.login')}
                </Link>
              </div>
            )}
          </>
        )}
      </div>
    </div>
  )
}
