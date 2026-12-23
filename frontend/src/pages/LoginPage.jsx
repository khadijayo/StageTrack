import { useState } from 'react'
import { Link, useNavigate, useSearchParams } from 'react-router-dom'
import BrandLogo from '../components/BrandLogo'
import Icon from '../components/Icon'
import { roleHomePath } from '../components/ProtectedRoute'
import { useAuth } from '../context/AuthContext'
import { useLanguage } from '../context/LanguageContext'

export default function LoginPage() {
  const { login } = useAuth()
  const { lang, setLang, t } = useLanguage()
  const navigate = useNavigate()
  const [searchParams] = useSearchParams()

  const [email, setEmail] = useState('')
  const [password, setPassword] = useState('')
  const [showPw, setShowPw] = useState(false)
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    if (!email.trim() || !password) {
      setError(lang === 'fr' ? 'Veuillez saisir votre e-mail et mot de passe.' : 'Please enter your email and password.')
      return
    }
    setSubmitting(true)
    try {
      const me = await login(email, password)
      navigate(roleHomePath(me.role), { replace: true })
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

      <main className="flex-1 flex items-center justify-center px-4 py-12">
        <section className="w-full max-w-md bg-light-surface border border-light-outline-variant rounded-lg p-6 sm:p-8 shadow-sm flex flex-col gap-5">
          <div>
            <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant">
              {t('auth.loginEyebrow')}
            </p>
            <h1 className="font-headline text-headline-md text-light-on-surface mt-1">
              {t('auth.loginTitle')}
            </h1>
          </div>

          {searchParams.get('registered') === '1' && (
            <p role="status" className="px-3 py-2 rounded bg-verified-bg text-verified-text font-body text-body-sm">
              {lang === 'fr' ? 'Compte créé. Vous pouvez maintenant vous connecter.' : 'Account created. You can sign in now.'}
            </p>
          )}

          <form onSubmit={handleSubmit} className="flex flex-col gap-4">
            <div className="flex flex-col gap-1.5">
              <label htmlFor="login-email" className="font-label text-label-md text-light-on-surface">
                {t('auth.email')}
              </label>
              <input
                id="login-email"
                type="email"
                required
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="yasmine@esi.dz"
                className="w-full px-3 py-2.5 rounded border border-light-outline-variant bg-light-surface font-body text-body-md text-light-on-surface"
              />
            </div>

            <div className="flex flex-col gap-1.5">
              <label htmlFor="login-password" className="font-label text-label-md text-light-on-surface">
                {t('auth.password')}
              </label>
              <div className="relative flex items-center">
                <input
                  id="login-password"
                  type={showPw ? 'text' : 'password'}
                  required
                  value={password}
                  onChange={(e) => setPassword(e.target.value)}
                  className="w-full pr-10 pl-3 py-2.5 rounded border border-light-outline-variant bg-light-surface font-body text-body-md text-light-on-surface"
                />
                <button
                  type="button"
                  onClick={() => setShowPw((v) => !v)}
                  aria-label="Toggle password visibility"
                  className="absolute right-2.5 text-light-on-surface-variant hover:text-light-on-surface"
                >
                  <Icon name={showPw ? 'visibility_off' : 'visibility'} />
                </button>
              </div>
            </div>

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
              disabled={submitting}
              className="w-full py-2.5 rounded bg-light-primary text-light-on-primary font-label text-label-lg hover:bg-light-primary-container disabled:opacity-60"
            >
              {submitting ? t('auth.signingIn') : t('auth.submitLogin')}
            </button>
          </form>

          <p className="font-body text-body-sm text-light-on-surface-variant text-center pt-2 border-t border-light-outline-variant">
            {t('auth.noAccount')}{' '}
            <Link to="/register" className="font-label text-light-secondary hover:underline">
              {t('nav.signup')}
            </Link>
          </p>
          <p className="text-center font-body text-body-sm text-light-on-surface-variant"><Link to="/forgot-password" className="font-label text-light-secondary hover:underline">{lang === 'fr' ? 'Récupération par e-mail temporairement indisponible' : 'Email password recovery is temporarily unavailable'}</Link></p>
        </section>
      </main>
    </div>
  )
}
