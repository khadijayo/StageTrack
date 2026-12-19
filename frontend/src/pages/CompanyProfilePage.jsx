import { useEffect, useState } from 'react'
import { Link, useParams } from 'react-router-dom'
import { opportunitiesApi, organizationsApi } from '../api/endpoints'
import { initialsFrom, VerifiedBadge } from '../components/Badges'
import Icon from '../components/Icon'
import OpportunityCard from '../components/OpportunityCard'
import OpportunityDetailModal from '../components/OpportunityDetailModal'
import { useLanguage } from '../context/LanguageContext'
import { useTaxonomy } from '../hooks/useTaxonomy'

export default function CompanyProfilePage() {
  const { id } = useParams()
  const { t } = useLanguage()
  const { skillsMap } = useTaxonomy()

  const [company, setCompany] = useState(null)
  const [offers, setOffers] = useState([])
  const [loading, setLoading] = useState(true)
  const [selectedOppId, setSelectedOppId] = useState(null)

  useEffect(() => {
    let active = true
    setLoading(true)
    Promise.all([
      organizationsApi.getCompany(id),
      opportunitiesApi.list({ search: '' }).catch(() => ({ results: [] })),
    ])
      .then(([comp, oppRes]) => {
        if (!active) return
        setCompany(comp)
        const all = oppRes?.results || oppRes || []
        setOffers(all.filter((o) => Number(o.company) === Number(id)))
      })
      .finally(() => {
        if (active) setLoading(false)
      })
    return () => {
      active = false
    }
  }, [id])

  if (loading) {
    return (
      <div className="max-w-5xl mx-auto px-4 sm:px-6 py-12 text-center font-body text-body-md text-light-on-surface-variant">
        {t('common.loading')}
      </div>
    )
  }

  if (!company) {
    return (
      <div className="max-w-5xl mx-auto px-4 sm:px-6 py-12 text-center">
        <Link to="/companies" className="font-label text-label-lg text-light-secondary hover:underline">
          ← {t('companies.title')}
        </Link>
      </div>
    )
  }

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-10 flex flex-col gap-8">
      <Link
        to="/companies"
        className="inline-flex items-center gap-1.5 font-label text-label-md text-light-on-surface-variant hover:text-light-on-surface w-fit"
      >
        <Icon name="arrow_back" className="text-[18px]" />
        <span>{t('companies.title')}</span>
      </Link>

      <section className="bg-light-surface border border-light-outline-variant rounded-lg p-6 sm:p-8 flex flex-col gap-4">
        <div className="flex flex-wrap items-start justify-between gap-4">
          <div className="flex items-center gap-4">
            <span className="w-14 h-14 rounded-md bg-light-surface-container border border-light-outline-variant flex items-center justify-center font-headline text-headline-md text-light-on-surface">
              {initialsFrom(company.name)}
            </span>
            <div>
              <div className="flex flex-wrap items-center gap-2">
                <h1 className="font-headline text-headline-md text-light-on-surface">
                  {company.name}
                </h1>
                {company.verified && <VerifiedBadge />}
              </div>
              <p className="font-body text-body-md text-light-on-surface-variant mt-1">
                {[company.industry_name, company.city, company.country_name].filter(Boolean).join(' · ')}
              </p>
            </div>
          </div>

          {company.website && (
            <a
              href={company.website}
              target="_blank"
              rel="noreferrer"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded border border-light-outline-variant font-label text-label-md text-light-on-surface hover:bg-light-surface-container"
            >
              <span>{t('companies.website')}</span>
              <Icon name="open_in_new" className="text-[16px]" />
            </a>
          )}
        </div>

        {company.description && (
          <p className="font-body text-body-md text-light-on-surface whitespace-pre-line">
            {company.description}
          </p>
        )}
      </section>

      <section className="flex flex-col gap-4">
        <h2 className="font-headline text-headline-sm text-light-on-surface">
          {t('companies.openOffers')} ({offers.length})
        </h2>
        {offers.length === 0 ? (
          <div className="bg-light-surface border border-light-outline-variant rounded-md p-8 text-center font-body text-body-md text-light-on-surface-variant">
            {t('opportunities.emptyTitle')}
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {offers.map((opp) => (
              <OpportunityCard
                key={opp.id}
                opportunity={opp}
                onSelect={(item) => setSelectedOppId(item.id)}
                skillsMap={skillsMap}
              />
            ))}
          </div>
        )}
      </section>

      <OpportunityDetailModal
        opportunityId={selectedOppId}
        onClose={() => setSelectedOppId(null)}
        skillsMap={skillsMap}
      />
    </div>
  )
}
