import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { organizationsApi } from '../api/endpoints'
import { initialsFrom, VerifiedBadge } from '../components/Badges'
import Icon from '../components/Icon'
import { useLanguage } from '../context/LanguageContext'
import { useTaxonomy } from '../hooks/useTaxonomy'

export default function CompaniesPage() {
  const { t } = useLanguage()
  const { countries, industries } = useTaxonomy()

  const [search, setSearch] = useState('')
  const [country, setCountry] = useState('')
  const [industry, setIndustry] = useState('')
  const [verifiedOnly, setVerifiedOnly] = useState('')

  const [companies, setCompanies] = useState([])
  const [count, setCount] = useState(0)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    let active = true
    setLoading(true)
    const params = {}
    if (search.trim()) params.search = search.trim()
    if (country) params.country = country
    if (industry) params.industry = industry
    if (verifiedOnly) params.verified = verifiedOnly

    organizationsApi
      .listCompanies(params)
      .then((res) => {
        if (!active) return
        const list = res?.results || res || []
        setCompanies(list)
        setCount(res?.count ?? list.length)
      })
      .catch(() => {
        if (!active) return
        setCompanies([])
        setCount(0)
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [search, country, industry, verifiedOnly])

  const clearFilters = () => {
    setSearch('')
    setCountry('')
    setIndustry('')
    setVerifiedOnly('')
  }

  return (
    <div>
      <section className="bg-light-surface border-b border-light-outline-variant py-10 px-4 sm:px-6">
        <div className="max-w-7xl mx-auto">
          <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant mb-2">
            {t('companies.eyebrow')}
          </p>
          <h1 className="font-headline text-headline-lg-mobile lg:text-headline-lg text-light-on-surface">
            {t('companies.title')}
          </h1>
          <p className="font-body text-body-md text-light-on-surface-variant mt-2 max-w-2xl">
            {t('companies.subtitle')}
          </p>
        </div>
      </section>

      <section className="max-w-7xl mx-auto px-4 sm:px-6 py-8">
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-4 mb-6 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-3">
          <div className="relative flex items-center">
            <Icon
              name="search"
              className="text-[18px] text-light-on-surface-variant absolute left-3 pointer-events-none"
            />
            <input
              type="search"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder={t('companies.searchPlaceholder')}
              className="w-full pl-9 pr-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
            />
          </div>

          <select
            value={country}
            onChange={(e) => setCountry(e.target.value)}
            className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
          >
            <option value="">{t('filters.anyCountry')}</option>
            {countries.map((c) => (
              <option key={c.id} value={c.id}>
                {c.name}
              </option>
            ))}
          </select>

          <select
            value={industry}
            onChange={(e) => setIndustry(e.target.value)}
            className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
          >
            <option value="">{t('filters.anyIndustry')}</option>
            {industries.map((ind) => (
              <option key={ind.id} value={ind.id}>
                {ind.name}
              </option>
            ))}
          </select>

          <select
            value={verifiedOnly}
            onChange={(e) => setVerifiedOnly(e.target.value)}
            className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
          >
            <option value="">{t('filters.anyStatus')}</option>
            <option value="true">{t('filters.verifiedOnly')}</option>
          </select>

          <div className="flex items-center justify-between px-2">
            <span className="font-mono text-mono-sm text-light-on-surface-variant tabular-nums">
              {count} {t('companies.countLabel')}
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
          <p className="font-body text-body-md text-light-on-surface-variant py-12 text-center">
            {t('common.loading')}
          </p>
        ) : companies.length === 0 ? (
          <div className="bg-light-surface border border-light-outline-variant rounded-md p-12 text-center flex flex-col items-center gap-3">
            <Icon name="apartment" className="text-[32px] text-light-on-surface-variant" />
            <h3 className="font-headline text-headline-sm text-light-on-surface">
              {t('companies.emptyTitle')}
            </h3>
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
            {companies.map((c) => (
              <article
                key={c.id}
                className="bg-light-surface border border-light-outline-variant rounded-md p-6 flex flex-col justify-between gap-4 shadow-sm hover:border-light-outline transition-colors duration-state-change"
              >
                <div className="flex flex-col gap-3">
                  <div className="flex items-start gap-3">
                    <span className="w-11 h-11 rounded bg-light-surface-container border border-light-outline-variant flex items-center justify-center font-headline text-title-md text-light-on-surface shrink-0">
                      {initialsFrom(c.name)}
                    </span>
                    <div className="min-w-0">
                      <div className="flex flex-wrap items-center gap-2">
                        <h2 className="font-title text-title-md text-light-on-surface truncate">
                          {c.name}
                        </h2>
                        {c.verified && <VerifiedBadge />}
                      </div>
                      <p className="font-body text-body-sm text-light-on-surface-variant mt-0.5">
                        {[c.industry_name, c.city, c.country_name].filter(Boolean).join(' · ')}
                      </p>
                    </div>
                  </div>
                  <p className="font-body text-body-sm text-light-on-surface-variant line-clamp-3">
                    {c.description || '—'}
                  </p>
                </div>

                <div className="pt-3 border-t border-light-outline-variant flex items-center justify-between gap-2">
                  <span className="font-mono text-mono-sm text-light-on-surface-variant">
                    {c.size || '—'}
                  </span>
                  <Link
                    to={`/companies/${c.id}`}
                    className="px-3.5 py-1.5 rounded bg-light-primary text-light-on-primary font-label text-label-md hover:bg-light-primary-container"
                  >
                    {t('companies.viewProfile')}
                  </Link>
                </div>
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  )
}
