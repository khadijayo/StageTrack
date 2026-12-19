import { useEffect, useState } from 'react'
import { useLocation, useNavigate } from 'react-router-dom'
import { companyApi } from '../../api/endpoints'
import { formatDateShort, StatusBadge } from '../../components/Badges'
import Icon from '../../components/Icon'
import { useLanguage } from '../../context/LanguageContext'
import { useTaxonomy } from '../../hooks/useTaxonomy'

const EMPTY_FORM = {
  title: '',
  description: '',
  opportunity_type: 'INTERNSHIP',
  status: 'PUBLISHED',
  work_arrangement: 'HYBRID',
  applicant_scope: 'BOTH',
  country: '',
  city: '',
  positions: 1,
  duration_weeks: 12,
  application_deadline: '',
  responsibilities: '',
  required_qualifications: '',
  required_skills: [],
}

export default function CompanyOffersPage() {
  const { lang, t } = useLanguage()
  const { countries, skills } = useTaxonomy()
  const location = useLocation()
  const navigate = useNavigate()

  const isCreateRoute = location.pathname.endsWith('/new')
  const [offers, setOffers] = useState([])
  const [loading, setLoading] = useState(true)
  const [showForm, setShowForm] = useState(isCreateRoute)
  const [editingId, setEditingId] = useState(null)
  const [form, setForm] = useState(EMPTY_FORM)
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    setShowForm(isCreateRoute)
    if (isCreateRoute) {
      setEditingId(null)
      setForm(EMPTY_FORM)
    }
  }, [isCreateRoute])

  const load = () => {
    setLoading(true)
    companyApi
      .listOffers()
      .then((res) => setOffers(res?.results || res || []))
      .catch((err) => setError(err.message))
      .finally(() => setLoading(false))
  }

  useEffect(() => {
    load()
  }, [])

  const startEdit = (offer) => {
    setEditingId(offer.id)
    setForm({
      title: offer.title || '',
      description: offer.description || '',
      opportunity_type: offer.opportunity_type || 'INTERNSHIP',
      status: offer.status || 'DRAFT',
      work_arrangement: offer.work_arrangement || 'HYBRID',
      applicant_scope: offer.applicant_scope || 'BOTH',
      country: offer.country || '',
      city: offer.city || '',
      positions: offer.positions || 1,
      duration_weeks: offer.duration_weeks || '',
      application_deadline: offer.application_deadline ? offer.application_deadline.slice(0, 16) : '',
      responsibilities: offer.responsibilities || '',
      required_qualifications: offer.required_qualifications || '',
      required_skills: offer.required_skills || [],
    })
    setShowForm(true)
  }

  const toggleSkill = (id) => {
    setForm((prev) => ({
      ...prev,
      required_skills: prev.required_skills.includes(id)
        ? prev.required_skills.filter((s) => s !== id)
        : [...prev.required_skills, id],
    }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setSaving(true)
    setError('')
    try {
      const payload = {
        ...form,
        country: Number(form.country),
        positions: Number(form.positions) || 1,
        duration_weeks: form.duration_weeks ? Number(form.duration_weeks) : null,
        application_deadline: new Date(form.application_deadline).toISOString(),
      }
      if (editingId) {
        await companyApi.updateOffer(editingId, payload)
      } else {
        await companyApi.createOffer(payload)
      }
      setShowForm(false)
      setEditingId(null)
      setForm(EMPTY_FORM)
      if (isCreateRoute) navigate('/company/offers')
      load()
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const handleDelete = async (id) => {
    try {
      await companyApi.deleteOffer(id)
      setOffers((prev) => prev.filter((o) => o.id !== id))
    } catch (err) {
      setError(err.message)
    }
  }

  return (
    <div className="p-6 lg:p-8 max-w-5xl flex flex-col gap-6">
      <div className="flex flex-wrap items-center justify-between gap-4">
        <h1 className="font-headline text-headline-md text-light-on-surface">
          {showForm ? t('sidebar.postOffer') : t('sidebar.manageOffers')}
        </h1>
        <button
          type="button"
          onClick={() => {
            setShowForm((s) => !s)
            setEditingId(null)
            setForm(EMPTY_FORM)
          }}
          className="px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-md hover:bg-light-primary-container"
        >
          {showForm ? t('common.cancel') : t('sidebar.postOffer')}
        </button>
      </div>

      {error && (
        <div className="px-4 py-2.5 rounded bg-light-error-container text-light-on-error-container font-body text-body-sm flex items-center gap-2">
          <Icon name="error" className="text-[18px]" />
          <span>{error}</span>
        </div>
      )}

      {showForm && (
        <form onSubmit={handleSubmit} className="bg-light-surface border border-light-outline-variant rounded-md p-6 flex flex-col gap-4">
          <div className="flex flex-col gap-1.5">
            <label className="font-label text-label-md">{lang === 'fr' ? 'Titre du poste' : 'Offer title'}</label>
            <input
              type="text"
              required
              value={form.title}
              onChange={(e) => setForm({ ...form, title: e.target.value })}
              className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
            />
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="flex flex-col gap-1.5">
              <label className="font-label text-label-md">{lang === 'fr' ? 'Type' : 'Type'}</label>
              <select
                value={form.opportunity_type}
                onChange={(e) => setForm({ ...form, opportunity_type: e.target.value })}
                className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
              >
                <option value="INTERNSHIP">{t('types.INTERNSHIP')}</option>
                <option value="PFE">{t('types.PFE')}</option>
                <option value="SUMMER_INTERNSHIP">{t('types.SUMMER_INTERNSHIP')}</option>
              </select>
            </div>
            <div className="flex flex-col gap-1.5">
              <label className="font-label text-label-md">{lang === 'fr' ? 'Mode' : 'Arrangement'}</label>
              <select
                value={form.work_arrangement}
                onChange={(e) => setForm({ ...form, work_arrangement: e.target.value })}
                className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
              >
                <option value="ON_SITE">{t('modes.ON_SITE')}</option>
                <option value="HYBRID">{t('modes.HYBRID')}</option>
                <option value="REMOTE">{t('modes.REMOTE')}</option>
              </select>
            </div>
            <div className="flex flex-col gap-1.5">
              <label className="font-label text-label-md">{lang === 'fr' ? 'Statut' : 'Status'}</label>
              <select
                value={form.status}
                onChange={(e) => setForm({ ...form, status: e.target.value })}
                className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
              >
                <option value="DRAFT">{t('statuses.DRAFT')}</option>
                <option value="PUBLISHED">{t('statuses.PUBLISHED')}</option>
                <option value="CLOSED">{t('statuses.CLOSED')}</option>
              </select>
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="flex flex-col gap-1.5">
              <label className="font-label text-label-md">{t('auth.country')}</label>
              <select
                required
                value={form.country}
                onChange={(e) => setForm({ ...form, country: e.target.value })}
                className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
              >
                <option value="">—</option>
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
                value={form.city}
                onChange={(e) => setForm({ ...form, city: e.target.value })}
                className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
              />
            </div>
            <div className="flex flex-col gap-1.5">
              <label className="font-label text-label-md">{t('opportunities.deadlineLabel')}</label>
              <input
                type="datetime-local"
                required
                value={form.application_deadline}
                onChange={(e) => setForm({ ...form, application_deadline: e.target.value })}
                className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
              />
            </div>
          </div>

          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <div className="flex flex-col gap-1.5">
              <label className="font-label text-label-md">{lang === 'fr' ? 'Public cible' : 'Applicant scope'}</label>
              <select
                value={form.applicant_scope}
                onChange={(e) => setForm({ ...form, applicant_scope: e.target.value })}
                className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
              >
                <option value="BOTH">{t('scopes.BOTH')}</option>
                <option value="LOCAL">{t('scopes.LOCAL')}</option>
                <option value="INTERNATIONAL">{t('scopes.INTERNATIONAL')}</option>
              </select>
            </div>
            <div className="flex flex-col gap-1.5">
              <label className="font-label text-label-md">{t('opportunities.positionsLabel')}</label>
              <input
                type="number"
                min={1}
                value={form.positions}
                onChange={(e) => setForm({ ...form, positions: e.target.value })}
                className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
              />
            </div>
            <div className="flex flex-col gap-1.5">
              <label className="font-label text-label-md">
                {t('opportunities.durationLabel')} ({t('opportunities.weeksUnit')})
              </label>
              <input
                type="number"
                min={1}
                value={form.duration_weeks}
                onChange={(e) => setForm({ ...form, duration_weeks: e.target.value })}
                className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
              />
            </div>
          </div>

          <div className="flex flex-col gap-1.5">
            <label className="font-label text-label-md">Description</label>
            <textarea
              rows={3}
              required
              value={form.description}
              onChange={(e) => setForm({ ...form, description: e.target.value })}
              className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
            />
          </div>

          {skills.length > 0 && (
            <div className="flex flex-col gap-2">
              <label className="font-label text-label-md">{lang === 'fr' ? 'Compétences requises' : 'Required skills'}</label>
              <div className="flex flex-wrap gap-2">
                {skills.map((sk) => {
                  const active = form.required_skills.includes(sk.id)
                  return (
                    <button
                      key={sk.id}
                      type="button"
                      onClick={() => toggleSkill(sk.id)}
                      className={`px-3 py-1 rounded-full font-label text-label-sm border ${
                        active
                          ? 'bg-light-primary text-light-on-primary border-light-primary'
                          : 'bg-light-surface-container text-light-on-surface border-light-outline-variant'
                      }`}
                    >
                      {sk.name}
                    </button>
                  )
                })}
              </div>
            </div>
          )}

          <div className="flex justify-end gap-3 pt-2">
            <button
              type="submit"
              disabled={saving}
              className="px-5 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-lg hover:bg-light-primary-container"
            >
              {saving ? t('common.loading') : t('common.save')}
            </button>
          </div>
        </form>
      )}

      {/* List */}
      {loading ? (
        <p className="font-body text-body-md text-light-on-surface-variant">{t('common.loading')}</p>
      ) : offers.length === 0 ? (
        <div className="bg-light-surface border border-light-outline-variant rounded-md p-10 text-center font-body text-body-md text-light-on-surface-variant">
          {lang === 'fr' ? 'Aucune offre créée pour le moment.' : 'No offers created yet.'}
        </div>
      ) : (
        <div className="bg-light-surface border border-light-outline-variant rounded-md divide-y divide-light-outline-variant">
          {offers.map((offer) => (
            <div key={offer.id} className="p-5 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <div>
                <div className="flex flex-wrap items-center gap-2">
                  <h2 className="font-title text-title-md text-light-on-surface">{offer.title}</h2>
                  <StatusBadge status={offer.status} />
                </div>
                <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
                  {t(`types.${offer.opportunity_type}`)} · {t(`modes.${offer.work_arrangement}`)} ·{' '}
                  {formatDateShort(offer.application_deadline, lang)}
                </p>
              </div>

              <div className="flex items-center gap-2 shrink-0">
                <button
                  type="button"
                  onClick={() => startEdit(offer)}
                  className="px-3 py-1.5 rounded border border-light-outline-variant font-label text-label-sm hover:bg-light-surface-container"
                >
                  {t('common.edit')}
                </button>
                <button
                  type="button"
                  onClick={() => handleDelete(offer.id)}
                  className="px-3 py-1.5 rounded border border-light-outline-variant font-label text-label-sm text-light-error hover:bg-light-error-container"
                >
                  {t('common.delete')}
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
