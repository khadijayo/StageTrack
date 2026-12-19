import { useEffect, useState } from 'react'
import { organizationsApi, studentApi } from '../../api/endpoints'
import { formatDateShort, StatusBadge } from '../../components/Badges'
import { useLanguage } from '../../context/LanguageContext'

export default function StudentPlacementsPage() {
  const { lang, t } = useLanguage()
  const [placements, setPlacements] = useState([])
  const [consents, setConsents] = useState([])
  const [universities, setUniversities] = useState([])
  const [selectedUni, setSelectedUni] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([
      studentApi.getPlacements().catch(() => ({ results: [] })),
      studentApi.getConsents().catch(() => ({ results: [] })),
      organizationsApi.listUniversities().catch(() => ({ results: [] })),
    ]).then(([pl, co, unis]) => {
      setPlacements(pl?.results || pl || [])
      setConsents(co?.results || co || [])
      setUniversities(unis?.results || unis || [])
    })
  }, [])

  const handleGrantConsent = async (e) => {
    e.preventDefault()
    if (!selectedUni) return
    setError('')
    try {
      const created = await studentApi.grantConsent({
        university: Number(selectedUni),
        scope: 'PLACEMENT',
        granted: true,
        policy_version: 'v1',
      })
      setConsents((prev) => [created, ...prev])
      setSelectedUni('')
    } catch (err) {
      setError(err.message)
    }
  }

  const handleRevoke = async (id) => {
    try {
      const updated = await studentApi.revokeConsent(id)
      setConsents((prev) => prev.map((c) => (c.id === id ? updated : c)))
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="p-6 lg:p-8 max-w-5xl flex flex-col gap-6">
      <h1 className="font-headline text-headline-md text-light-on-surface">
        {t('sidebar.placements')}
      </h1>

      {error && (
        <div className="px-3 py-2 rounded bg-light-error-container text-light-on-error-container font-body text-body-sm">
          {error}
        </div>
      )}

      {/* Placements */}
      <section className="bg-light-surface border border-light-outline-variant rounded-md overflow-hidden">
        <div className="p-5 border-b border-light-outline-variant">
          <h2 className="font-headline text-headline-sm text-light-on-surface">
            {lang === 'fr' ? 'Mes stages enregistrés' : 'My placement records'}
          </h2>
        </div>
        {placements.length === 0 ? (
          <p className="p-6 font-body text-body-sm text-light-on-surface-variant text-center">
            {lang === 'fr' ? 'Aucun stage enregistré.' : 'No placement records yet.'}
          </p>
        ) : (
          <div className="divide-y divide-light-outline-variant">
            {placements.map((p) => (
              <div key={p.id} className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                <div>
                  <p className="font-title text-title-md text-light-on-surface">{p.title}</p>
                  <p className="font-body text-body-sm text-light-on-surface-variant">
                    {p.company_name} · {formatDateShort(p.starts_on, lang)} → {formatDateShort(p.ends_on, lang)}
                  </p>
                </div>
                <StatusBadge status={p.status} />
              </div>
            ))}
          </div>
        )}
      </section>

      {/* Consents */}
      <section className="bg-light-surface border border-light-outline-variant rounded-md p-6 flex flex-col gap-4">
        <div>
          <h2 className="font-headline text-headline-sm text-light-on-surface">
            {lang === 'fr' ? 'Consentement de partage universitaire' : 'University placement sharing consent'}
          </h2>
          <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
            {lang === 'fr'
              ? 'Autorisez votre université à consulter l’avancement de vos stages.'
              : 'Allow your university to view your placement progress records.'}
          </p>
        </div>

        <form onSubmit={handleGrantConsent} className="flex flex-wrap gap-3">
          <select
            value={selectedUni}
            onChange={(e) => setSelectedUni(e.target.value)}
            className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md min-w-[240px]"
          >
            <option value="">{t('auth.university')}</option>
            {universities.map((u) => (
              <option key={u.id} value={u.id}>
                {u.name}
              </option>
            ))}
          </select>
          <button
            type="submit"
            className="px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-md"
          >
            {lang === 'fr' ? 'Accorder le consentement' : 'Grant consent'}
          </button>
        </form>

        <div className="divide-y divide-light-outline-variant">
          {consents.map((c) => (
            <div key={c.id} className="py-3 flex items-center justify-between gap-4">
              <div>
                <p className="font-title text-title-md text-light-on-surface">
                  University #{c.university} · {c.scope}
                </p>
                <p className="font-mono text-mono-sm text-light-on-surface-variant">
                  {c.granted ? (lang === 'fr' ? 'Actif' : 'Granted') : (lang === 'fr' ? 'Révoqué' : 'Revoked')}
                </p>
              </div>
              {c.granted && (
                <button
                  type="button"
                  onClick={() => handleRevoke(c.id)}
                  className="px-3 py-1.5 rounded border border-light-outline-variant font-label text-label-sm text-light-error hover:bg-light-error-container"
                >
                  {lang === 'fr' ? 'Révoquer' : 'Revoke'}
                </button>
              )}
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}
