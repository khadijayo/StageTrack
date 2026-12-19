import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { universityApi } from '../../api/endpoints'
import { PartnerBadge } from '../../components/Badges'
import { useLanguage } from '../../context/LanguageContext'

export default function UniversityDashboardPage() {
  const { lang, t } = useLanguage()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    universityApi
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
      <div>
        <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant">
          {t('sidebar.universityHeading')}
        </p>
        <h1 className="font-headline text-headline-md text-light-on-surface mt-1">
          {t('sidebar.dashboard')}
        </h1>
      </div>

      {/* Metrics */}
      <section className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-5">
          <p className="font-body text-body-sm text-light-on-surface-variant">
            {t('sidebar.uniPlacements')}
          </p>
          <p className="font-headline text-headline-lg text-light-on-surface tabular-nums mt-1">
            {data?.placement_summaries?.total ?? 0}
          </p>
          <p className="font-body text-body-sm text-verified-text mt-1">
            {data?.placement_summaries?.in_progress ?? 0}{' '}
            {lang === 'fr' ? 'en cours' : 'in progress'} ·{' '}
            {data?.placement_summaries?.completed ?? 0}{' '}
            {lang === 'fr' ? 'terminés' : 'completed'}
          </p>
        </div>
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-5">
          <p className="font-body text-body-sm text-light-on-surface-variant">
            {t('sidebar.recommended')}
          </p>
          <p className="font-headline text-headline-lg text-light-on-surface tabular-nums mt-1">
            {data?.recommended_opportunities?.length ?? 0}
          </p>
        </div>
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-5">
          <p className="font-body text-body-sm text-light-on-surface-variant">
            {lang === 'fr' ? 'Consentements actifs' : 'Active student consents'}
          </p>
          <p className="font-headline text-headline-lg text-light-secondary tabular-nums mt-1">
            {data?.consent_summary?.granted ?? 0}
          </p>
        </div>
      </section>

      {/* Recommended Opportunities */}
      <section className="bg-light-surface border border-light-outline-variant rounded-md overflow-hidden">
        <div className="p-5 border-b border-light-outline-variant flex items-center justify-between gap-4">
          <h2 className="font-headline text-headline-sm text-light-on-surface">
            {t('sidebar.recommended')}
          </h2>
          <Link to="/university/recommendations" className="font-label text-label-md text-light-secondary hover:underline">
            {lang === 'fr' ? 'Gérer' : 'Manage'}
          </Link>
        </div>
        {!data?.recommended_opportunities?.length ? (
          <p className="p-8 text-center font-body text-body-md text-light-on-surface-variant">
            {lang === 'fr' ? 'Aucune offre recommandée.' : 'No recommended opportunities yet.'}
          </p>
        ) : (
          <div className="divide-y divide-light-outline-variant">
            {data.recommended_opportunities.map((opp) => (
              <div key={opp.id} className="p-5 flex items-center justify-between gap-3">
                <div>
                  <p className="font-title text-title-md text-light-on-surface">{opp.title}</p>
                  <p className="font-body text-body-sm text-light-on-surface-variant">{opp.company_name}</p>
                </div>
                <span className="px-2.5 py-0.5 rounded-full bg-light-surface-container font-label text-label-sm">
                  {t(`types.${opp.opportunity_type}`)}
                </span>
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Partner Companies */}
      <section className="bg-light-surface border border-light-outline-variant rounded-md overflow-hidden">
        <div className="p-5 border-b border-light-outline-variant flex items-center justify-between gap-4">
          <h2 className="font-headline text-headline-sm text-light-on-surface">
            {t('sidebar.partners')}
          </h2>
          <Link to="/university/partners" className="font-label text-label-md text-light-secondary hover:underline">
            {lang === 'fr' ? 'Tout voir' : 'View all'}
          </Link>
        </div>
        {!data?.partner_companies?.length ? (
          <p className="p-8 text-center font-body text-body-md text-light-on-surface-variant">
            {lang === 'fr' ? 'Aucune entreprise partenaire.' : 'No partner companies yet.'}
          </p>
        ) : (
          <div className="divide-y divide-light-outline-variant">
            {data.partner_companies.map((p) => (
              <div key={p.id} className="p-5 flex items-center justify-between gap-3">
                <div>
                  <p className="font-title text-title-md text-light-on-surface">{p.company_name}</p>
                  <p className="font-body text-body-sm text-light-on-surface-variant">{p.country_name}</p>
                </div>
                <PartnerBadge />
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  )
}
