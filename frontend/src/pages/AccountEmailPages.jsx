import { Link } from 'react-router-dom'
import BrandLogo from '../components/BrandLogo'
import { useLanguage } from '../context/LanguageContext'

export function PasswordRecoveryUnavailablePage() {
  const { lang } = useLanguage()

  return (
    <main className="min-h-screen bg-light-background text-light-on-background flex flex-col">
      <header className="h-16 px-5 border-b border-light-outline-variant bg-light-surface flex items-center">
        <Link to="/"><BrandLogo className="h-12 w-auto" /></Link>
      </header>
      <section className="w-full max-w-md mx-auto my-auto p-6 sm:p-8 bg-light-surface border border-light-outline-variant rounded-lg shadow-sm">
        <h1 className="font-headline text-headline-md mb-4">
          {lang === 'fr' ? 'Récupération du mot de passe indisponible' : 'Password recovery unavailable'}
        </h1>
        <p className="font-body text-body-md text-light-on-surface-variant">
          {lang === 'fr'
            ? 'La récupération par e-mail est temporairement indisponible. Si vous êtes connecté, vous pouvez changer votre mot de passe dans les paramètres.'
            : 'Email password recovery is temporarily unavailable. If you are signed in, you can change your password in Settings.'}
        </p>
        <Link to="/login" className="inline-block mt-5 text-light-secondary font-label">
          {lang === 'fr' ? 'Retour à la connexion' : 'Back to sign in'}
        </Link>
      </section>
    </main>
  )
}
