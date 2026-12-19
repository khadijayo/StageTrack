import { useEffect, useState } from 'react'
import { useNavigate, useSearchParams } from 'react-router-dom'
import { opportunitiesApi, organizationsApi } from '../api/endpoints'
import { initialsFrom, VerifiedBadge } from '../components/Badges'
import Icon from '../components/Icon'
import OpportunityCard from '../components/OpportunityCard'
import OpportunityDetailModal from '../components/OpportunityDetailModal'
import { useAuth } from '../context/AuthContext'
import { useLanguage } from '../context/LanguageContext'
import { useTaxonomy } from '../hooks/useTaxonomy'

export default function OpportunitiesPage() {
  const { lang, t } = useLanguage()
  const { isAuthenticated, user } = useAuth()
  const { countries, skillsMap } = useTaxonomy()
  const [searchParams, setSearchParams] = useSearchParams()
  const navigate = useNavigate()

  const [search, setSearch] = useState(searchParams.get('search') || '')
  const [country, setCountry] = useState(searchParams.get('country') || '')
  const [oppType, setOppType] = useState(searchParams.get('opportunity_type') || '')
  const [arrangement, setArrangement] = useState(searchParams.get('work_arrangement') || '')

  const [items, setItems] = useState([])
  const [count, setCount] = useState(0)
  const [loading, setLoading] = useState(true)
  const [universities, setUniversities] = useState([])
  const [savedIds, setSavedIds] = useState({})
  const [selectedOppId, setSelectedOppId] = useState(null)
  const [loadError, setLoadError] = useState('')
  const [debouncedSearch, setDebouncedSearch] = useState(search)
  const [retryKey, setRetryKey] = useState(0)

  useEffect(() => {
    const timer = window.setTimeout(() => setDebouncedSearch(search), 350)
    return () => window.clearTimeout(timer)
  }, [search])

  useEffect(() => {
    let active = true
    setLoading(true)
    setLoadError('')
    const params = {}
    if (debouncedSearch.trim()) params.search = debouncedSearch.trim()
    if (country) params.country = country
    if (oppType) params.opportunity_type = oppType
    if (arrangement) params.work_arrangement = arrangement

    opportunitiesApi
      .list(params)
      .then((res) => {
        if (!active) return
        const list = res?.results || res || []
        setItems(list)
        setCount(res?.count ?? list.length)
      })
      .catch(() => {
        if (!active) return
        setItems([])
        setCount(0)
        setLoadError(t('common.offlineNotice'))
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [debouncedSearch, country, oppType, arrangement, retryKey, t])

  useEffect(() => {
    organizationsApi
      .listUniversities()
      .then((res) => setUniversities(res?.results || res || []))
      .catch(() => {})
  }, [])

  useEffect(() => {
    if (!isAuthenticated || user?.role !== 'STUDENT') return
    opportunitiesApi
      .listSaved()
      .then((res) => {
        const list = res?.results || res || []
        const map = {}
        list.forEach((s) => {
          map[s.opportunity] = s.id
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
    const savedId = savedIds[opp.id]
    try {
      if (savedId) {
        await opportunitiesApi.removeSaved(savedId)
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

  const clearFilters = () => {
    setSearch('')
    setCountry('')
    setOppType('')
    setArrangement('')
    setSearchParams({})
  }

  return (
    <div>
      {/* PAGE HEADER */}
      <section className="bg-light-surface border-b border-light-outline-variant py-10 px-4 sm:px-6">
        <div className="max-w-7xl mx-auto flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div>
            <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant mb-2">
              {t('opportunities.eyebrow')}
            </p>
            <h1 className="font-headline text-headline-lg-mobile lg:text-headline-lg text-light-on-surface">
              {t('opportunities.title')}
            </h1>
            <p className="font-body text-body-md text-light-on-surface-variant mt-2 max-w-2xl">
              {t('opportunities.subtitle')}
            </p>
          </div>
          <a
            href="#institutions"
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded border border-light-outline-variant bg-light-surface-container-low hover:bg-light-surface-container font-label text-label-lg text-light-on-surface shrink-0"
          >
            <Icon name="school" className="text-[18px]" />
            <span>{t('opportunities.jumpInst')}</span>
          </a>
        </div>
      </section>

      {/* FILTERS + GRID */}
      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-8">
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-4 sm:p-5 mb-6 flex flex-col gap-4">
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
            <div className="lg:col-span-2 relative flex items-center">
              <Icon
                name="search"
                className="text-[18px] text-light-on-surface-variant absolute left-3 pointer-events-none"
              />
              <input
                type="search"
                value={search}
                onChange={(e) => setSearch(e.target.value)}
                placeholder={t('hero.searchPlaceholder')}
                className="w-full pl-9 pr-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md text-light-on-surface"
              />
            </div>

            <select
              value={country}
              onChange={(e) => setCountry(e.target.value)}
              className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md text-light-on-surface"
            >
              <option value="">{t('filters.anyCountry')}</option>
              {countries.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>

            <select
              value={oppType}
              onChange={(e) => setOppType(e.target.value)}
              className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md text-light-on-surface"
            >
              <option value="">{t('filters.anyType')}</option>
              <option value="INTERNSHIP">{t('types.INTERNSHIP')}</option>
              <option value="PFE">{t('types.PFE')}</option>
              <option value="SUMMER_INTERNSHIP">{t('types.SUMMER_INTERNSHIP')}</option>
            </select>

            <select
              value={arrangement}
              onChange={(e) => setArrangement(e.target.value)}
              className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md text-light-on-surface"
            >
              <option value="">{t('filters.anyMode')}</option>
              <option value="ON_SITE">{t('modes.ON_SITE')}</option>
              <option value="HYBRID">{t('modes.HYBRID')}</option>
              <option value="REMOTE">{t('modes.REMOTE')}</option>
            </select>
          </div>

          <div className="flex items-center justify-between pt-2 border-t border-light-outline-variant">
            <span className="font-mono text-mono-sm text-light-on-surface-variant tabular-nums">
              {count} {t('opportunities.countLabel')}
            </span>
            <button
              type="button"
              onClick={clearFilters}
              className="font-label text-label-md text-light-on-surface hover:underline"
            >
              {t('filters.clear')}
            </button>
          </div>
        </div>

        {loading ? (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6" aria-label={t('common.loading')}>
            {[1, 2, 3].map((item) => (
              <div key={item} className="bg-light-surface border border-light-outline-variant rounded-md p-6 animate-pulse">
                <div className="flex items-center gap-3 mb-5">
                  <div className="w-10 h-10 rounded skeleton-block" />
                  <div className="flex-1 space-y-2">
                    <div className="h-3 w-2/3 rounded skeleton-block" />
                    <div className="h-2.5 w-1/2 rounded skeleton-block" />
                  </div>
                </div>
                <div className="h-5 w-4/5 rounded skeleton-block mb-3" />
                <div className="h-3 w-full rounded skeleton-block mb-2" />
                <div className="h-3 w-3/4 rounded skeleton-block" />
                <div className="mt-6 pt-4 border-t border-light-outline-variant flex justify-between">
                  <div className="h-3 w-20 rounded skeleton-block" />
                  <div className="h-8 w-24 rounded skeleton-block" />
                </div>
              </div>
            ))}
          </div>
        ) : loadError ? (
          <div role="alert" className="bg-light-error-container border border-light-error/20 rounded-md p-8 text-center flex flex-col items-center gap-3">
            <Icon name="cloud_off" className="text-[32px] text-light-on-error-container" />
            <h3 className="font-headline text-headline-sm text-light-on-error-container">
              {lang === 'fr' ? 'Impossible de charger les offres' : 'Unable to load opportunities'}
            </h3>
            <p className="font-body text-body-sm text-light-on-error-container">{loadError}</p>
            <button type="button" onClick={() => setRetryKey((value) => value + 1)} className="px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-lg">
              {lang === 'fr' ? 'Réessayer' : 'Try again'}
            </button>
          </div>
        ) : items.length === 0 ? (
          <div className="bg-light-surface border border-light-outline-variant rounded-md p-12 text-center flex flex-col items-center gap-3">
            <Icon name="work_outline" className="text-[32px] text-light-on-surface-variant" />
            <h3 className="font-headline text-headline-sm text-light-on-surface">
              {t('opportunities.emptyTitle')}
            </h3>
            <p className="font-body text-body-sm text-light-on-surface-variant">
              {t('opportunities.emptyDesc')}
            </p>
            <button
              type="button"
              onClick={clearFilters}
              className="px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-lg"
            >
              {t('filters.clear')}
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6 items-stretch">
            {items.map((opp) => (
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

      {/* INSTITUTIONS */}
      <section id="institutions" className="max-w-7xl mx-auto px-4 sm:px-6 py-10 border-t border-light-outline-variant">
        <div className="mb-6">
          <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant mb-2">
            {t('opportunities.institutionsEyebrow')}
          </p>
          <h2 className="font-headline text-headline-md text-light-on-surface">
            {t('opportunities.institutionsTitle')}
          </h2>
          <p className="font-body text-body-md text-light-on-surface-variant mt-1">
            {t('opportunities.institutionsSubtitle')}
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {universities.map((u) => (
            <div
              key={u.id}
              className="bg-light-surface border border-light-outline-variant rounded-md p-5 flex items-start gap-3.5"
            >
              <span className="w-10 h-10 rounded bg-light-surface-container border border-light-outline-variant flex items-center justify-center font-headline text-title-md text-light-on-surface shrink-0">
                {initialsFrom(u.name)}
              </span>
              <div className="min-w-0">
                <div className="flex flex-wrap items-center gap-2">
                  <h3 className="font-title text-title-md text-light-on-surface truncate">{u.name}</h3>
                  {u.verified && <VerifiedBadge />}
                </div>
                <p className="font-body text-body-sm text-light-on-surface-variant mt-0.5">
                  {[u.city, u.country_name].filter(Boolean).join(', ')}
                </p>
                {u.website && (
                  <a
                    href={u.website}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-block font-label text-label-sm text-light-secondary hover:underline mt-2"
                  >
                    {u.website}
                  </a>
                )}
              </div>
            </div>
          ))}
        </div>
      </section>

      <OpportunityDetailModal
        opportunityId={selectedOppId}
        onClose={() => setSelectedOppId(null)}
        skillsMap={skillsMap}
      />
    </div>
  )
}
