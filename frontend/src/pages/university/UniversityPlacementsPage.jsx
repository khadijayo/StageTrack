import { useEffect, useState } from 'react'
import { universityApi } from '../../api/endpoints'
import { formatDateShort, StatusBadge } from '../../components/Badges'
import { useLanguage } from '../../context/LanguageContext'

export default function UniversityPlacementsPage() {
  const { lang, t } = useLanguage()
  const [placements, setPlacements] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    universityApi
      .listPlacements()
      .then((res) => setPlacements(res?.results || res || []))
      .catch(() => setPlacements([]))
      .finally(() => setLoading(false))
  }, [])

  return (
    <div className="p-6 lg:p-8 max-w-5xl flex flex-col gap-6">
      <div>
        <h1 className="font-headline text-headline-md text-light-on-surface">
          {t('sidebar.uniPlacements')}
        </h1>
        <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
          {lang === 'fr'
            ? 'Uniquement les stages des étudiants ayant accordé leur consentement.'
            : 'Includes only students with active placement consent.'}
        </p>
      </div>

      {loading ? (
        <p className="font-body text-body-md text-light-on-surface-variant">{t('common.loading')}</p>
      ) : placements.length === 0 ? (
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-10 text-center font-body text-body-md text-light-on-surface-variant">
          {lang === 'fr' ? 'Aucun stage consenti trouvé.' : 'No consented placements found.'}
        </div>
      ) : (
        <div className="bg-light-surface border border-light-outline-variant rounded-md divide-y divide-light-outline-variant">
          {placements.map((p) => (
            <div key={p.id} className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <div>
                <p className="font-title text-title-md text-light-on-surface">
                  {p.student_name} — {p.title}
                </p>
                <p className="font-body text-body-sm text-light-on-surface-variant">
                  {p.company_name} · {formatDateShort(p.starts_on, lang)} → {formatDateShort(p.ends_on, lang)}
                </p>
              </div>
              <StatusBadge status={p.status} />
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
