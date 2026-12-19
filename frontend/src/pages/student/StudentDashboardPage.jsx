import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { studentApi } from '../../api/endpoints'
import { daysUntil, formatDateShort, StatusBadge } from '../../components/Badges'
import Icon from '../../components/Icon'
import { useLanguage } from '../../context/LanguageContext'

export default function StudentDashboardPage() {
  const { lang, t } = useLanguage()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')
  const [statusFilter, setStatusFilter] = useState('ALL')
  const [retryKey, setRetryKey] = useState(0)

  useEffect(() => {
    let active = true
    setLoading(true)
    setError('')
    studentApi
      .getDashboard()
      .then((result) => {
        if (active) setData(result)
      })
      .catch((err) => {
        if (active) setError(err.message)
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [retryKey])

  if (loading) {
    return (
      <div className="p-8 font-body text-body-md text-light-on-surface-variant" role="status">
        {t('common.loading')}
      </div>
    )
  }

  if (error) {
    return (
      <div className="p-6 lg:p-8 max-w-6xl">
        <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant">
          {t('sidebar.studentHeading')}
        </p>
        <h1 className="font-headline text-headline-md text-light-on-surface mt-1">
          {t('sidebar.dashboard')}
        </h1>
        <div className="mt-6 rounded-md border border-light-error-container bg-light-error-container p-5 text-light-on-error-container" role="alert">
          <p className="font-body text-body-sm">{error}</p>
          <button
            type="button"
            onClick={() => setRetryKey((current) => current + 1)}
            className="mt-3 rounded border border-light-outline-variant bg-light-surface px-3 py-2 font-label text-label-sm text-light-on-surface hover:bg-light-surface-container"
          >
            {lang === 'fr' ? 'Réessayer' : 'Try again'}
          </button>
        </div>
      </div>
    )
  }

  const applicationCounts = data?.application_counts || {}
  const totalApps = Object.values(applicationCounts).reduce((acc, count) => acc + count, 0)
  const savedCount = data?.saved_count ?? data?.saved_opportunities?.length ?? 0
  const completion = data?.profile_completion ?? 0
  const activeApps = (applicationCounts.SUBMITTED || 0) + (applicationCounts.UNDER_REVIEW || 0)
  const statusRows = Object.entries(applicationCounts)
    .filter(([, count]) => count > 0)
    .sort((a, b) => b[1] - a[1])
  const maxStatusCount = Math.max(1, ...statusRows.map(([, count]) => count))
  const recentApplications = data?.recent_applications || []
  const visibleApplications =
    statusFilter === 'ALL'
      ? recentApplications
      : recentApplications.filter((application) => application.status === statusFilter)
  const filterOptions = ['ALL', ...Object.keys(applicationCounts).filter((status) => applicationCounts[status] > 0)]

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
          className="inline-flex items-center gap-2 px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-md hover:bg-light-primary-container transition-colors"
        >
          <Icon name="search" className="text-[18px]" />
          <span>{t('hero.ctaExplore')}</span>
        </Link>
      </div>

      <section className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        {[
          {
            label: t('sidebar.applications'),
            value: totalApps,
            detail: `${activeApps} ${lang === 'fr' ? 'en cours' : 'in progress'}`,
            icon: 'description',
            to: '/student/applications',
          },
          {
            label: t('sidebar.saved'),
            value: savedCount,
            detail: lang === 'fr' ? 'À consulter plus tard' : 'Saved for later',
            icon: 'bookmark',
            to: '/student/saved',
          },
          {
            label: lang === 'fr' ? 'Entretiens' : 'Interviews',
            value: applicationCounts.INTERVIEW || 0,
            detail: lang === 'fr' ? 'Candidatures en entretien' : 'Applications at interview stage',
            icon: 'event_available',
            to: '/student/applications',
          },
          {
            label: lang === 'fr' ? 'Profil complété' : 'Profile completed',
            value: `${completion}%`,
            detail: lang === 'fr' ? 'Ajouter les informations manquantes' : 'Add any missing details',
            icon: 'account_circle',
            to: '/student/profile',
          },
        ].map((metric) => (
          <Link
            key={metric.label}
            to={metric.to}
            className="group bg-light-surface border border-light-outline-variant rounded-md p-5 hover:border-light-secondary hover:shadow-sm transition-all"
          >
            <div className="flex items-start justify-between gap-3">
              <div>
                <p className="font-body text-body-sm text-light-on-surface-variant">{metric.label}</p>
                <p className="font-headline text-headline-lg text-light-on-surface tabular-nums mt-1">
                  {metric.value}
                </p>
              </div>
              <span className="w-10 h-10 rounded-full bg-light-surface-container flex items-center justify-center text-light-secondary group-hover:bg-light-primary group-hover:text-light-on-primary transition-colors">
                <Icon name={metric.icon} />
              </span>
            </div>
            <p className="font-body text-body-xs text-light-on-surface-variant mt-3">{metric.detail}</p>
          </Link>
        ))}
      </section>

      <section className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2 bg-light-surface border border-light-outline-variant rounded-md p-5 sm:p-6">
          <div className="flex flex-wrap items-start justify-between gap-3 mb-5">
            <div>
              <h2 className="font-headline text-headline-sm text-light-on-surface">
                {lang === 'fr' ? 'Candidatures par statut' : 'Applications by status'}
              </h2>
              <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
                {lang === 'fr' ? 'Suivez votre progression en un coup d’œil.' : 'Track your progress at a glance.'}
              </p>
            </div>
            <Link to="/student/applications" className="font-label text-label-md text-light-secondary hover:underline">
              {lang === 'fr' ? 'Gérer' : 'Manage'}
            </Link>
          </div>
          {statusRows.length === 0 ? (
            <p className="py-5 text-center font-body text-body-sm text-light-on-surface-variant">
              {lang === 'fr' ? 'Les statistiques apparaîtront après votre première candidature.' : 'Statistics will appear after your first application.'}
            </p>
          ) : (
            <div className="flex flex-col gap-4">
              {statusRows.map(([status, count]) => (
                <button
                  key={status}
                  type="button"
                  onClick={() => setStatusFilter(status)}
                  className="grid grid-cols-[minmax(90px,130px)_1fr_32px] items-center gap-3 text-left group"
                  aria-label={`${t(`statuses.${status}`, status)}: ${count}`}
                >
                  <span className="font-body text-body-sm text-light-on-surface-variant truncate group-hover:text-light-secondary">
                    {t(`statuses.${status}`, status)}
                  </span>
                  <span className="h-2.5 rounded-full bg-light-surface-container overflow-hidden">
                    <span
                      className="block h-full rounded-full bg-light-secondary transition-all duration-500"
                      style={{ width: `${(count / maxStatusCount) * 100}%` }}
                    />
                  </span>
                  <span className="font-mono text-mono-sm text-light-on-surface tabular-nums text-right">{count}</span>
                </button>
              ))}
            </div>
          )}
        </div>

        <div className="bg-light-surface border border-light-outline-variant rounded-md p-5 sm:p-6 flex flex-col">
          <div className="flex items-start justify-between gap-3">
            <div>
              <h2 className="font-headline text-headline-sm text-light-on-surface">
                {lang === 'fr' ? 'Votre profil' : 'Your profile'}
              </h2>
              <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
                {lang === 'fr' ? 'Un profil complet attire plus de recruteurs.' : 'A complete profile stands out to recruiters.'}
              </p>
            </div>
            <span className="font-headline text-headline-md text-light-secondary tabular-nums">{completion}%</span>
          </div>
          <div
            className="h-2.5 rounded-full bg-light-surface-container overflow-hidden mt-5"
            role="progressbar"
            aria-label={lang === 'fr' ? 'Complétion du profil' : 'Profile completion'}
            aria-valuenow={completion}
            aria-valuemin={0}
            aria-valuemax={100}
          >
            <div className="h-full rounded-full bg-light-secondary transition-all duration-700" style={{ width: `${completion}%` }} />
          </div>
          <p className="font-body text-body-sm text-light-on-surface-variant mt-3 flex-1">
            {completion >= 100
              ? lang === 'fr' ? 'Votre profil est prêt à être présenté.' : 'Your profile is ready to be seen.'
              : lang === 'fr' ? 'Ajoutez vos coordonnées, votre parcours et votre CV.' : 'Add your contact details, education and CV.'}
          </p>
          <Link
            to="/student/profile"
            className="inline-flex items-center justify-center gap-2 px-4 py-2 mt-4 rounded border border-light-outline-variant text-light-on-surface font-label text-label-md hover:bg-light-surface-container transition-colors"
          >
            <Icon name="edit" className="text-[18px]" />
            {lang === 'fr' ? 'Améliorer mon profil' : 'Improve my profile'}
          </Link>
        </div>
      </section>

      <section className="grid grid-cols-1 sm:grid-cols-3 gap-3">
        {[
          {
            to: '/opportunities',
            icon: 'search',
            title: lang === 'fr' ? 'Trouver un stage' : 'Find an opportunity',
            description: lang === 'fr' ? 'Explorer les nouvelles offres' : 'Explore new listings',
          },
          {
            to: '/student/applications',
            icon: 'timeline',
            title: lang === 'fr' ? 'Suivre mes candidatures' : 'Track applications',
            description: lang === 'fr' ? 'Consulter les statuts récents' : 'Review recent status updates',
          },
          {
            to: '/student/profile',
            icon: 'upload_file',
            title: lang === 'fr' ? 'Mettre à jour mon CV' : 'Update my CV',
            description: lang === 'fr' ? 'Ajouter vos expériences et compétences' : 'Add experience and skills',
          },
        ].map((action) => (
          <Link
            key={action.to}
            to={action.to}
            className="flex items-center gap-3 p-4 bg-light-surface border border-light-outline-variant rounded-md hover:border-light-secondary hover:shadow-sm transition-all"
          >
            <span className="w-10 h-10 rounded bg-light-surface-container flex items-center justify-center text-light-secondary">
              <Icon name={action.icon} />
            </span>
            <span>
              <span className="block font-label text-label-md text-light-on-surface">{action.title}</span>
              <span className="block font-body text-body-xs text-light-on-surface-variant mt-1">{action.description}</span>
            </span>
          </Link>
        ))}
      </section>

      {/* Recent Applications */}
      <section className="bg-light-surface border border-light-outline-variant rounded-md overflow-hidden">
        <div className="p-5 border-b border-light-outline-variant flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="flex items-center justify-between gap-4">
            <h2 className="font-headline text-headline-sm text-light-on-surface">{t('sidebar.applications')}</h2>
            <Link to="/student/applications" className="font-label text-label-md text-light-secondary hover:underline">
              {lang === 'fr' ? 'Tout voir' : 'View all'}
            </Link>
          </div>
          <div className="flex flex-wrap gap-2" aria-label={lang === 'fr' ? 'Filtrer les candidatures' : 'Filter applications'}>
            {filterOptions.map((filter) => (
              <button
                key={filter}
                type="button"
                onClick={() => setStatusFilter(filter)}
                className={`px-3 py-1 rounded-full border font-label text-label-sm transition-colors ${
                  statusFilter === filter
                    ? 'bg-light-primary text-light-on-primary border-light-primary'
                    : 'bg-light-surface text-light-on-surface-variant border-light-outline-variant hover:bg-light-surface-container'
                }`}
              >
                {filter === 'ALL' ? (lang === 'fr' ? 'Toutes' : 'All') : t(`statuses.${filter}`, filter)}
              </button>
            ))}
          </div>
        </div>
        {!visibleApplications.length ? (
          <div className="py-8 px-6 text-center flex flex-col items-center gap-2">
            <Icon name="work_outline" className="text-[28px] text-light-on-surface-variant" />
            <p className="font-body text-body-md text-light-on-surface-variant">
              {statusFilter === 'ALL'
                ? lang === 'fr' ? 'Aucune candidature pour le moment.' : 'No applications yet.'
                : lang === 'fr' ? 'Aucune candidature avec ce statut.' : 'No applications with this status.'}
            </p>
          </div>
        ) : (
          <div className="divide-y divide-light-outline-variant">
            {visibleApplications.map((app) => (
              <Link
                key={app.id}
                to="/student/applications"
                className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3 hover:bg-light-surface-container transition-colors"
              >
                <div>
                  <p className="font-title text-title-md text-light-on-surface">{app.opportunity_title}</p>
                  <p className="font-mono text-mono-sm text-light-on-surface-variant tabular-nums">
                    {formatDateShort(app.submitted_at, lang)}
                  </p>
                </div>
                <StatusBadge status={app.status} />
              </Link>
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
                  <div className="text-right shrink-0">
                    <span className="block font-mono text-mono-sm text-light-error tabular-nums">
                      {formatDateShort(opp.application_deadline, lang)}
                    </span>
                    <span className="block font-body text-body-xs text-light-on-surface-variant mt-1">
                      {lang === 'fr' ? `Dans ${daysUntil(opp.application_deadline)} j` : `In ${daysUntil(opp.application_deadline)} days`}
                    </span>
                  </div>
                </div>
              ))}
            </div>
          )}
        </section>
      </div>
    </div>
  )
}
