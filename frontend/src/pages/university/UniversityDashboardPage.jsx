import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { universityApi } from '../../api/endpoints'
import { formatDateShort, PartnerBadge } from '../../components/Badges'
import { useLanguage } from '../../context/LanguageContext'
import { useAuth } from '../../context/AuthContext'

export default function UniversityDashboardPage() {
  const { lang, t } = useLanguage()
  const { user } = useAuth()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(false)
  const [attempt, setAttempt] = useState(0)

  useEffect(() => {
    setLoading(true)
    setError(false)
    universityApi
      .getDashboard()
      .then(setData)
      .catch(() => {
        setData(null)
        setError(true)
      })
      .finally(() => setLoading(false))
  }, [attempt])

  const placements = data?.placement_summaries || {}
  const consents = data?.consent_summary || {}
  const recommendations = data?.recommended_opportunities || []
  const partners = data?.partner_companies || []
  const placementTotal = Number(placements.total) || 0
  const inProgress = Number(placements.in_progress) || 0
  const completed = Number(placements.completed) || 0
  const granted = Number(consents.granted) || 0
  const revoked = Number(consents.revoked) || 0
  const consentTotal = granted + revoked
  const grantedPercent = consentTotal ? (granted / consentTotal) * 100 : 0
  const upcomingAgreements = partners
    .filter((partner) => {
      if (!partner.ends_on) return false
      const endDate = new Date(partner.ends_on)
      return !Number.isNaN(endDate.getTime()) && endDate >= new Date(new Date().toDateString())
    })
    .sort((a, b) => new Date(a.ends_on) - new Date(b.ends_on))
    .slice(0, 4)

  if (loading) {
    return (
      <div className="p-8 font-body text-body-md text-light-on-surface-variant" role="status">
        {t('common.loading')}
      </div>
    )
  }

  if (error || !data) {
    return (
      <div className="p-6 lg:p-8 max-w-6xl">
        <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant">
          {t('sidebar.universityHeading')}
        </p>
        <h1 className="font-headline text-headline-md text-light-on-surface mt-1">
          {t('sidebar.dashboard')}
        </h1>
        <div className="mt-6 rounded-md border border-light-error-container bg-light-surface p-6" role="alert">
          <p className="font-title text-title-md text-light-on-surface">
            {lang === 'fr' ? 'Le tableau de bord est indisponible.' : 'The dashboard is unavailable.'}
          </p>
          <p className="mt-1 font-body text-body-sm text-light-on-surface-variant">
            {lang === 'fr'
              ? 'Impossible de charger vos données pour le moment. Veuillez réessayer.'
              : 'Your dashboard data could not be loaded. Please try again.'}
          </p>
          <button
            type="button"
            onClick={() => setAttempt((value) => value + 1)}
            className="mt-4 rounded bg-light-primary px-4 py-2 font-label text-label-md text-light-on-primary hover:bg-light-primary-container"
          >
            {lang === 'fr' ? 'Réessayer' : 'Try again'}
          </button>
        </div>
      </div>
    )
  }

  const quickActions = [
    { to: '/university/placements', label: lang === 'fr' ? 'Voir les stages' : 'View placements' },
    { to: '/university/recommendations', label: lang === 'fr' ? 'Gérer les recommandations' : 'Manage recommendations' },
    { to: '/university/partners', label: lang === 'fr' ? 'Voir les partenaires' : 'View partners' },
  ]

  return (
    <div className="p-6 lg:p-8 flex flex-col gap-6 max-w-6xl">
      <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4">
        <div>
          <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant">
            {t('sidebar.universityHeading')}
          </p>
          <h1 className="font-headline text-headline-md text-light-on-surface mt-1">
            {t('sidebar.dashboard')}
          </h1>
        </div>
        <nav aria-label={lang === 'fr' ? 'Actions rapides' : 'Quick actions'} className="flex flex-wrap gap-2">
          {quickActions.map((action, index) => (
            <Link
              key={action.to}
              to={action.to}
              className={`rounded px-3 py-2 font-label text-label-sm transition-colors ${
                index === 0
                  ? 'bg-light-primary text-light-on-primary hover:bg-light-primary-container'
                  : 'border border-light-outline-variant bg-light-surface text-light-secondary hover:bg-light-surface-container'
              }`}
            >
              {action.label}
            </Link>
          ))}
        </nav>
      </div>

      {(!user?.university_verified || user?.university_representative_status !== 'VERIFIED') && (
        <div
          role="status"
          className="rounded border border-light-outline-variant bg-light-surface-container p-4 font-body text-body-sm text-light-on-surface"
        >
          {lang === 'fr'
            ? 'Votre université et votre affiliation doivent être vérifiées avant de publier des annonces, recommander ou valider des opportunités.'
            : 'Your university and representative affiliation must be verified before you can publish announcements, recommend, or validate opportunities.'}
        </div>
      )}

      {/* Metrics */}
      <section
        aria-label={lang === 'fr' ? 'Indicateurs' : 'Key statistics'}
        className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-4 gap-4"
      >
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-5">
          <p className="font-body text-body-sm text-light-on-surface-variant">{t('sidebar.uniPlacements')}</p>
          <p className="font-headline text-headline-lg text-light-on-surface tabular-nums mt-1">{placementTotal}</p>
          <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
            {inProgress} {lang === 'fr' ? 'en cours' : 'in progress'} · {completed} {lang === 'fr' ? 'terminés' : 'completed'}
          </p>
        </div>
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-5">
          <p className="font-body text-body-sm text-light-on-surface-variant">{t('sidebar.recommended')}</p>
          <p className="font-headline text-headline-lg text-light-secondary tabular-nums mt-1">{recommendations.length}</p>
          <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
            {lang === 'fr' ? 'Offres ouvertes recommandées' : 'Open recommended opportunities'}
          </p>
        </div>
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-5">
          <p className="font-body text-body-sm text-light-on-surface-variant">{t('sidebar.partners')}</p>
          <p className="font-headline text-headline-lg text-light-on-surface tabular-nums mt-1">{partners.length}</p>
          <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
            {lang === 'fr' ? 'Entreprises partenaires actives' : 'Active partner companies'}
          </p>
        </div>
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-5">
          <p className="font-body text-body-sm text-light-on-surface-variant">
            {lang === 'fr' ? 'Consentements actifs' : 'Active student consents'}
          </p>
          <p className="font-headline text-headline-lg text-light-secondary tabular-nums mt-1">{granted}</p>
          <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
            {revoked} {lang === 'fr' ? 'révoqués' : 'revoked'}
          </p>
        </div>
      </section>

      <section aria-label={lang === 'fr' ? 'Répartition des données' : 'Data breakdown'} className="grid grid-cols-1 lg:grid-cols-2 gap-4">
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-5">
          <h2 className="font-headline text-headline-sm text-light-on-surface">
            {lang === 'fr' ? 'État des stages consentis' : 'Consented placement status'}
          </h2>
          <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
            {lang === 'fr' ? 'Répartition des stages visibles par votre établissement.' : 'Breakdown of placements visible to your university.'}
          </p>
          {placementTotal === 0 ? (
            <p className="mt-5 rounded bg-light-surface-container p-4 font-body text-body-sm text-light-on-surface-variant">
              {lang === 'fr' ? 'Aucun stage consenti à afficher.' : 'No consented placements to display.'}
            </p>
          ) : (
            <div className="mt-5 space-y-4">
              {[
                { label: lang === 'fr' ? 'En cours' : 'In progress', value: inProgress, color: 'bg-light-secondary' },
                { label: lang === 'fr' ? 'Terminés' : 'Completed', value: completed, color: 'bg-verified-text' },
              ].map((item) => (
                <div key={item.label}>
                  <div className="mb-1 flex justify-between gap-3 font-body text-body-sm">
                    <span className="text-light-on-surface-variant">{item.label}</span>
                    <span className="tabular-nums text-light-on-surface">{item.value} / {placementTotal}</span>
                  </div>
                  <div
                    className="h-2 overflow-hidden rounded-full bg-light-surface-container"
                    role="progressbar"
                    aria-label={item.label}
                    aria-valuemin="0"
                    aria-valuemax={placementTotal}
                    aria-valuenow={Math.min(item.value, placementTotal)}
                  >
                    <div className={`h-full rounded-full ${item.color}`} style={{ width: `${Math.min(100, (item.value / placementTotal) * 100)}%` }} />
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>

        <div className="bg-light-surface border border-light-outline-variant rounded-md p-5">
          <h2 className="font-headline text-headline-sm text-light-on-surface">
            {lang === 'fr' ? 'Consentements étudiants' : 'Student consents'}
          </h2>
          <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
            {lang === 'fr' ? 'Consentements accordés et révoqués pour votre établissement.' : 'Consents granted and revoked for your university.'}
          </p>
          <div className="mt-4 flex flex-wrap items-center gap-5">
            <svg
              viewBox="0 0 100 100"
              className="h-28 w-28 shrink-0"
              role="img"
              aria-label={consentTotal
                ? `${granted} ${lang === 'fr' ? 'accordés sur' : 'granted out of'} ${consentTotal}`
                : lang === 'fr' ? 'Aucun consentement enregistré' : 'No consents recorded'}
            >
              <circle cx="50" cy="50" r="38" fill="none" stroke="currentColor" strokeWidth="12" className="text-light-surface-container" />
              {consentTotal > 0 && (
                <circle
                  cx="50"
                  cy="50"
                  r="38"
                  fill="none"
                  stroke="currentColor"
                  strokeWidth="12"
                  strokeDasharray={`${(grantedPercent / 100) * 238.76} 238.76`}
                  strokeLinecap="round"
                  transform="rotate(-90 50 50)"
                  className="text-light-secondary"
                />
              )}
              <text x="50" y="54" textAnchor="middle" className="fill-current font-label text-[14px] text-light-on-surface">
                {consentTotal ? `${Math.round(grantedPercent)}%` : '—'}
              </text>
            </svg>
            <div className="space-y-3 font-body text-body-sm">
              <p className="flex items-center gap-2 text-light-on-surface">
                <span className="h-2.5 w-2.5 rounded-full bg-light-secondary" />
                {lang === 'fr' ? 'Accordés' : 'Granted'} <strong className="tabular-nums">{granted}</strong>
              </p>
              <p className="flex items-center gap-2 text-light-on-surface">
                <span className="h-2.5 w-2.5 rounded-full bg-light-surface-container" />
                {lang === 'fr' ? 'Révoqués' : 'Revoked'} <strong className="tabular-nums">{revoked}</strong>
              </p>
              {!consentTotal && (
                <p className="text-light-on-surface-variant">
                  {lang === 'fr' ? 'Aucun consentement enregistré.' : 'No consents recorded yet.'}
                </p>
              )}
            </div>
          </div>
        </div>
      </section>

      <section className="bg-light-surface border border-light-outline-variant rounded-md overflow-hidden">
        <div className="p-5 border-b border-light-outline-variant flex items-center justify-between gap-4">
          <div>
            <h2 className="font-headline text-headline-sm text-light-on-surface">
              {lang === 'fr' ? 'Échéances des partenariats' : 'Partner agreement deadlines'}
            </h2>
            <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
              {lang === 'fr' ? 'Dates de fin renseignées pour vos partenariats actifs.' : 'End dates recorded for your active partnerships.'}
            </p>
          </div>
          <Link to="/university/partners" className="shrink-0 font-label text-label-md text-light-secondary hover:underline">
            {lang === 'fr' ? 'Tout voir' : 'View all'}
          </Link>
        </div>
        {upcomingAgreements.length === 0 ? (
          <p className="p-6 text-center font-body text-body-sm text-light-on-surface-variant">
            {lang === 'fr' ? 'Aucune échéance à venir renseignée.' : 'No upcoming agreement end dates recorded.'}
          </p>
        ) : (
          <div className="divide-y divide-light-outline-variant">
            {upcomingAgreements.map((partner) => (
              <div key={partner.id} className="p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                <div>
                  <p className="font-title text-title-md text-light-on-surface">{partner.company_name}</p>
                  <p className="font-body text-body-sm text-light-on-surface-variant">{partner.country_name}</p>
                </div>
                <p className="font-body text-body-sm text-light-on-surface">
                  {lang === 'fr' ? 'Fin le' : 'Ends'} <span className="font-label tabular-nums">{formatDateShort(partner.ends_on, lang)}</span>
                </p>
              </div>
            ))}
          </div>
        )}
      </section>

      <section className="bg-light-surface border border-light-outline-variant rounded-md overflow-hidden">
        <div className="p-5 border-b border-light-outline-variant flex items-center justify-between gap-4">
          <h2 className="font-headline text-headline-sm text-light-on-surface">{t('sidebar.recommended')}</h2>
          <Link to="/university/recommendations" className="font-label text-label-md text-light-secondary hover:underline">
            {lang === 'fr' ? 'Gérer' : 'Manage'}
          </Link>
        </div>
        {!recommendations.length ? (
          <p className="p-8 text-center font-body text-body-md text-light-on-surface-variant">
            {lang === 'fr' ? 'Aucune offre recommandée.' : 'No recommended opportunities yet.'}
          </p>
        ) : (
          <div className="divide-y divide-light-outline-variant">
            {recommendations.map((opp) => (
              <div key={opp.id} className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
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

      <section className="bg-light-surface border border-light-outline-variant rounded-md overflow-hidden">
        <div className="p-5 border-b border-light-outline-variant flex items-center justify-between gap-4">
          <h2 className="font-headline text-headline-sm text-light-on-surface">{t('sidebar.partners')}</h2>
          <Link to="/university/partners" className="font-label text-label-md text-light-secondary hover:underline">
            {lang === 'fr' ? 'Tout voir' : 'View all'}
          </Link>
        </div>
        {!partners.length ? (
          <p className="p-8 text-center font-body text-body-md text-light-on-surface-variant">
            {lang === 'fr' ? 'Aucune entreprise partenaire.' : 'No partner companies yet.'}
          </p>
        ) : (
          <div className="divide-y divide-light-outline-variant">
            {partners.map((partner) => (
              <div key={partner.id} className="p-5 flex items-center justify-between gap-3">
                <div>
                  <p className="font-title text-title-md text-light-on-surface">{partner.company_name}</p>
                  <p className="font-body text-body-sm text-light-on-surface-variant">{partner.country_name}</p>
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
