import { useState } from 'react'
import { authApi } from '../api/endpoints'
import Icon from '../components/Icon'
import { useAuth } from '../context/AuthContext'
import { useLanguage } from '../context/LanguageContext'

export default function SettingsPage() {
  const { user } = useAuth()
  const { lang, t } = useLanguage()

  const [currentPassword, setCurrentPassword] = useState('')
  const [newPassword, setNewPassword] = useState('')
  const [saving, setSaving] = useState(false)
  const [error, setError] = useState('')
  const [success, setSuccess] = useState(false)

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError('')
    setSuccess(false)
    setSaving(true)
    try {
      await authApi.changePassword({
        current_password: currentPassword,
        new_password: newPassword,
      })
      setSuccess(true)
      setCurrentPassword('')
      setNewPassword('')
    } catch (err) {
      setError(err.message)
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="p-6 lg:p-8 max-w-3xl flex flex-col gap-6">
      <div>
        <p className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant">
          {t(`roles.${user?.role}`)}
        </p>
        <h1 className="font-headline text-headline-md text-light-on-surface mt-1">
          {t('sidebar.settings')}
        </h1>
      </div>

      <section className="bg-light-surface border border-light-outline-variant rounded-md p-6 flex flex-col gap-4">
        <h2 className="font-headline text-headline-sm text-light-on-surface">
          {lang === 'fr' ? 'Informations du compte' : 'Account details'}
        </h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 font-body text-body-md">
          {!user?.is_demo_account && (
            <div>
              <p className="text-body-sm text-light-on-surface-variant">{t('auth.email')}</p>
              <p className="font-label text-light-on-surface">{user?.email}</p>
            </div>
          )}
          <div>
            <p className="text-body-sm text-light-on-surface-variant">
              {lang === 'fr' ? 'Nom complet' : 'Full name'}
            </p>
            <p className="font-label text-light-on-surface">
              {[user?.first_name, user?.last_name].filter(Boolean).join(' ') || '—'}
            </p>
          </div>
        </div>
      </section>

      <section className="bg-light-surface border border-light-outline-variant rounded-md p-6 flex flex-col gap-4">
        <h2 className="font-headline text-headline-sm text-light-on-surface">
          {lang === 'fr' ? 'Changer le mot de passe' : 'Change password'}
        </h2>
        <p className="font-body text-body-sm text-light-on-surface-variant">
          {lang === 'fr'
            ? 'La récupération par e-mail est temporairement indisponible. Conservez votre mot de passe actuel pour pouvoir le modifier ici.'
            : 'Email password recovery is temporarily unavailable. Keep your current password so you can update it here.'}
        </p>
        <form onSubmit={handleSubmit} className="flex flex-col gap-4 max-w-md">
          <div className="flex flex-col gap-1.5">
            <label className="font-label text-label-md text-light-on-surface">
              {lang === 'fr' ? 'Mot de passe actuel' : 'Current password'}
            </label>
            <input
              type="password"
              required
              value={currentPassword}
              onChange={(e) => setCurrentPassword(e.target.value)}
              className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
            />
          </div>
          <div className="flex flex-col gap-1.5">
            <label className="font-label text-label-md text-light-on-surface">
              {lang === 'fr' ? 'Nouveau mot de passe' : 'New password'}
            </label>
            <input
              type="password"
              required
              minLength={8}
              value={newPassword}
              onChange={(e) => setNewPassword(e.target.value)}
              className="px-3 py-2 rounded border border-light-outline-variant bg-light-surface font-body text-body-md"
            />
          </div>

          {error && (
            <div className="px-3 py-2 rounded bg-light-error-container text-light-on-error-container font-body text-body-sm flex items-center gap-2">
              <Icon name="error" className="text-[18px]" />
              <span>{error}</span>
            </div>
          )}

          {success && (
            <div className="px-3 py-2 rounded bg-verified-bg text-verified-text font-body text-body-sm flex items-center gap-2">
              <Icon name="check_circle" className="text-[18px]" />
              <span>
                {lang === 'fr' ? 'Mot de passe mis à jour.' : 'Password updated successfully.'}
              </span>
            </div>
          )}

          <button
            type="submit"
            disabled={saving}
            className="w-fit px-5 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-lg hover:bg-light-primary-container disabled:opacity-60"
          >
            {saving ? t('common.loading') : t('common.save')}
          </button>
        </form>
      </section>
    </div>
  )
}
