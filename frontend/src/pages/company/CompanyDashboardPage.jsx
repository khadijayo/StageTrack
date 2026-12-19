import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { companyApi } from '../../api/endpoints'
import { formatDateShort, StatusBadge } from '../../components/Badges'
import Icon from '../../components/Icon'
import { useLanguage } from '../../context/LanguageContext'

export default function CompanyDashboardPage() {
  const { lang, t } = useLanguage()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    companyApi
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
        <Link
          to="/company/offers/new"
          className="inline-flex items-center gap-2 px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-md hover:bg-light-primary-container"
        >
          <Icon name="add_circle" className="text-[18px]" />
          <span>{t('sidebar.postOffer')}</span>
        </Link>
      </div>

      {/* Metrics */}
      <section className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-5">
          <p className="font-body text-body-sm text-light-on-surface-variant">
            {lang === 'fr' ? 'Offres actives' : 'Active offers'}
          </p>
          <p className="font-headline text-headline-lg text-light-on-surface tabular-nums mt-1">
            {data?.active_offers?.length || 0}
          </p>
        </div>
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-5">
          <p className="font-body text-body-sm text-light-on-surface-variant">
            {lang === 'fr' ? 'Total candidatures' : 'Total applicants'}
          </p>
          <p className="font-headline text-headline-lg text-light-secondary tabular-nums mt-1">
            {data?.total_applicants || 0}
          </p>
        </div>
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-5">
          <p className="font-body text-body-sm text-light-on-surface-variant">
            {lang === 'fr' ? 'Échéances proches' : 'Nearing deadline'}
          </p>
          <p className="font-headline text-headline-lg text-light-tertiary tabular-nums mt-1">
            {data?.offers_nearing_deadline?.length || 0}
          </p>
        </div>
      </section>

      {/* Active Offers */}
      <section className="bg-light-surface border border-light-outline-variant rounded-md overflow-hidden">
        <div className="p-5 border-b border-light-outline-variant flex items-center justify-between gap-4">
          <h2 className="font-headline text-headline-sm text-light-on-surface">
            {t('sidebar.manageOffers')}
          </h2>
          <Link to="/company/offers" className="font-label text-label-md text-light-secondary hover:underline">
            {lang === 'fr' ? 'Tout gérer' : 'Manage all'}
          </Link>
        </div>
        {!data?.active_offers?.length ? (
          <p className="p-8 text-center font-body text-body-md text-light-on-surface-variant">
            {lang === 'fr' ? 'Aucune offre active.' : 'No active offers yet.'}
          </p>
        ) : (
          <div className="divide-y divide-light-outline-variant">
            {data.active_offers.map((offer) => (
              <div key={offer.id} className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <p className="font-title text-title-md text-light-on-surface">{offer.title}</p>
                  <p className="font-body text-body-sm text-light-on-surface-variant">
                    {t(`types.${offer.opportunity_type}`)} · {t(`modes.${offer.work_arrangement}`)} ·{' '}
                    <span className="font-mono text-mono-sm tabular-nums">
                      {formatDateShort(offer.application_deadline, lang)}
                    </span>
                  </p>
                </div>
                <StatusBadge status={offer.status} />
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Recent Applications */}
      <section className="bg-light-surface border border-light-outline-variant rounded-md overflow-hidden">
        <div className="p-5 border-b border-light-outline-variant flex items-center justify-between gap-4">
          <h2 className="font-headline text-headline-sm text-light-on-surface">
            {t('sidebar.candidates')}
          </h2>
          <Link to="/company/applicants" className="font-label text-label-md text-light-secondary hover:underline">
            {lang === 'fr' ? 'Voir le pipeline' : 'Open pipeline'}
          </Link>
        </div>
        {!data?.recent_applications?.length ? (
          <p className="p-8 text-center font-body text-body-md text-light-on-surface-variant">
            {lang === 'fr' ? 'Aucune candidature reçue.' : 'No applicants yet.'}
          </p>
        ) : (
          <div className="divide-y divide-light-outline-variant">
            {data.recent_applications.map((app) => (
              <div key={app.id} className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <p className="font-title text-title-md text-light-on-surface">{app.student_name}</p>
                  <p className="font-body text-body-sm text-light-on-surface-variant">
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
