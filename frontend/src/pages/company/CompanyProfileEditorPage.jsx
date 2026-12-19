import { useEffect, useState } from 'react'
import { companyApi } from '../../api/endpoints'
import Icon from '../../components/Icon'
import { useLanguage } from '../../context/LanguageContext'
import { useTaxonomy } from '../../hooks/useTaxonomy'

export default function CompanyProfileEditorPage() {
  const { lang, t } = useLanguage()
  const { countries, industries } = useTaxonomy()
  const [profile, setProfile] = useState(null)
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    companyApi
      .getMe()
      .then(setProfile)
      .catch((err) => setError(err.message))
  }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSaving(true)
    setError('')
    setMessage('')
    try {
      const updated = await companyApi.updateMe({
        name: profile.name,
        description: profile.description || '',
        website: profile.website || '',
        country: profile.country,
        city: profile.city || '',
        industry: profile.industry || null,
        size: profile.size || '',
      })
      setProfile(updated)
      setMessage(lang === 'fr' ? 'Profil entreprise mis à jour.' : 'Company profile updated.')
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  if (!profile) {
    return (
      <div className="p-8 font-body text-body-md text-light-on-surface-variant">
        {error || t('common.loading')}
      </div>
    )
  }

  return (
    <div className="p-6 lg:p-8 max-w-3xl flex flex-col gap-6">
      <h1 className="font-headline text-headline-md text-light-on-surface">
        {t('sidebar.companyProfile')}
      </h1>

      {message && (
        <div className="px-4 py-2.5 rounded bg-verified-bg text-verified-text font-body text-body-sm flex items-center gap-2">
          <Icon name="check_circle" className="text-[18px]" />
          <span>{message}</span>
        </div>
      )}
      {error && (
        <div className="px-4 py-2.5 rounded bg-light-error-container text-light-on-error-container font-body text-body-sm">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="bg-light-surface border border-light-outline-variant rounded-md p-6 flex flex-col gap-4">
        <div className="flex flex-col gap-1.5">
          <label className="font-label text-label-md">{t('auth.orgName')}</label>
          <input
            type="text"
            required
            value={profile.name || ''}
            onChange={(e) => setProfile({ ...profile, name: e.target.value })}
            className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
          />
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="flex flex-col gap-1.5">
            <label className="font-label text-label-md">{t('auth.country')}</label>
            <select
              value={profile.country || ''}
              onChange={(e) => setProfile({ ...profile, country: Number(e.target.value) })}
              className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
            >
              {countries.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
          </div>
          <div className="flex flex-col gap-1.5">
            <label className="font-label text-label-md">{t('auth.city')}</label>
            <input
              type="text"
              value={profile.city || ''}
              onChange={(e) => setProfile({ ...profile, city: e.target.value })}
              className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
            />
          </div>
          <div className="flex flex-col gap-1.5">
            <label className="font-label text-label-md">{t('filters.anyIndustry')}</label>
            <select
              value={profile.industry || ''}
              onChange={(e) => setProfile({ ...profile, industry: e.target.value ? Number(e.target.value) : null })}
              className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
            >
              <option value="">—</option>
              {industries.map((ind) => (
                <option key={ind.id} value={ind.id}>
                  {ind.name}
                </option>
              ))}
            </select>
          </div>
          <div className="flex flex-col gap-1.5">
            <label className="font-label text-label-md">{lang === 'fr' ? 'Taille' : 'Company size'}</label>
            <select
              value={profile.size || ''}
              onChange={(e) => setProfile({ ...profile, size: e.target.value })}
              className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
            >
              <option value="">—</option>
              <option value="MICRO">1–10</option>
              <option value="SMALL">11–50</option>
              <option value="MEDIUM">51–250</option>
              <option value="LARGE">251+</option>
            </select>
          </div>
        </div>

        <div className="flex flex-col gap-1.5">
          <label className="font-label text-label-md">{t('companies.website')}</label>
          <input
            type="url"
            value={profile.website || ''}
            onChange={(e) => setProfile({ ...profile, website: e.target.value })}
            className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
          />
        </div>

        <div className="flex flex-col gap-1.5">
          <label className="font-label text-label-md">Description</label>
          <textarea
            rows={4}
            value={profile.description || ''}
            onChange={(e) => setProfile({ ...profile, description: e.target.value })}
            className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
          />
        </div>

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={saving}
            className="px-5 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-lg hover:bg-light-primary-container"
          >
            {saving ? t('common.loading') : t('common.save')}
          </button>
        </div>
      </form>
    </div>
  )
}
