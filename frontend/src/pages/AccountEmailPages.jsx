import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import BrandLogo from '../components/BrandLogo'
import { authApi } from '../api/endpoints'

function AccountPage({ title, children }) {
  return (
    <main className="min-h-screen bg-light-background text-light-on-background flex flex-col">
      <header className="h-16 px-5 border-b border-light-outline-variant bg-light-surface flex items-center">
        <Link to="/"><BrandLogo className="h-12 w-auto" /></Link>
      </header>
      <section className="w-full max-w-md mx-auto my-auto p-6 sm:p-8 bg-light-surface border border-light-outline-variant rounded-lg shadow-sm">
        <h1 className="font-headline text-headline-md mb-4">{title}</h1>
        {children}
      </section>
    </main>
  )
}

function SubmitButton({ children }) {
  return <button className="w-full rounded bg-light-primary text-light-on-primary py-2.5 font-label text-label-lg">{children}</button>
}

export function VerifyEmailPage() {
  const [params] = useSearchParams()
  const uid = params.get('uid')
  const token = params.get('token')
  const [email, setEmail] = useState(params.get('email') || '')
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  useEffect(() => {
    if (!uid || !token) return
    authApi.verifyEmail({ uid, token })
      .then(() => setMessage('Your email is verified. You can now sign in.'))
      .catch((err) => setError(err.message || 'This verification link is invalid or expired.'))
  }, [uid, token])

  const resend = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      const result = await authApi.resendVerification({ email })
      setMessage(result.detail)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <AccountPage title={uid ? 'Email verification' : 'Check your email'}>
      {uid ? <p className="font-body text-body-md">{message || error || 'Verifying your email…'}</p> : (
        <form onSubmit={resend} className="flex flex-col gap-4">
          <p className="font-body text-body-md">We sent a verification link to your email. You can request another link below.</p>
          <input required type="email" value={email} onChange={(event) => setEmail(event.target.value)} placeholder="you@example.com" className="w-full px-3 py-2.5 rounded border border-light-outline-variant" />
          {message && <p role="status" className="text-light-secondary">{message}</p>}
          {error && <p role="alert" className="text-light-error">{error}</p>}
          <SubmitButton>{busy ? 'Sending…' : 'Resend verification email'}</SubmitButton>
        </form>
      )}
      {uid && <Link to="/login" className="inline-block mt-5 text-light-secondary font-label">Go to sign in</Link>}
    </AccountPage>
  )
}

export function ForgotPasswordPage() {
  const [email, setEmail] = useState('')
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      const result = await authApi.requestPasswordReset({ email })
      setMessage(result.detail)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <AccountPage title="Reset your password">
      <form onSubmit={submit} className="flex flex-col gap-4">
        <p className="font-body text-body-md">Enter your account email and we’ll send a reset link if the account exists.</p>
        <input required type="email" value={email} onChange={(event) => setEmail(event.target.value)} placeholder="you@example.com" className="w-full px-3 py-2.5 rounded border border-light-outline-variant" />
        {message && <p role="status" className="text-light-secondary">{message}</p>}
        {error && <p role="alert" className="text-light-error">{error}</p>}
        <SubmitButton>{busy ? 'Sending…' : 'Send reset link'}</SubmitButton>
      </form>
      <Link to="/login" className="inline-block mt-5 text-light-secondary font-label">Back to sign in</Link>
    </AccountPage>
  )
}

export function ResetPasswordPage() {
  const [params] = useSearchParams()
  const [password, setPassword] = useState('')
  const [message, setMessage] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  const submit = async (event) => {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      const result = await authApi.confirmPasswordReset({ uid: params.get('uid'), token: params.get('token'), new_password: password })
      setMessage(result.detail)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  return (
    <AccountPage title="Choose a new password">
      <form onSubmit={submit} className="flex flex-col gap-4">
        <input required minLength={8} type="password" value={password} onChange={(event) => setPassword(event.target.value)} placeholder="New password" className="w-full px-3 py-2.5 rounded border border-light-outline-variant" />
        {message && <p role="status" className="text-light-secondary">{message}</p>}
        {error && <p role="alert" className="text-light-error">{error}</p>}
        <SubmitButton>{busy ? 'Saving…' : 'Reset password'}</SubmitButton>
      </form>
      {message && <Link to="/login" className="inline-block mt-5 text-light-secondary font-label">Sign in</Link>}
    </AccountPage>
  )
}
