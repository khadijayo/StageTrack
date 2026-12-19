import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { studentApi } from '../../api/endpoints'
import { formatDateShort, StatusBadge } from '../../components/Badges'
import Icon from '../../components/Icon'
import { useLanguage } from '../../context/LanguageContext'

export default function StudentDashboardPage() {
  const { lang, t } = useLanguage()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    studentApi
      .getDashboard()
      .then(setData)
      .catch(() => setData(null))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="p-8 font-body text-body-md text-light-on-surface-variant">
        {t('common.loading')}
      </div>
    )
  }

  const totalApps = data
    ? Object.values(data.application_counts || {}).reduce((acc, n) => acc + n, 0)
    : 0
  const savedCount = data?.saved_opportunities?.length || 0
  const completion = data?.profile_completion ?? 0

  return (
    <div className="p-6 lg:p-8 flex flex-col gap-6 max-w-6xl">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant">
            {t('sidebar.studentHeading')}
          </p>
          <h1 className="font-headline text-headline-md text-light-on-surface mt-1">
            {t('sidebar.dashboard')}
          </h1>
        </div>
        <Link
          to="/opportunities"
          className="inline-flex items-center gap-2 px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-md hover:bg-light-primary-container"
        >
          <Icon name="search" className="text-[18px]" />
          <span>{t('hero.ctaExplore')}</span>
        </Link>
      </div>

      {/* Metrics */}
      <section className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-5">
          <p className="font-body text-body-sm text-light-on-surface-variant">
            {t('sidebar.applications')}
          </p>
          <p className="font-headline text-headline-lg text-light-on-surface tabular-nums mt-1">
            {totalApps}
          </p>
        </div>
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-5">
          <p className="font-body text-body-sm text-light-on-surface-variant">
            {t('sidebar.saved')}
          </p>
          <p className="font-headline text-headline-lg text-light-on-surface tabular-nums mt-1">
            {savedCount}
          </p>
        </div>
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-5">
          <p className="font-body text-body-sm text-light-on-surface-variant">
            {lang === 'fr' ? 'Complétion du profil' : 'Profile completion'}
          </p>
          <p className="font-headline text-headline-lg text-light-secondary tabular-nums mt-1">
            {completion}%
          </p>
        </div>
      </section>

      {/* Recent Applications */}
      <section className="bg-light-surface border border-light-outline-variant rounded-md overflow-hidden">
        <div className="p-5 border-b border-light-outline-variant flex items-center justify-between gap-4">
          <h2 className="font-headline text-headline-sm text-light-on-surface">
            {t('sidebar.applications')}
          </h2>
          <Link to="/student/applications" className="font-label text-label-md text-light-secondary hover:underline">
            {lang === 'fr' ? 'Tout voir' : 'View all'}
          </Link>
        </div>
        {!data?.recent_applications?.length ? (
          <div className="py-8 px-6 text-center flex flex-col items-center gap-2">
            <Icon name="work_outline" className="text-[28px] text-light-on-surface-variant" />
            <p className="font-body text-body-md text-light-on-surface-variant">
              {lang === 'fr' ? 'Aucune candidature pour le moment.' : 'No applications yet.'}
            </p>
          </div>
        ) : (
          <div className="divide-y divide-light-outline-variant">
            {data.recent_applications.map((app) => (
              <div key={app.id} className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <p className="font-title text-title-md text-light-on-surface">{app.opportunity_title}</p>
                  <p className="font-mono text-mono-sm text-light-on-surface-variant tabular-nums">
                    {formatDateShort(app.submitted_at, lang)}
                  </p>
                </div>
                <StatusBadge status={app.status} />
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Recommended & Upcoming Deadlines */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <section className="bg-light-surface border border-light-outline-variant rounded-md overflow-hidden">
          <div className="p-5 border-b border-light-outline-variant">
            <h2 className="font-headline text-headline-sm text-light-on-surface">
              {lang === 'fr' ? 'Recommandées par votre université' : 'University recommendations'}
            </h2>
          </div>
          {!data?.recommended_opportunities?.length ? (
            <p className="p-6 font-body text-body-sm text-light-on-surface-variant text-center">
              {lang === 'fr' ? 'Aucune recommandation active.' : 'No active recommendations.'}
            </p>
          ) : (
            <div className="divide-y divide-light-outline-variant">
              {data.recommended_opportunities.map((opp) => (
                <div key={opp.id} className="p-4 flex items-center justify-between gap-3">
                  <div>
                    <p className="font-title text-title-md text-light-on-surface">{opp.title}</p>
                    <p className="font-body text-body-sm text-light-on-surface-variant">{opp.company_name}</p>
                  </div>
                  <Link to="/opportunities" className="font-label text-label-md text-light-secondary hover:underline">
                    {t('opportunities.viewDetails')}
                  </Link>
                </div>
              ))}
            </div>
          )}
        </section>

        <section className="bg-light-surface border border-light-outline-variant rounded-md overflow-hidden">
          <div className="p-5 border-b border-light-outline-variant">
            <h2 className="font-headline text-headline-sm text-light-on-surface">
              {lang === 'fr' ? 'Échéances proches (14 jours)' : 'Upcoming deadlines (14 days)'}
            </h2>
          </div>
          {!data?.upcoming_deadlines?.length ? (
            <p className="p-6 font-body text-body-sm text-light-on-surface-variant text-center">
              {lang === 'fr' ? 'Aucune échéance urgente.' : 'No urgent deadlines.'}
            </p>
          ) : (
            <div className="divide-y divide-light-outline-variant">
              {data.upcoming_deadlines.map((opp) => (
                <div key={opp.id} className="p-4 flex items-center justify-between gap-3">
                  <div>
                    <p className="font-title text-title-md text-light-on-surface">{opp.title}</p>
                    <p className="font-body text-body-sm text-light-on-surface-variant">{opp.company_name}</p>
                  </div>
                  <span className="font-mono text-mono-sm text-light-error tabular-nums">
                    {formatDateShort(opp.application_deadline, lang)}
                  </span>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  )
}
