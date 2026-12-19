import { useEffect, useState } from 'react'
import { organizationsApi, studentApi } from '../../api/endpoints'
import Icon from '../../components/Icon'
import { useLanguage } from '../../context/LanguageContext'
import { useTaxonomy } from '../../hooks/useTaxonomy'

export default function StudentProfilePage() {
  const { lang, t } = useLanguage()
  const { countries, degrees, specialties, skills } = useTaxonomy()

  const [profile, setProfile] = useState(null)
  const [universities, setUniversities] = useState([])
  const [projects, setProjects] = useState([])
  const [experiences, setExperiences] = useState([])

  const [newProject, setNewProject] = useState({ title: '', description: '', url: '' })
  const [newExp, setNewExp] = useState({ title: '', organization_name: '', description: '' })

  const [saving, setSaving] = useState(false)
  const [cvUploading, setCvUploading] = useState(false)
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')

  useEffect(() => {
    Promise.all([
      studentApi.getMe(),
      studentApi.getProjects(),
      studentApi.getExperiences(),
      organizationsApi.listUniversities().catch(() => ({ results: [] })),
    ])
      .then(([me, proj, exp, unis]) => {
        setProfile(me)
        setProjects(proj?.results || proj || [])
        setExperiences(exp?.results || exp || [])
        setUniversities(unis?.results || unis || [])
      })
      .catch((err) => setError(err.message))
  }, [])

  const handleSaveProfile = async (e) => {
    e.preventDefault()
    setSaving(true)
    setError('')
    setMessage('')
    try {
      const payload = {
        phone: profile.phone || '',
        city: profile.city || '',
        country: profile.country || null,
        country_name: profile.country_name || '',
        university: profile.university || null,
        university_name: profile.university_name || '',
        degree_level: profile.degree_level || null,
        degree_level_name: profile.degree_level_name || '',
        specialty: profile.specialty || null,
        specialty_name: profile.specialty_name || '',
        academic_year: profile.academic_year || '',
        graduation_year: profile.graduation_year ? Number(profile.graduation_year) : null,
        github_url: profile.github_url || '',
        linkedin_url: profile.linkedin_url || '',
        portfolio_url: profile.portfolio_url || '',
        visibility: profile.visibility || 'PRIVATE',
        skills: profile.skills || [],
      }
      const updated = await studentApi.updateMe(payload)
      setProfile(updated)
      setMessage(lang === 'fr' ? 'Profil enregistré.' : 'Profile saved.')
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  const handleCVChange = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    setCvUploading(true)
    setError('')
    try {
      const res = await studentApi.uploadCV(file)
      setProfile((p) => ({ ...p, cv: res.cv }))
      setMessage(lang === 'fr' ? 'CV PDF mis à jour.' : 'PDF CV uploaded.')
    } catch (err) {
      setError(err.message)
    } finally {
      setCvUploading(false)
    }
  }

  const toggleSkill = (skillId) => {
    setProfile((prev) => {
      const current = prev.skills || []
      const exists = current.includes(skillId)
      return {
        ...prev,
        skills: exists ? current.filter((id) => id !== skillId) : [...current, skillId],
      }
    })
  }

  const handleAddProject = async (e) => {
    e.preventDefault()
    if (!newProject.title.trim()) return
    try {
      const created = await studentApi.createProject(newProject)
      setProjects((prev) => [created, ...prev])
      setNewProject({ title: '', description: '', url: '' })
    } catch (err) {
      setError(err.message)
    }
  }

  const handleDeleteProject = async (id) => {
    try {
      await studentApi.deleteProject(id)
      setProjects((prev) => prev.filter((p) => p.id !== id))
    } catch (err) {
      setError(err.message)
    }
  }

  const handleAddExp = async (e) => {
    e.preventDefault()
    if (!newExp.title.trim() || !newExp.organization_name.trim()) return
    try {
      const created = await studentApi.createExperience(newExp)
      setExperiences((prev) => [created, ...prev])
      setNewExp({ title: '', organization_name: '', description: '' })
    } catch (err) {
      setError(err.message)
    }
  }

  const handleDeleteExp = async (id) => {
    try {
      await studentApi.deleteExperience(id)
      setExperiences((prev) => prev.filter((ex) => ex.id !== id))
    } catch (err) {
      setError(err.message)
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
    <div className="p-6 lg:p-8 max-w-4xl flex flex-col gap-8">
      <h1 className="font-headline text-headline-md text-light-on-surface">
        {t('sidebar.profile')}
      </h1>

      {message && (
        <div className="px-4 py-2.5 rounded bg-verified-bg text-verified-text font-body text-body-sm flex items-center gap-2">
          <Icon name="check_circle" className="text-[18px]" />
          <span>{message}</span>
        </div>
      )}
      {error && (
        <div className="px-4 py-2.5 rounded bg-light-error-container text-light-on-error-container font-body text-body-sm flex items-center gap-2">
          <Icon name="error" className="text-[18px]" />
          <span>{error}</span>
        </div>
      )}

      {/* CV Upload */}
      <section className="bg-light-surface border border-light-outline-variant rounded-md p-6 flex flex-wrap items-center justify-between gap-4">
        <div>
          <h2 className="font-headline text-headline-sm text-light-on-surface">
            {lang === 'fr' ? 'CV (PDF, max 10 Mo)' : 'Resume / CV (PDF, max 10 MB)'}
          </h2>
          <p className="font-body text-body-sm text-light-on-surface-variant mt-1">
            {profile.cv ? (
              <a href={profile.cv} target="_blank" rel="noreferrer" className="text-light-secondary hover:underline">
                {lang === 'fr' ? 'Voir le CV actuel' : 'View current CV'}
              </a>
            ) : lang === 'fr' ? (
              'Aucun CV importé pour le moment.'
            ) : (
              'No CV uploaded yet.'
            )}
          </p>
        </div>
        <label className="cursor-pointer px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-md hover:bg-light-primary-container">
          {cvUploading ? t('common.loading') : lang === 'fr' ? 'Importer un PDF' : 'Upload PDF'}
          <input type="file" accept=".pdf,application/pdf" onChange={handleCVChange} className="hidden" />
        </label>
      </section>

      {/* Main Profile Form */}
      <form onSubmit={handleSaveProfile} className="bg-light-surface border border-light-outline-variant rounded-md p-6 flex flex-col gap-5">
        <h2 className="font-headline text-headline-sm text-light-on-surface">
          {lang === 'fr' ? 'Parcours académique & coordonnées' : 'Academic & contact details'}
        </h2>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="flex flex-col gap-1.5">
            <label className="font-label text-label-md">{t('auth.country')}</label>
            <input
              type="text"
              list="profile-countries"
              value={profile.country_name || countries.find((c) => c.id === profile.country)?.name || ''}
              onChange={(e) => {
                const match = countries.find((c) => c.name.toLowerCase() === e.target.value.trim().toLowerCase())
                setProfile({ ...profile, country_name: e.target.value, country: match?.id || null })
              }}
              className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
            />
            <datalist id="profile-countries">
              {countries.map((c) => (
                <option key={c.id} value={c.name} />
              ))}
            </datalist>
          </div>
          <div className="flex flex-col gap-1.5">
            <label className="font-label text-label-md">{t('auth.city')}</label>
            <input
              type="text"
              value={profile.city || ''}
              onChange={(e) => setProfile({ ...profile, city: e.target.value })}
              placeholder={lang === 'fr' ? 'Saisir votre ville' : 'Enter your city'}
              className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
            />
          </div>
          <div className="flex flex-col gap-1.5">
            <label className="font-label text-label-md">{t('auth.university')}</label>
            <input
              type="text"
              list="profile-universities"
              value={profile.university_name || universities.find((u) => u.id === profile.university)?.name || ''}
              onChange={(e) => {
                const match = universities.find((u) => u.name.toLowerCase() === e.target.value.trim().toLowerCase())
                setProfile({ ...profile, university_name: e.target.value, university: match?.id || null })
              }}
              className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
            />
            <datalist id="profile-universities">
              {universities.map((u) => (
                <option key={u.id} value={u.name} />
              ))}
            </datalist>
          </div>
          <div className="flex flex-col gap-1.5">
            <label className="font-label text-label-md">{t('auth.degree')}</label>
            <input
              type="text"
              list="profile-degrees"
              value={profile.degree_level_name || degrees.find((d) => d.id === profile.degree_level)?.name || ''}
              onChange={(e) => {
                const match = degrees.find((d) => d.name.toLowerCase() === e.target.value.trim().toLowerCase())
                setProfile({ ...profile, degree_level_name: e.target.value, degree_level: match?.id || null })
              }}
              className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
            />
            <datalist id="profile-degrees">
              {degrees.map((d) => (
                <option key={d.id} value={d.name} />
              ))}
            </datalist>
          </div>
          <div className="flex flex-col gap-1.5">
            <label className="font-label text-label-md">{t('auth.specialty')}</label>
            <input
              type="text"
              list="profile-specialties"
              value={profile.specialty_name || specialties.find((s) => s.id === profile.specialty)?.name || ''}
              onChange={(e) => {
                const match = specialties.find((s) => s.name.toLowerCase() === e.target.value.trim().toLowerCase())
                setProfile({ ...profile, specialty_name: e.target.value, specialty: match?.id || null })
              }}
              className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
            />
            <datalist id="profile-specialties">
              {specialties.map((s) => (
                <option key={s.id} value={s.name} />
              ))}
            </datalist>
          </div>
          <div className="flex flex-col gap-1.5">
            <label className="font-label text-label-md">
              {lang === 'fr' ? 'Téléphone' : 'Phone'}
            </label>
            <input
              type="tel"
              value={profile.phone || ''}
              onChange={(e) => setProfile({ ...profile, phone: e.target.value })}
              className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
            />
          </div>
          <div className="flex flex-col gap-1.5">
            <label className="font-label text-label-md">GitHub URL</label>
            <input
              type="url"
              value={profile.github_url || ''}
              onChange={(e) => setProfile({ ...profile, github_url: e.target.value })}
              className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
            />
          </div>
          <div className="flex flex-col gap-1.5">
            <label className="font-label text-label-md">LinkedIn URL</label>
            <input
              type="url"
              value={profile.linkedin_url || ''}
              onChange={(e) => setProfile({ ...profile, linkedin_url: e.target.value })}
              className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
            />
          </div>
        </div>

        {/* Skills picker */}
        {skills.length > 0 && (
          <div className="flex flex-col gap-2">
            <label className="font-label text-label-md">
              {lang === 'fr' ? 'Compétences' : 'Skills'}
            </label>
            <div className="flex flex-wrap gap-2">
              {skills.map((sk) => {
                const selected = (profile.skills || []).includes(sk.id)
                return (
                  <button
                    key={sk.id}
                    type="button"
                    onClick={() => toggleSkill(sk.id)}
                    className={`px-3 py-1 rounded-full font-label text-label-sm border transition-colors ${
                      selected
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

        <div className="flex justify-end">
          <button
            type="submit"
            disabled={saving}
            className="px-5 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-lg hover:bg-light-primary-container disabled:opacity-60"
          >
            {saving ? t('common.loading') : t('common.save')}
          </button>
        </div>
      </form>

      {/* Projects */}
      <section className="bg-light-surface border border-light-outline-variant rounded-md p-6 flex flex-col gap-4">
        <h2 className="font-headline text-headline-sm text-light-on-surface">
          {lang === 'fr' ? 'Projets académiques & personnels' : 'Academic & personal projects'}
        </h2>
        <form onSubmit={handleAddProject} className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <input
            type="text"
            placeholder={lang === 'fr' ? 'Titre du projet' : 'Project title'}
            value={newProject.title}
            onChange={(e) => setNewProject({ ...newProject, title: e.target.value })}
            className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
          />
          <input
            type="url"
            placeholder="URL (https://...)"
            value={newProject.url}
            onChange={(e) => setNewProject({ ...newProject, url: e.target.value })}
            className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
          />
          <button
            type="submit"
            className="px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-md"
          >
            {t('common.create')}
          </button>
        </form>
        <div className="divide-y divide-light-outline-variant">
          {projects.map((p) => (
            <div key={p.id} className="py-3 flex items-center justify-between gap-3">
              <div>
                <p className="font-title text-title-md text-light-on-surface">{p.title}</p>
                {p.url && (
                  <a href={p.url} target="_blank" rel="noreferrer" className="font-body text-body-sm text-light-secondary hover:underline">
                    {p.url}
                  </a>
                )}
              </div>
              <button
                type="button"
                onClick={() => handleDeleteProject(p.id)}
                className="font-label text-label-sm text-light-error hover:underline"
              >
                {t('common.delete')}
              </button>
            </div>
          ))}
        </div>
      </section>

      {/* Experiences */}
      <section className="bg-light-surface border border-light-outline-variant rounded-md p-6 flex flex-col gap-4">
        <h2 className="font-headline text-headline-sm text-light-on-surface">
          {lang === 'fr' ? 'Expériences' : 'Experiences'}
        </h2>
        <form onSubmit={handleAddExp} className="grid grid-cols-1 sm:grid-cols-3 gap-3">
          <input
            type="text"
            placeholder={lang === 'fr' ? 'Poste / Rôle' : 'Role / Title'}
            value={newExp.title}
            onChange={(e) => setNewExp({ ...newExp, title: e.target.value })}
            className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
          />
          <input
            type="text"
            placeholder={lang === 'fr' ? 'Organisation' : 'Organisation'}
            value={newExp.organization_name}
            onChange={(e) => setNewExp({ ...newExp, organization_name: e.target.value })}
            className="px-3 py-2 rounded border border-light-outline-variant font-body text-body-md"
          />
          <button
            type="submit"
            className="px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-md"
          >
            {t('common.create')}
          </button>
        </form>
        <div className="divide-y divide-light-outline-variant">
          {experiences.map((ex) => (
            <div key={ex.id} className="py-3 flex items-center justify-between gap-3">
              <div>
                <p className="font-title text-title-md text-light-on-surface">{ex.title}</p>
                <p className="font-body text-body-sm text-light-on-surface-variant">{ex.organization_name}</p>
              </div>
              <button
                type="button"
                onClick={() => handleDeleteExp(ex.id)}
                className="font-label text-label-sm text-light-error hover:underline"
              >
                {t('common.delete')}
              </button>
            </div>
          ))}
        </div>
      </section>
    </div>
  )
}
