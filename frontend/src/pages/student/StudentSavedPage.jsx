import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { opportunitiesApi } from '../../api/endpoints'
import Icon from '../../components/Icon'
import OpportunityDetailModal from '../../components/OpportunityDetailModal'
import { useLanguage } from '../../context/LanguageContext'
import { useTaxonomy } from '../../hooks/useTaxonomy'

export default function StudentSavedPage() {
  const { lang, t } = useLanguage()
  const { skillsMap } = useTaxonomy()
  const [saved, setSaved] = useState([])
  const [loading, setLoading] = useState(true)
  const [selectedOppId, setSelectedOppId] = useState(null)

  const load = () => {
    setLoading(true)
    opportunitiesApi
      .listSaved()
      .then((res) => setSaved(res?.results || res || []))
      .catch(() => setSaved([]))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    load()
  }, [])

  const handleRemove = async (savedId) => {
    try {
      await opportunitiesApi.removeSaved(savedId)
      setSaved((prev) => prev.filter((item) => item.id !== savedId))
    } catch {
      // ignore
    }
  }

  return (
    <div className="p-6 lg:p-8 flex flex-col gap-6 max-w-5xl">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="font-headline text-headline-md text-light-on-surface">
          {t('sidebar.saved')}
        </h1>
        <Link
          to="/opportunities"
          className="px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-md hover:bg-light-primary-container"
        >
          {t('hero.ctaExplore')}
        </Link>
      </div>

      {loading ? (
        <p className="font-body text-body-md text-light-on-surface-variant">{t('common.loading')}</p>
      ) : saved.length === 0 ? (
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-10 text-center flex flex-col items-center gap-3">
          <Icon name="bookmark_border" className="text-[32px] text-light-on-surface-variant" />
          <p className="font-body text-body-md text-light-on-surface-variant">
            {lang === 'fr' ? 'Aucune offre sauvegardée.' : 'No saved opportunities yet.'}
          </p>
        </div>
      ) : (
        <div className="bg-light-surface border border-light-outline-variant rounded-md divide-y divide-light-outline-variant">
          {saved.map((item) => {
            const opp = item.opportunity_detail
            return (
              <div key={item.id} className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div>
                  <h2 className="font-title text-title-md text-light-on-surface">
                    {opp?.title || `Opportunity #${item.opportunity}`}
                  </h2>
                  <p className="font-body text-body-sm text-light-on-surface-variant">
                    {[opp?.company_name, opp?.city, opp?.country_name].filter(Boolean).join(' · ')}
                  </p>
                </div>
                <div className="flex items-center gap-2 shrink-0">
                  <button
                    type="button"
                    onClick={() => setSelectedOppId(item.opportunity)}
                    className="px-3.5 py-1.5 rounded bg-light-primary text-light-on-primary font-label text-label-md hover:bg-light-primary-container"
                  >
                    {t('opportunities.viewDetails')}
                  </button>
                  <button
                    type="button"
                    onClick={() => handleRemove(item.id)}
                    className="px-3 py-1.5 rounded border border-light-outline-variant font-label text-label-sm text-light-on-surface-variant hover:text-light-error"
                  >
                    {t('common.delete')}
                  </button>
                </div>
              </div>
            )
          })}
        </div>
      )}

      <OpportunityDetailModal
        opportunityId={selectedOppId}
        onClose={() => setSelectedOppId(null)}
        skillsMap={skillsMap}
      />
    </div>
  )
}
