import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { companyApi } from '../../api/endpoints'
import { formatDateShort, StatusBadge } from '../../components/Badges'
import Icon from '../../components/Icon'
import { useLanguage } from '../../context/LanguageContext'

const APPLICATION_STATUSES = [
  { key: 'SUBMITTED', color: 'bg-light-primary' },
  { key: 'UNDER_REVIEW', color: 'bg-light-secondary' },
  { key: 'SHORTLISTED', color: 'bg-light-tertiary' },
  { key: 'INTERVIEW', color: 'bg-partner-text' },
  { key: 'ACCEPTED', color: 'bg-verified-text' },
  { key: 'REJECTED', color: 'bg-light-error' },
  { key: 'WITHDRAWN', color: 'bg-light-outline' },
]

function MetricCard({ label, value, detail, icon, tone = 'text-light-on-surface' }) {
  return (
    <div className="bg-light-surface border border-light-outline-variant rounded-md p-5">
      <div className="flex items-start justify-between gap-3">
        <p className="font-body text-body-sm text-light-on-surface-variant">{label}</p>
        <Icon name={icon} className={`text-[20px] ${tone}`} />
      </div>
      <p className={`font-headline text-headline-lg tabular-nums mt-2 ${tone}`}>{value}</p>
      {detail && <p className="font-body text-body-sm text-light-on-surface-variant mt-1">{detail}</p>}
    </div>
  )
}

