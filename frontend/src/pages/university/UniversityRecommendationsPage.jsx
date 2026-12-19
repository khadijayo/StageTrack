import { useEffect, useState } from 'react'
import { opportunitiesApi, universityApi } from '../../api/endpoints'
import { useLanguage } from '../../context/LanguageContext'

export default function UniversityRecommendationsPage() {
  const { lang, t } = useLanguage()
  const [recs, setRecs] = useState([])
  const [opportunities, setOpportunities] = useState([])
  const [selectedOpp, setSelectedOpp] = useState('')
  const [note, setNote] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([
      universityApi.listRecommendations().catch(() => ({ results: [] })),
      opportunitiesApi.list({ page_size: 50 }).catch(() => ({ results: [] })),
    ]).then(([r, o]) => {
      setRecs(r?.results || r || [])
      setOpportunities(o?.results || o || [])
    })
  }, [])

  const handleCreate = async (e) => {
    e.preventDefault()
    if (!selectedOpp) return
    setError('')
    try {
      const created = await universityApi.createRecommendation({
        opportunity: Number(selectedOpp),
        note,
      })
      setRecs((prev) => [created, ...prev])
      setSelectedOpp('')
      setNote('')
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="p-6 lg:p-8 max-w-5xl flex flex-col gap-6">
      <h1 className="font-headline text-headline-md text-light-on-surface">
        {t('sidebar.recommended')}
      </h1>

      <form onSubmit={handleCreate} className="bg-light-surface border border-light-outline-variant rounded-md p-5 flex flex-col sm:flex-row gap-3">
        <select
          value={selectedOpp}
          onChange={(e) => setSelectedOpp(e.target.value)}
          className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md flex-1"
        >
          <option value="">{lang === 'fr' ? 'Choisir une offre publiée...' : 'Select a published opportunity...'}</option>
          {opportunities.map((o) => (
            <option key={o.id} value={o.id}>
              {o.title} — {o.company_name}
            </option>
          ))}
        </select>
        <input
          type="text"
          value={note}
          onChange={(e) => setNote(e.target.value)}
          placeholder={lang === 'fr' ? 'Note pour les étudiants (optionnel)' : 'Note for students (optional)'}
          className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md flex-1"
        />
        <button
          type="submit"
          className="px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-md"
        >
          {lang === 'fr' ? 'Recommander' : 'Recommend'}
        </button>
      </form>

      {error && (
        <div className="px-3 py-2 rounded bg-light-error-container text-light-on-error-container font-body text-body-sm">
          {error}
        </div>
      )}

      <div className="bg-light-surface border border-light-outline-variant rounded-md divide-y divide-light-outline-variant">
        {recs.length === 0 ? (
          <p className="p-8 text-center font-body text-body-md text-light-on-surface-variant">
            {lang === 'fr' ? 'Aucune recommandation pour le moment.' : 'No recommendations yet.'}
          </p>
        ) : (
          recs.map((rec) => (
            <div key={rec.id} className="p-5">
              <p className="font-title text-title-md text-light-on-surface">
                {rec.opportunity_detail?.title || `Opportunity #${rec.opportunity}`}
              </p>
              <p className="font-body text-body-sm text-light-on-surface-variant">
                {rec.opportunity_detail?.company_name}
              </p>
              {rec.note && (
                <p className="font-body text-body-sm text-light-secondary mt-1">{rec.note}</p>
              )}
            </div>
          ))
        )}
      </div>
    </div>
  )
}
