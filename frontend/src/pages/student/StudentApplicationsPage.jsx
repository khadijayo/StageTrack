import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { applicationsApi, studentApi } from '../../api/endpoints'
import { formatDateShort, StatusBadge } from '../../components/Badges'
import Icon from '../../components/Icon'
import { useLanguage } from '../../context/LanguageContext'

const WITHDRAWABLE = new Set(['SUBMITTED', 'UNDER_REVIEW', 'SHORTLISTED', 'INTERVIEW'])

export default function StudentApplicationsPage() {
  const { lang, t } = useLanguage()
  const [items, setItems] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = () => {
    setLoading(true)
    studentApi
      .getApplications()
      .then((res) => setItems(res?.results || res || []))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    load()
  }, [])

  const handleWithdraw = async (id) => {
    setError('')
    try {
      const updated = await applicationsApi.withdraw(id)
      setItems((prev) => prev.map((a) => (a.id === id ? updated : a)))
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="p-6 lg:p-8 flex flex-col gap-6 max-w-5xl">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="font-headline text-headline-md text-light-on-surface">
          {t('sidebar.applications')}
        </h1>
        <Link
          to="/opportunities"
          className="px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-md hover:bg-light-primary-container"
        >
          {t('hero.ctaExplore')}
        </Link>
      </div>

      {error && (
        <div className="px-3 py-2 rounded bg-light-error-container text-light-on-error-container font-body text-body-sm">
          {error}
        </div>
      )}

      {loading ? (
        <p className="font-body text-body-md text-light-on-surface-variant">{t('common.loading')}</p>
      ) : items.length === 0 ? (
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-10 text-center flex flex-col items-center gap-3">
          <Icon name="description" className="text-[32px] text-light-on-surface-variant" />
          <p className="font-body text-body-md text-light-on-surface-variant">
            {lang === 'fr' ? 'Vous n’avez pas encore postulé.' : 'You have not submitted any applications yet.'}
          </p>
        </div>
      ) : (
        <div className="bg-light-surface border border-light-outline-variant rounded-md divide-y divide-light-outline-variant">
          {items.map((app) => (
            <div key={app.id} className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div className="flex flex-col gap-1">
                <h2 className="font-title text-title-md text-light-on-surface">
                  {app.opportunity_title}
                </h2>
                <p className="font-mono text-mono-sm text-light-on-surface-variant tabular-nums">
                  {formatDateShort(app.submitted_at, lang)}
                </p>
                {app.cover_letter && (
                  <p className="font-body text-body-sm text-light-on-surface-variant mt-1 line-clamp-2">
                    {app.cover_letter}
                  </p>
                )}
              </div>

              <div className="flex items-center gap-3 shrink-0">
                <StatusBadge status={app.status} />
                {WITHDRAWABLE.has(app.status) && (
                  <button
                    type="button"
                    onClick={() => handleWithdraw(app.id)}
                    className="px-3 py-1.5 rounded border border-light-outline-variant font-label text-label-sm text-light-error hover:bg-light-error-container"
                  >
                    {t('common.withdraw')}
                  </button>
                )}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
