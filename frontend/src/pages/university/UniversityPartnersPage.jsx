import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { universityApi } from '../../api/endpoints'
import { formatDateShort, PartnerBadge } from '../../components/Badges'
import { useLanguage } from '../../context/LanguageContext'

export default function UniversityPartnersPage() {
  const { lang, t } = useLanguage()
  const [partners, setPartners] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    universityApi
      .listPartners()
      .then((res) => setPartners(res?.results || res || []))
      .catch(() => setPartners([]))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="p-6 lg:p-8 max-w-5xl flex flex-col gap-6">
      <h1 className="font-headline text-headline-md text-light-on-surface">
        {t('sidebar.partners')}
      </h1>

      {loading ? (
        <p className="font-body text-body-md text-light-on-surface-variant">{t('common.loading')}</p>
      ) : partners.length === 0 ? (
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-10 text-center font-body text-body-md text-light-on-surface-variant">
          {lang === 'fr' ? 'Aucune entreprise partenaire active.' : 'No active partner companies.'}
        </div>
      ) : (
        <div className="bg-light-surface border border-light-outline-variant rounded-md divide-y divide-light-outline-variant">
          {partners.map((p) => (
            <div key={p.id} className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <div className="flex items-center gap-2">
                  <Link
                    to={`/companies/${p.company}`}
                    className="font-title text-title-md text-light-on-surface hover:underline"
                  >
                    {p.company_name}
                  </Link>
                  <PartnerBadge />
                </div>
                <p className="font-body text-body-sm text-light-on-surface-variant mt-0.5">
                  {p.country_name}
                  {p.agreement_reference ? ` · Ref: ${p.agreement_reference}` : ''}
                </p>
              </div>
              <span className="font-mono text-mono-sm text-light-on-surface-variant tabular-nums">
                {p.starts_on ? `${formatDateShort(p.starts_on, lang)} → ${formatDateShort(p.ends_on, lang)}` : 'Active'}
              </span>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
