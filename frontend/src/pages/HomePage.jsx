import { useEffect, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { opportunitiesApi, organizationsApi } from '../api/endpoints'
import { initialsFrom } from '../components/Badges'
import BrandLogo from '../components/BrandLogo'
import { VerifiedBadge } from '../components/Badges'
import Icon from '../components/Icon'
import OpportunityCard from '../components/OpportunityCard'
import OpportunityDetailModal from '../components/OpportunityDetailModal'
import { useAuth } from '../context/AuthContext'
import { useLanguage } from '../context/LanguageContext'
import { useTaxonomy } from '../hooks/useTaxonomy'

export default function HomePage() {
  const { t, lang } = useLanguage()
  const { isAuthenticated, user } = useAuth()
  const { countries, skillsMap } = useTaxonomy()
  const navigate = useNavigate()

  const [query, setQuery] = useState('')
  const [country, setCountry] = useState('')
  const [oppType, setOppType] = useState('')

  const [opportunities, setOpportunities] = useState([])
  const [oppTotal, setOppTotal] = useState(0)
  const [companies, setCompanies] = useState([])
  const [compTotal, setCompTotal] = useState(0)
  const [univTotal, setUnivTotal] = useState(0)
  const [savedIds, setSavedIds] = useState({})
  const [selectedOppId, setSelectedOppId] = useState(null)
  const [offline, setOffline] = useState(false)

  useEffect(() => {
    let active = true
    Promise.all([
      opportunitiesApi.list({ page_size: 3 }),
      organizationsApi.listCompanies({ page_size: 6 }),
      organizationsApi.listUniversities({ page_size: 1 }),
    ])
      .then(([oppRes, compRes, univRes]) => {
        if (!active) return
        setOpportunities((oppRes?.results || oppRes || []).slice(0, 3))
        setOppTotal(oppRes?.count ?? (oppRes?.results || oppRes || []).length)
        setCompanies((compRes?.results || compRes || []).slice(0, 6))
        setCompTotal(compRes?.count ?? (compRes?.results || compRes || []).length)
        setUnivTotal(univRes?.count ?? (univRes?.results || univRes || []).length)
        setOffline(false)
      })
      .catch(() => {
        if (active) setOffline(true)
      })

    return () => {
      active = false
    }
  }, [])

  useEffect(() => {
    if (!isAuthenticated || user?.role !== 'STUDENT') return
    opportunitiesApi
      .listSaved()
      .then((res) => {
        const list = res?.results || res || []
        const map = {}
        list.forEach((item) => {
          map[item.opportunity] = item.id
        })
        setSavedIds(map)
      })
      .catch(() => {})
  }, [isAuthenticated, user?.role])

  const handleToggleSave = async (opp) => {
    if (!isAuthenticated || user?.role !== 'STUDENT') {
      navigate('/login')
      return
    }
    const existingSavedId = savedIds[opp.id]
    try {
      if (existingSavedId) {
        await opportunitiesApi.removeSaved(existingSavedId)
        setSavedIds((prev) => {
          const next = { ...prev }
          delete next[opp.id]
          return next
        })
      } else {
        const created = await opportunitiesApi.save(opp.id)
        setSavedIds((prev) => ({ ...prev, [opp.id]: created.id }))
      }
    } catch {
      // ignore
    }
  }

  const handleHeroSearch = (e) => {
    e.preventDefault()
    const params = new URLSearchParams()
    if (query.trim()) params.set('search', query.trim())
    if (country) params.set('country', country)
    if (oppType) params.set('opportunity_type', oppType)
    const qs = params.toString()
    navigate(qs ? `/opportunities?${qs}` : '/opportunities')
  }

  const steps = [
    { num: '01', icon: 'search', role: t('home.step1Role'), title: t('home.step1Title'), desc: t('home.step1Desc') },
    { num: '02', icon: 'send', role: t('home.step2Role'), title: t('home.step2Title'), desc: t('home.step2Desc') },
    { num: '03', icon: 'business_center', role: t('home.step3Role'), title: t('home.step3Title'), desc: t('home.step3Desc') },
    { num: '04', icon: 'school', role: t('home.step4Role'), title: t('home.step4Title'), desc: t('home.step4Desc') },
  ]

  return (
    <div>
      {/* HERO */}
      <section className="bg-hero-bg text-on-hero py-16 lg:py-20 px-4 sm:px-6 border-b border-hero-border">
        <div className="max-w-5xl mx-auto text-center flex flex-col items-center gap-6">
          <div className="brand-hero-mark bg-[#0d0d0d] rounded-xl px-5 py-2 shadow-2xl border border-white/10">
            <BrandLogo className="h-16 sm:h-20 w-auto" />
          </div>
          <span className="inline-flex items-center gap-2 px-3.5 py-1 rounded-full bg-hero-surface border border-hero-border font-label text-label-sm uppercase tracking-wider text-on-hero-muted">
            {t('hero.eyebrow')}
          </span>

          <h1 className="font-headline text-display-lg-mobile lg:text-display-lg text-on-hero text-balance max-w-3xl">
            <span>{t('hero.title1')}</span>{' '}
            <span className="text-on-hero-muted">{t('hero.title2')}</span>
          </h1>

          <p className="font-body text-body-lg text-on-hero-muted max-w-2xl text-pretty">
            {t('hero.subtitle')}
          </p>

          <div className="flex flex-wrap items-center justify-center gap-3 pt-1">
            <Link
              to="/opportunities"
              className="inline-flex items-center gap-2 px-5 py-3 rounded bg-light-surface text-light-on-surface font-label text-label-lg hover:bg-light-surface-container transition-colors duration-state-change"
            >
              <span>{t('hero.ctaExplore')}</span>
              <Icon name="arrow_forward" className="text-[18px]" />
            </Link>
            {!isAuthenticated && (
              <Link
                to="/register"
                className="inline-flex items-center gap-2 px-5 py-3 rounded bg-hero-surface border border-hero-border text-on-hero font-label text-label-lg hover:bg-light-primary-container transition-colors duration-state-change"
              >
                {t('hero.ctaJoin')}
              </Link>
            )}
          </div>

          {/* Search bar */}
          <form
            onSubmit={handleHeroSearch}
            className="w-full max-w-4xl mt-4 bg-light-surface rounded-md p-2 grid grid-cols-1 md:grid-cols-12 gap-2 shadow-lg"
          >
            <div className="md:col-span-5 relative flex items-center">
              <Icon name="search" className="text-[18px] text-light-on-surface-variant absolute left-3 pointer-events-none" />
              <input
                type="search"
                value={query}
                onChange={(e) => setQuery(e.target.value)}
                placeholder={t('hero.searchPlaceholder')}
                className="w-full pl-9 pr-3 py-2.5 rounded-sm border-0 bg-transparent text-light-on-surface placeholder:text-light-on-surface-variant font-body text-body-md focus:ring-0"
              />
            </div>
            <div className="md:col-span-3 relative flex items-center border-t md:border-t-0 md:border-l border-light-outline-variant">
              <Icon name="location_on" className="text-[18px] text-light-on-surface-variant absolute left-3 pointer-events-none" />
              <select
                value={country}
                onChange={(e) => setCountry(e.target.value)}
                className="w-full pl-9 pr-6 py-2.5 rounded-sm border-0 bg-transparent text-light-on-surface font-body text-body-md focus:ring-0"
              >
                <option value="">{t('filters.anyCountry')}</option>
                {countries.map((c) => (
                  <option key={c.id} value={c.id}>
                    {c.name}
                  </option>
                ))}
              </select>
            </div>
            <div className="md:col-span-2 relative flex items-center border-t md:border-t-0 md:border-l border-light-outline-variant">
              <select
                value={oppType}
                onChange={(e) => setOppType(e.target.value)}
                className="w-full px-3 py-2.5 rounded-sm border-0 bg-transparent text-light-on-surface font-body text-body-md focus:ring-0"
              >
                <option value="">{t('filters.anyType')}</option>
                <option value="INTERNSHIP">{t('types.INTERNSHIP')}</option>
                <option value="PFE">{t('types.PFE')}</option>
                <option value="SUMMER_INTERNSHIP">{t('types.SUMMER_INTERNSHIP')}</option>
              </select>
            </div>
            <div className="md:col-span-2">
              <button
                type="submit"
                className="w-full h-full py-2.5 px-4 rounded-sm bg-light-primary text-light-on-primary font-label text-label-lg hover:bg-light-primary-container transition-colors duration-state-change"
              >
                {t('hero.searchBtn')}
              </button>
            </div>
          </form>

          <div className="flex flex-wrap items-center justify-center gap-6 pt-2 text-on-hero-muted font-body text-body-sm">
            <span className="inline-flex items-center gap-1.5">
              <Icon name="verified" className="text-[16px]" />
              <span>{t('hero.trust1')}</span>
            </span>
            <span className="inline-flex items-center gap-1.5">
              <Icon name="public" className="text-[16px]" />
              <span>{t('hero.trust2')}</span>
            </span>
            <span className="inline-flex items-center gap-1.5">
              <Icon name="school" className="text-[16px]" />
              <span>{t('hero.trust3')}</span>
            </span>
          </div>
        </div>
      </section>

      {offline && (
        <div className="max-w-7xl mx-auto px-4 sm:px-6 pt-6">
          <div className="bg-partner-bg text-partner-text border border-light-tertiary/20 rounded-md px-4 py-3 font-body text-body-sm flex items-center gap-2">
            <Icon name="info" className="text-[18px]" />
            <span>{t('common.offlineNotice')}</span>
          </div>
        </div>
      )}

      {/* METRICS STRIP */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-10">
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-6">
          <div className="flex flex-wrap items-center gap-2 mb-5">
            <span className="px-2 py-0.5 rounded-sm bg-partner-bg text-partner-text font-label text-label-sm uppercase tracking-wider">
              {t('home.metricsEyebrow')}
            </span>
            <span className="font-body text-body-sm text-light-on-surface-variant">
              {t('home.metricsNote')}
            </span>
          </div>
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-6">
            <div>
              <p className="font-headline text-headline-lg text-light-on-surface tabular-nums">{oppTotal}</p>
              <p className="font-body text-body-sm text-light-on-surface-variant">{t('home.metricsOpps')}</p>
            </div>
            <div>
              <p className="font-headline text-headline-lg text-light-on-surface tabular-nums">{compTotal}</p>
              <p className="font-body text-body-sm text-light-on-surface-variant">{t('home.metricsCompanies')}</p>
            </div>
            <div>
              <p className="font-headline text-headline-lg text-light-on-surface tabular-nums">{univTotal}</p>
              <p className="font-body text-body-sm text-light-on-surface-variant">{t('home.metricsUnivs')}</p>
            </div>
            <div>
              <p className="font-headline text-headline-lg text-light-on-surface tabular-nums">{countries.length}</p>
              <p className="font-body text-body-sm text-light-on-surface-variant">{t('home.metricsCountries')}</p>
            </div>
          </div>
        </div>
      </section>

      {/* FEATURED OPPORTUNITIES */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-10">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-8">
          <div>
            <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant mb-2">
              {t('home.featuredEyebrow')}
            </p>
            <h2 className="font-headline text-headline-lg-mobile lg:text-headline-lg text-light-on-surface text-balance">
              {t('home.featuredTitle')}
            </h2>
            <p className="font-body text-body-md text-light-on-surface-variant mt-2 max-w-xl">
              {t('home.featuredSubtitle')}
            </p>
          </div>
          <Link
            to="/opportunities"
            className="inline-flex items-center gap-1.5 font-label text-label-lg text-light-on-surface hover:underline shrink-0"
          >
            <span>{t('home.browseAll')}</span>
            <Icon name="arrow_forward" className="text-[18px]" />
          </Link>
        </div>

        {opportunities.length === 0 ? (
          <div className="bg-light-surface border border-light-outline-variant rounded-md p-8 text-center">
            <p className="font-body text-body-md text-light-on-surface-variant">
              {lang === 'fr'
                ? 'Aucune offre publiée pour le moment.'
                : 'No published opportunities yet.'}
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 items-stretch">
            {opportunities.map((opp) => (
              <OpportunityCard
                key={opp.id}
                opportunity={opp}
                isSaved={Boolean(savedIds[opp.id])}
                onToggleSave={handleToggleSave}
                onSelect={(item) => setSelectedOppId(item.id)}
                skillsMap={skillsMap}
              />
            ))}
          </div>
        )}
      </section>

      {/* HOW STAGETRACK WORKS */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-12">
        <div className="mb-8 max-w-2xl">
          <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant mb-2">
            {t('home.howEyebrow')}
          </p>
          <h2 className="font-headline text-headline-lg-mobile lg:text-headline-lg text-light-on-surface text-balance">
            {t('home.howTitle')}
          </h2>
          <p className="font-body text-body-md text-light-on-surface-variant mt-2">
            {t('home.howSubtitle')}
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-5">
          {steps.map((s) => (
            <div
              key={s.num}
              className="bg-light-surface border border-light-outline-variant rounded-md p-5 flex flex-col gap-3"
            >
              <div className="flex items-center justify-between">
                <span className="w-9 h-9 rounded bg-light-primary text-light-on-primary flex items-center justify-center">
                  <Icon name={s.icon} className="text-[18px]" />
                </span>
                <span className="font-mono text-mono-sm text-light-on-surface-variant tabular-nums">
                  {s.num}
                </span>
              </div>
              <span className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant">
                {s.role}
              </span>
              <h3 className="font-headline text-headline-sm text-light-on-surface">{s.title}</h3>
              <p className="font-body text-body-sm text-light-on-surface-variant">{s.desc}</p>
            </div>
          ))}
        </div>
      </section>

      {/* EXPLORE WORLDWIDE */}
      {countries.length > 0 && (
        <section className="max-w-7xl mx-auto px-4 sm:px-6 py-12">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
            <div className="lg:col-span-5 flex flex-col gap-4">
              <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant">
                {t('home.worldEyebrow')}
              </p>
              <h2 className="font-headline text-headline-lg-mobile lg:text-headline-lg text-light-on-surface text-balance">
                {t('home.worldTitle')}
              </h2>
              <p className="font-body text-body-md text-light-on-surface-variant">
                {t('home.worldSubtitle')}
              </p>
            </div>

            <div className="lg:col-span-7 grid grid-cols-1 sm:grid-cols-2 gap-4">
              {countries.slice(0, 6).map((c) => (
                <Link
                  key={c.id}
                  to={`/opportunities?country=${c.id}`}
                  className="bg-light-surface border border-light-outline-variant rounded-md p-4 flex items-center justify-between hover:border-light-primary transition-colors duration-state-change"
                >
                  <div className="flex items-center gap-3">
                    <span className="w-10 h-10 rounded bg-light-surface-container flex items-center justify-center font-mono text-mono-sm text-light-on-surface">
                      {c.code || c.name.slice(0, 2).toUpperCase()}
                    </span>
                    <p className="font-title text-title-md text-light-on-surface">{c.name}</p>
                  </div>
                  <Icon name="north_east" className="text-light-on-surface-variant" />
                </Link>
              ))}
            </div>
          </div>
        </section>
      )}

      {/* COMPANIES HIRING */}
      {companies.length > 0 && (
        <section className="max-w-7xl mx-auto px-4 sm:px-6 py-12">
          <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-8">
            <div>
              <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant mb-2">
                {t('home.hiringEyebrow')}
              </p>
              <h2 className="font-headline text-headline-lg-mobile lg:text-headline-lg text-light-on-surface">
                {t('home.hiringTitle')}
              </h2>
            </div>
            <Link
              to="/companies"
              className="inline-flex items-center gap-1.5 font-label text-label-lg text-light-on-surface hover:underline"
            >
              <span>{t('home.viewAllCompanies')}</span>
              <Icon name="arrow_forward" className="text-[18px]" />
            </Link>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
            {companies.map((comp) => (
              <Link
                key={comp.id}
                to={`/companies/${comp.id}`}
                className="bg-light-surface border border-light-outline-variant rounded-md p-5 flex items-start gap-3.5 hover:border-light-primary transition-colors duration-state-change"
              >
                <span className="w-10 h-10 rounded bg-light-surface-container border border-light-outline-variant flex items-center justify-center font-headline text-title-md text-light-on-surface shrink-0">
                  {initialsFrom(comp.name)}
                </span>
                <div className="min-w-0">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="font-title text-title-md text-light-on-surface truncate">
                      {comp.name}
                    </span>
                    {comp.verified && <VerifiedBadge />}
                  </div>
                  <p className="font-body text-body-sm text-light-on-surface-variant mt-0.5 truncate">
                    {[comp.industry_name, comp.city, comp.country_name].filter(Boolean).join(' · ')}
                  </p>
                </div>
              </Link>
            ))}
          </div>
        </section>
      )}

      {/* BOTTOM CTA */}
      {!isAuthenticated && (
        <section className="max-w-7xl mx-auto px-4 sm:px-6 py-12">
          <div className="bg-hero-bg text-on-hero rounded-lg p-8 sm:p-12 text-center flex flex-col items-center gap-5 border border-hero-border">
            <h2 className="font-headline text-headline-lg-mobile lg:text-headline-lg text-on-hero text-balance max-w-2xl">
              {t('home.ctaTitle')}
            </h2>
            <p className="font-body text-body-md text-on-hero-muted max-w-xl">
              {t('home.ctaSubtitle')}
            </p>
            <div className="flex flex-col sm:flex-row flex-wrap items-center justify-center gap-4 pt-2 w-full">
              <Link
                to="/register?role=STUDENT"
                className="w-full sm:w-auto inline-flex items-center justify-center gap-2.5 px-6 py-3.5 rounded bg-light-surface text-light-on-surface font-label text-label-lg hover:bg-light-surface-container"
              >
                <Icon name="school" />
                <span>{t('home.joinStudent')}</span>
              </Link>
              <Link
                to="/register?role=COMPANY"
                className="w-full sm:w-auto inline-flex items-center justify-center gap-2.5 px-6 py-3.5 rounded bg-hero-surface border border-hero-border text-on-hero font-label text-label-lg hover:bg-light-primary-container"
              >
                <Icon name="apartment" />
                <span>{t('home.joinCompany')}</span>
              </Link>
              <Link
                to="/register?role=UNIVERSITY"
                className="w-full sm:w-auto inline-flex items-center justify-center gap-2.5 px-6 py-3.5 rounded bg-hero-surface border border-hero-border text-on-hero font-label text-label-lg hover:bg-light-primary-container"
              >
                <Icon name="account_balance" />
                <span>{t('home.joinUniversity')}</span>
              </Link>
            </div>
          </div>
        </section>
      )}

      <OpportunityDetailModal
        opportunityId={selectedOppId}
        onClose={() => setSelectedOppId(null)}
        skillsMap={skillsMap}
      />
    </div>
  )
}