export default function CompanyDashboardPage() {
  const { lang, t } = useLanguage()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(false)
  const [retryKey, setRetryKey] = useState(0)
  const isFrench = lang === 'fr'

  useEffect(() => {
    let active = true
    setLoading(true)
    setError(false)
    companyApi
      .getDashboard()
      .then((result) => {
        if (active) setData(result)
      })
      .catch(() => {
        if (active) {
          setData(null)
          setError(true)
        }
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
        <div className="rounded-md border border-light-error-container bg-light-error-container p-5 text-light-on-error-container">
          <p className="font-title text-title-md">
            {isFrench ? 'Impossible de charger le tableau de bord.' : 'Unable to load the dashboard.'}
          </p>
          <button
            type="button"
            onClick={() => setRetryKey((current) => current + 1)}
            className="mt-3 rounded border border-light-outline-variant bg-light-surface px-3 py-2 font-label text-label-sm text-light-on-surface hover:bg-light-surface-container"
          >
            {isFrench ? 'Réessayer' : 'Try again'}
          </button>
        </div>
      </div>
    )
  }

  const activeOffers = Array.isArray(data?.active_offers) ? data.active_offers : []
  const recentApplications = Array.isArray(data?.recent_applications) ? data.recent_applications : []
  const nearingDeadlines = Array.isArray(data?.offers_nearing_deadline)
    ? [...data.offers_nearing_deadline].sort(
        (a, b) => new Date(a.application_deadline).getTime() - new Date(b.application_deadline).getTime(),
      )
    : []
  const statusCounts = data?.applicants_by_status || {}
  const totalApplicants = Number(data?.total_applicants) || 0
  const submittedCount = Number(statusCounts.SUBMITTED) || 0
  const statusTotal = Object.values(statusCounts).reduce((sum, count) => sum + (Number(count) || 0), 0)
  const hasPipelineData = statusTotal > 0

  return (
    <div className="p-6 lg:p-8 flex flex-col gap-6 max-w-6xl">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant">
            {t('sidebar.companyHeading')}
          </p>
          <h1 className="font-headline text-headline-md text-light-on-surface mt-1">
            {t('sidebar.dashboard')}
          </h1>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link
            to="/company/applicants"
            className="inline-flex items-center gap-2 px-4 py-2 rounded border border-light-outline-variant bg-light-surface text-light-on-surface font-label text-label-md hover:bg-light-surface-container"
          >
            <Icon name="group" className="text-[18px]" />
            <span>{isFrench ? 'Voir les candidatures' : 'Review applicants'}</span>
          </Link>
          <Link
            to="/company/offers/new"
            className="inline-flex items-center gap-2 px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-md hover:bg-light-primary-container"
          >
            <Icon name="add_circle" className="text-[18px]" />
            <span>{t('sidebar.postOffer')}</span>
          </Link>
        </div>
      </div>

      <section aria-label={isFrench ? 'Statistiques' : 'Statistics'} className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4">
        <MetricCard
          label={isFrench ? 'Offres actives' : 'Active offers'}
          value={activeOffers.length}
          detail={isFrench ? 'Publiées et ouvertes' : 'Published and accepting applications'}
          icon="work_outline"
          tone="text-light-primary"
        />
        <MetricCard
          label={isFrench ? 'Total des candidatures' : 'Total applicants'}
          value={totalApplicants}
          detail={isFrench ? 'Toutes les offres' : 'Across all your offers'}
          icon="group"
          tone="text-light-secondary"
        />
        <MetricCard
          label={isFrench ? 'À examiner' : 'Awaiting review'}
          value={submittedCount}
          detail={isFrench ? 'Nouvelles candidatures' : 'Newly submitted applications'}
          icon="rate_review"
          tone="text-light-tertiary"
        />
        <MetricCard
          label={isFrench ? 'Échéances proches' : 'Upcoming deadlines'}
          value={nearingDeadlines.length}
          detail={isFrench ? 'Dans les 14 prochains jours' : 'Within the next 14 days'}
          icon="event"
          tone="text-light-tertiary"
        />
      </section>

      <section className="bg-light-surface border border-light-outline-variant rounded-md p-5">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
          <div>
            <h2 className="font-headline text-headline-sm text-light-on-surface">
              {isFrench ? 'Pipeline des candidatures' : 'Applicant pipeline'}
            </h2>
            <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
              {isFrench ? 'Répartition par statut' : 'Applicants by current status'}
            </p>
          </div>
          <Link to="/company/applicants" className="font-label text-label-md text-light-secondary hover:underline">
            {isFrench ? 'Ouvrir le pipeline' : 'Open pipeline'}
          </Link>
        </div>
        {hasPipelineData ? (
          <div className="flex flex-col gap-3">
            {APPLICATION_STATUSES.map(({ key, color }) => {
              const count = Number(statusCounts[key]) || 0
              const percentage = Math.round((count / statusTotal) * 100)
              return (
                <div key={key} className="grid grid-cols-[minmax(7rem,1fr)_2fr_auto] items-center gap-3">
                  <span className="font-body text-body-sm text-light-on-surface">{t(`statuses.${key}`, key)}</span>
                  <div
                    className="h-2.5 rounded-full bg-light-surface-container overflow-hidden"
                    role="img"
                    aria-label={`${t(`statuses.${key}`, key)}: ${count} (${percentage}%)`}
                  >
                    <div className={`h-full rounded-full ${color}`} style={{ width: `${percentage}%` }} />
                  </div>
                  <span className="font-mono text-mono-sm tabular-nums text-light-on-surface-variant">
                    {count} <span className="text-light-outline">({percentage}%)</span>
                  </span>
                </div>
              )
            })}
          </div>
        ) : (
          <p className="py-4 text-center font-body text-body-md text-light-on-surface-variant">
            {isFrench ? 'Les candidatures apparaîtront ici lorsqu’elles seront reçues.' : 'Applicant status data will appear here when applications arrive.'}
          </p>
        )}
      </section>

      <div className="grid grid-cols-1 xl:grid-cols-2 gap-6">
        <section className="bg-light-surface border border-light-outline-variant rounded-md overflow-hidden">
          <div className="p-5 border-b border-light-outline-variant flex items-center justify-between gap-4">
            <h2 className="font-headline text-headline-sm text-light-on-surface">
              {t('sidebar.manageOffers')}
            </h2>
            <Link to="/company/offers" className="font-label text-label-md text-light-secondary hover:underline">
              {isFrench ? 'Tout gérer' : 'Manage all'}
            </Link>
          </div>
          {!activeOffers.length ? (
            <div className="p-8 text-center">
              <p className="font-body text-body-md text-light-on-surface-variant">
                {isFrench ? 'Aucune offre active.' : 'No active offers yet.'}
              </p>
              <Link to="/company/offers/new" className="inline-block mt-3 font-label text-label-md text-light-secondary hover:underline">
                {isFrench ? 'Publier une offre' : 'Post an offer'}
              </Link>
            </div>
          ) : (
            <div className="divide-y divide-light-outline-variant">
              {activeOffers.slice(0, 4).map((offer) => (
                <div key={offer.id} className="p-5 flex items-center justify-between gap-3">
                  <div className="min-w-0">
                    <p className="font-title text-title-md text-light-on-surface truncate">{offer.title}</p>
                    <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
                      {t(`types.${offer.opportunity_type}`)} · {t(`modes.${offer.work_arrangement}`)} ·{' '}
                      <span className="font-mono text-mono-sm tabular-nums">
                        {formatDateShort(offer.application_deadline, lang)}
                      </span>
                    </p>
                  </div>
                  <StatusBadge status={offer.status} />
                </div>
              ))}
              {activeOffers.length > 4 && (
                <Link to="/company/offers" className="block p-4 text-center font-label text-label-sm text-light-secondary hover:underline">
                  {isFrench ? `Voir les ${activeOffers.length - 4} autres offres` : `View ${activeOffers.length - 4} more offers`}
                </Link>
              )}
            </div>
          )}
        </section>

        <section className="bg-light-surface border border-light-outline-variant rounded-md overflow-hidden">
          <div className="p-5 border-b border-light-outline-variant flex items-center justify-between gap-4">
            <div>
              <h2 className="font-headline text-headline-sm text-light-on-surface">
                {isFrench ? 'Échéances à venir' : 'Upcoming deadlines'}
              </h2>
              <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
                {isFrench ? 'Offres fermant dans les 14 jours' : 'Offers closing within 14 days'}
              </p>
            </div>
            <Link to="/company/offers" className="font-label text-label-md text-light-secondary hover:underline">
              {isFrench ? 'Gérer' : 'Manage'}
            </Link>
          </div>
          {!nearingDeadlines.length ? (
            <p className="p-8 text-center font-body text-body-md text-light-on-surface-variant">
              {isFrench ? 'Aucune échéance proche.' : 'No upcoming deadlines.'}
            </p>
          ) : (
            <div className="divide-y divide-light-outline-variant">
              {nearingDeadlines.map((offer) => {
                const daysLeft = Math.max(
                  0,
                  Math.ceil((new Date(offer.application_deadline).getTime() - Date.now()) / 86400000),
                )
                return (
                  <div key={offer.id} className="p-5 flex items-center justify-between gap-3">
                    <div className="min-w-0">
                      <p className="font-title text-title-md text-light-on-surface truncate">{offer.title}</p>
                      <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
                        {formatDateShort(offer.application_deadline, lang)}
                      </p>
                    </div>
                    <span className="shrink-0 rounded-full bg-light-tertiary-container px-2.5 py-1 font-label text-label-sm text-light-on-tertiary-container">
                      {isFrench
                        ? daysLeft === 0 ? 'Aujourd’hui' : `${daysLeft} j`
                        : daysLeft === 0 ? 'Today' : `${daysLeft}d`}
                    </span>
                  </div>
                )
              })}
            </div>
          )}
        </section>
      </div>

      <section className="bg-light-surface border border-light-outline-variant rounded-md overflow-hidden">
        <div className="p-5 border-b border-light-outline-variant flex items-center justify-between gap-4">
          <div>
            <h2 className="font-headline text-headline-sm text-light-on-surface">{t('sidebar.candidates')}</h2>
            <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
              {isFrench ? 'Les candidatures les plus récentes' : 'Your latest applications'}
            </p>
          </div>
          <Link to="/company/applicants" className="font-label text-label-md text-light-secondary hover:underline">
            {isFrench ? 'Voir le pipeline' : 'Open pipeline'}
          </Link>
        </div>
        {!recentApplications.length ? (
          <p className="p-8 text-center font-body text-body-md text-light-on-surface-variant">
            {isFrench ? 'Aucune candidature reçue.' : 'No applicants yet.'}
          </p>
        ) : (
          <div className="divide-y divide-light-outline-variant">
            {recentApplications.map((app) => (
              <div key={app.id} className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <p className="font-title text-title-md text-light-on-surface">{app.student_name}</p>
                  <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
                    {app.opportunity_title} · {formatDateShort(app.submitted_at, lang)}
                  </p>
                </div>
                <StatusBadge status={app.status} />
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  )
}
