import { useEffect, useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import { organizationsApi } from '../api/endpoints'
import BrandLogo from '../components/BrandLogo'
import Icon from '../components/Icon'
import { useAuth } from '../context/AuthContext'
import { useLanguage } from '../context/LanguageContext'
import { useTaxonomy } from '../hooks/useTaxonomy'

export default function RegisterPage() {
  const { registerAndLogin } = useAuth()
  const { lang, setLang, t } = useLanguage()
  const { countries, degrees, specialties, loading: taxonomyLoading, countriesError, retryCountries } = useTaxonomy()
  const [searchParams] = useSearchParams()
  const navigate = useNavigate()

  const initialRole = ['STUDENT', 'COMPANY', 'UNIVERSITY_REPRESENTATIVE'].includes(searchParams.get('role'))
    ? searchParams.get('role')
    : 'STUDENT'

  const [role, setRole] = useState(initialRole)
  const [universities, setUniversities] = useState([])

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [firstName, setFirstName] = useState('')
  const [lastName, setLastName] = useState('')
  const [orgName, setOrgName] = useState('')
  const [country, setCountry] = useState('')
  const [city, setCity] = useState('')
  const [website, setWebsite] = useState('')
  const [contactPhone, setContactPhone] = useState('')
  const [university, setUniversity] = useState('')
  const [universityMode, setUniversityMode] = useState('new')
  const [degreeLevel, setDegreeLevel] = useState('')
  const [specialty, setSpecialty] = useState('')

  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  useEffect(() => {
    organizationsApi
      .listUniversities()
      .then((res) => setUniversities(res?.results || res || []))
      .catch(() => {})
  }, [])

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if ((role !== 'UNIVERSITY_REPRESENTATIVE' || universityMode === 'new') && (!country || countriesError || taxonomyLoading)) {
      setError(countriesError || (taxonomyLoading ? t('auth.countriesLoading') : t('auth.countryRequired')))
      return
    }
    setSubmitting(true)

    try {
      let payload
      if (role === 'UNIVERSITY_REPRESENTATIVE') {
        payload = { email, password, first_name: firstName, last_name: lastName }
        if (universityMode === 'existing') {
          payload.university = Number(university)
        } else {
          Object.assign(payload, { name: orgName, country: Number(country), city, website, contact_phone: contactPhone })
        }
      } else if (role === 'STUDENT') {
        payload = {
          email,
          password,
          first_name: firstName,
          last_name: lastName,
          city,
          country: Number(country),
          university_name: university,
          degree_level_name: degreeLevel,
          specialty_name: specialty,
        }
      } else {
        payload = {
          email,
          password,
          first_name: firstName,
          last_name: lastName,
          name: orgName,
          country: Number(country),
          city,
          website,
          contact_phone: contactPhone,
        }
      }

      await registerAndLogin(role, payload)
      navigate('/login?registered=1', { replace: true })
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="min-h-screen flex flex-col bg-light-background text-light-on-background">
      <header className="bg-light-surface border-b border-light-outline-variant">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <Link to="/" className="flex items-center">
            <BrandLogo className="h-12 w-auto" />
          </Link>
          <div className="flex items-center gap-3">
            <div className="inline-flex items-center rounded border border-light-outline-variant bg-light-surface-container p-0.5">
              <button
                type="button"
                onClick={() => setLang('en')}
                className={`px-2.5 py-1 rounded-sm font-label text-label-md ${
                  lang === 'en' ? 'bg-light-surface text-light-on-surface shadow-sm' : 'text-light-on-surface-variant'
                }`}
              >
                EN
              </button>
              <button
                type="button"
                onClick={() => setLang('fr')}
                className={`px-2.5 py-1 rounded-sm font-label text-label-md ${
                  lang === 'fr' ? 'bg-light-surface text-light-on-surface shadow-sm' : 'text-light-on-surface-variant'
                }`}
              >
                FR
              </button>
            </div>
            <Link
              to="/"
              className="px-3.5 py-1.5 rounded border border-light-outline-variant bg-light-surface text-light-on-surface font-label text-label-md hover:bg-light-surface-container"
            >
              {t('auth.backHome')}
            </Link>
          </div>
        </div>
      </header>

      <main className="flex-1 flex items-center justify-center px-4 py-10">
        <section className="w-full max-w-xl bg-light-surface border border-light-outline-variant rounded-lg p-6 sm:p-8 shadow-sm flex flex-col gap-5">
          <div>
            <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant">
              {t('auth.registerEyebrow')}
            </p>
            <h1 className="font-headline text-headline-md text-light-on-surface mt-1">
              {role === 'UNIVERSITY_REPRESENTATIVE'
                ? t('auth.registerUniversityRepresentative')
                : role === 'STUDENT'
                ? t('auth.registerStudent')
                : role === 'COMPANY'
                  ? t('auth.registerCompany')
                  : t('auth.registerUniversityRepresentative')}
            </h1>
          </div>

          {/* Role Switch */}
          <div className="grid grid-cols-2 sm:grid-cols-3 gap-1 p-1 rounded bg-light-surface-container">
            {['STUDENT', 'COMPANY', 'UNIVERSITY_REPRESENTATIVE'].map((r) => (
              <button
                key={r}
                type="button"
                onClick={() => setRole(r)}
                className={`py-2 rounded-sm font-label text-label-md transition-colors duration-state-change ${
                  role === r
                    ? 'bg-light-surface text-light-on-surface shadow-sm'
                    : 'text-light-on-surface-variant hover:text-light-on-surface'
                }`}
              >
                {t(`roles.${r}`)}
              </button>
            ))}
          </div>

          <form onSubmit={handleSubmit} className="flex flex-col gap-4">
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="flex flex-col gap-1.5">
                <label className="font-label text-label-md text-light-on-surface">
                  {t('auth.firstName')}
                </label>
                <input
                  type="text"
                  required
                  value={firstName}
                  onChange={(e) => setFirstName(e.target.value)}
                  className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
                />
              </div>
              <div className="flex flex-col gap-1.5">
                <label className="font-label text-label-md text-light-on-surface">
                  {t('auth.lastName')}
                </label>
                <input
                  type="text"
                  value={lastName}
                  onChange={(e) => setLastName(e.target.value)}
                  className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
                />
              </div>
            </div>

            {(role === 'COMPANY' || (role === 'UNIVERSITY_REPRESENTATIVE' && universityMode === 'new')) && (
              <div className="flex flex-col gap-1.5">
                <label className="font-label text-label-md text-light-on-surface">
                  {role === 'UNIVERSITY_REPRESENTATIVE' ? t('auth.universityName') : t('auth.orgName')}
                </label>
                <input
                  type="text"
                  required
                  value={orgName}
                  onChange={(e) => setOrgName(e.target.value)}
                  className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
                />
              </div>
            )}

            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="flex flex-col gap-1.5">
                <label className="font-label text-label-md text-light-on-surface">
                  {t('auth.email')}
                </label>
                <input
                  type="email"
                  required
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
                />
              </div>
              <div className="flex flex-col gap-1.5">
                <label className="font-label text-label-md text-light-on-surface">
                  {t('auth.password')}
                </label>
                <input
                  type="password"
                  required
                  minLength={8}
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
                />
              </div>
            </div>

            {(role !== 'UNIVERSITY_REPRESENTATIVE' || universityMode === 'new') && (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              <div className="flex flex-col gap-1.5">
                <label className="font-label text-label-md text-light-on-surface">
                  {t('auth.country')}
                </label>
                <select
                  required
                  value={country}
                  onChange={(e) => setCountry(e.target.value)}
                  className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
                >
                  <option value="">{taxonomyLoading ? t('auth.countriesLoading') : t('auth.selectCountry')}</option>
                  {countries.map((c) => (
                    <option key={c.id} value={c.id}>
                      {c.name}
                    </option>
                  ))}
                </select>
                {countriesError && (
                  <div role="alert" className="text-light-error font-body text-body-sm">
                    <span>{countriesError}</span>{' '}
                    <button type="button" onClick={retryCountries} className="underline">{t('auth.retryCountries')}</button>
                  </div>
                )}
              </div>
              <div className="flex flex-col gap-1.5">
                <label className="font-label text-label-md text-light-on-surface">
                  {t('auth.city')}
                </label>
                <input
                  type="text"
                  value={city}
                  onChange={(e) => setCity(e.target.value)}
                  placeholder={lang === 'fr' ? 'Saisir votre ville' : 'Enter your city'}
                  className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
                />
              </div>
              </div>
            )}

            {role === 'UNIVERSITY_REPRESENTATIVE' ? (
              <div className="flex flex-col gap-3">
                <label className="font-label text-label-md text-light-on-surface">{t('auth.universityAccount')}</label>
                <select value={universityMode} onChange={(e) => setUniversityMode(e.target.value)} className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md">
                  <option value="new">{t('auth.createUniversity')}</option>
                  <option value="existing">{t('auth.joinExistingUniversity')}</option>
                </select>
                {universityMode === 'existing' ? (
                  <select required value={university} onChange={(e) => setUniversity(e.target.value)} className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md">
                    <option value="">{t('auth.selectUniversity')}</option>
                    {universities.map((u) => <option key={u.id} value={u.id}>{u.name}</option>)}
                  </select>
                ) : null}
                <p className="font-body text-body-sm text-light-on-surface-variant">{t('auth.universityAffiliationReview')}</p>
              </div>
            ) : role === 'STUDENT' ? (
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                <div className="flex flex-col gap-1.5">
                  <label className="font-label text-label-sm text-light-on-surface">
                    {t('auth.university')}
                  </label>
                  <input
                    type="text"
                    list="registration-universities"
                    value={university}
                    onChange={(e) => setUniversity(e.target.value)}
                    placeholder={lang === 'fr' ? 'Saisir votre université' : 'Enter your university'}
                    className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-sm"
                  />
                  <datalist id="registration-universities">
                    {universities.map((u) => (
                      <option key={u.id} value={u.name} />
                    ))}
                  </datalist>
                </div>
                <div className="flex flex-col gap-1.5">
                  <label className="font-label text-label-sm text-light-on-surface">
                    {t('auth.degree')}
                  </label>
                  <input
                    type="text"
                    list="registration-degrees"
                    value={degreeLevel}
                    onChange={(e) => setDegreeLevel(e.target.value)}
                    placeholder={lang === 'fr' ? 'Saisir votre niveau' : 'Enter your degree level'}
                    className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-sm"
                  />
                  <datalist id="registration-degrees">
                    {degrees.map((d) => (
                      <option key={d.id} value={d.name} />
                    ))}
                  </datalist>
                </div>
                <div className="flex flex-col gap-1.5">
                  <label className="font-label text-label-sm text-light-on-surface">
                    {t('auth.specialty')}
                  </label>
                  <input
                    type="text"
                    list="registration-specialties"
                    value={specialty}
                    onChange={(e) => setSpecialty(e.target.value)}
                    placeholder={lang === 'fr' ? 'Saisir votre spécialité' : 'Enter your specialty'}
                    className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-sm"
                  />
                  <datalist id="registration-specialties">
                    {specialties.map((s) => (
                      <option key={s.id} value={s.name} />
                    ))}
                  </datalist>
                </div>
              </div>
            ) : role === 'COMPANY' || universityMode === 'new' ? (
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div className="flex flex-col gap-1.5">
                  <label className="font-label text-label-md text-light-on-surface">
                    {t('auth.website')}
                  </label>
                  <input
                    type="url"
                    value={website}
                    onChange={(e) => setWebsite(e.target.value)}
                    placeholder="https://..."
                    className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
                  />
                </div>
                <div className="flex flex-col gap-1.5">
                  <label className="font-label text-label-md text-light-on-surface">
                    {t('auth.phone')}
                  </label>
                  <input
                    type="tel"
                    value={contactPhone}
                    onChange={(e) => setContactPhone(e.target.value)}
                    className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
                  />
                </div>
              </div>
            ) : null}

            {error && (
              <div
                role="alert"
                className="px-3 py-2.5 rounded bg-light-error-container text-light-on-error-container font-body text-body-sm flex items-center gap-2"
              >
                <Icon name="error" className="text-[18px]" />
                <span>{error}</span>
              </div>
            )}

            <button
              type="submit"
              disabled={submitting || ((role !== 'UNIVERSITY_REPRESENTATIVE' || universityMode === 'new') && (taxonomyLoading || Boolean(countriesError) || !country)) || (role === 'UNIVERSITY_REPRESENTATIVE' && universityMode === 'existing' && !university)}
              className="w-full py-2.5 rounded bg-light-primary text-light-on-primary font-label text-label-lg hover:bg-light-primary-container disabled:opacity-60"
            >
              {submitting ? t('auth.creatingAccount') : t('auth.submitRegister')}
            </button>
          </form>

          <p className="font-body text-body-sm text-light-on-surface-variant text-center pt-2 border-t border-light-outline-variant">
            {t('auth.haveAccount')}{' '}
            <Link to="/login" className="font-label text-light-secondary hover:underline">
              {t('nav.login')}
            </Link>
          </p>
        </section>
      </main>
    </div>
  )
}
