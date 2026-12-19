import { useEffect, useState } from 'react'
import { companyApi } from '../../api/endpoints'
import { formatDateShort, StatusBadge } from '../../components/Badges'
import { useLanguage } from '../../context/LanguageContext'

const NEXT_TRANSITIONS = {
  SUBMITTED: ['UNDER_REVIEW'],
  UNDER_REVIEW: ['SHORTLISTED', 'INTERVIEW', 'ACCEPTED', 'REJECTED'],
  SHORTLISTED: ['INTERVIEW', 'ACCEPTED', 'REJECTED'],
  INTERVIEW: ['ACCEPTED', 'REJECTED'],
}

export default function CompanyApplicantsPage() {
  const { lang, t } = useLanguage()
  const [applicants, setApplicants] = useState([])
  const [offers, setOffers] = useState([])
  const [filterOffer, setFilterOffer] = useState('')
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    companyApi
      .listOffers()
      .then((res) => setOffers(res?.results || res || []))
      .catch(() => {})
  }, [])

  useEffect(() => {
    setLoading(true)
    companyApi
      .listApplicants(filterOffer ? { opportunity: filterOffer } : undefined)
      .then((res) => setApplicants(res?.results || res || []))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }, [filterOffer])

  const handleTransition = async (appId, nextStatus) => {
    setError('')
    try {
      const updated = await companyApi.changeApplicationStatus(appId, { status: nextStatus })
      setApplicants((prev) => prev.map((a) => (a.id === appId ? updated : a)))
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="p-6 lg:p-8 max-w-5xl flex flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="font-headline text-headline-md text-light-on-surface">
          {t('sidebar.candidates')}
        </h1>
        <select
          value={filterOffer}
          onChange={(e) => setFilterOffer(e.target.value)}
          className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
        >
          <option value="">{lang === 'fr' ? 'Toutes les offres' : 'All offers'}</option>
          {offers.map((o) => (
            <option key={o.id} value={o.id}>
              {o.title}
            </option>
          ))}
        </select>
      </div>

      {error && (
        <div className="px-3 py-2 rounded bg-light-error-container text-light-on-error-container font-body text-body-sm">
          {error}
        </div>
      )}

      {loading ? (
        <p className="font-body text-body-md text-light-on-surface-variant">{t('common.loading')}</p>
      ) : applicants.length === 0 ? (
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-10 text-center font-body text-body-md text-light-on-surface-variant">
          {lang === 'fr' ? 'Aucun candidat pour cette sélection.' : 'No applicants found.'}
        </div>
      ) : (
        <div className="bg-light-surface border border-light-outline-variant rounded-md divide-y divide-light-outline-variant">
          {applicants.map((app) => {
            const options = NEXT_TRANSITIONS[app.status] || []
            return (
              <div key={app.id} className="p-5 flex flex-col gap-3">
                <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                  <div>
                    <h2 className="font-title text-title-md text-light-on-surface">
                      {app.student_name}
                    </h2>
                    <p className="font-body text-body-sm text-light-on-surface-variant">
                      {app.opportunity_title} · {formatDateShort(app.submitted_at, lang)}
                    </p>
                  </div>
                  <StatusBadge status={app.status} />
                </div>

                {app.cover_letter && (
                  <p className="font-body text-body-sm text-light-on-surface-variant bg-light-surface-container-low p-3 rounded border border-light-outline-variant">
                    {app.cover_letter}
                  </p>
                )}

                <div className="flex flex-wrap items-center justify-between gap-3">
                  {app.submitted_cv ? (
                    <a
                      href={app.submitted_cv}
                      target="_blank"
                      rel="noreferrer"
                      className="font-label text-label-sm text-light-secondary hover:underline"
                    >
                      {lang === 'fr' ? 'Télécharger le CV' : 'Download submitted CV'}
                    </a>
                  ) : (
                    <span className="font-body text-body-sm text-light-on-surface-variant">—</span>
                  )}

                  {options.length > 0 && (
                    <div className="flex flex-wrap gap-2">
                      {options.map((nextStatus) => (
                        <button
                          key={nextStatus}
                          type="button"
                          onClick={() => handleTransition(app.id, nextStatus)}
                          className="px-3 py-1.5 rounded border border-light-outline-variant bg-light-surface hover:bg-light-surface-container font-label text-label-sm text-light-on-surface"
                        >
                          → {t(`statuses.${nextStatus}`)}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              </div>
            )
          })}
        </div>
      )}
    </div>
  )
}
