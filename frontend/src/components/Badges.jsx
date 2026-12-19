import { useLanguage } from '../context/LanguageContext'
import Icon from './Icon'

export function VerifiedBadge({ className = '' }) {
  const { t } = useLanguage()
  return (
    <span
      className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-verified-bg text-verified-text font-label text-label-sm uppercase ${className}`}
    >
      <Icon name="verified" className="text-[13px]" />
      {t('badges.verified')}
    </span>
  )
}

export function PartnerBadge({ className = '' }) {
  const { t } = useLanguage()
  return (
    <span
      className={`inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-partner-bg text-partner-text font-label text-label-sm uppercase ${className}`}
    >
      {t('badges.partner')}
    </span>
  )
}

const STATUS_STYLES = {
  SUBMITTED: 'bg-light-surface-container text-light-on-surface-variant',
  UNDER_REVIEW: 'bg-partner-bg text-partner-text',
  SHORTLISTED: 'bg-verified-bg text-verified-text',
  INTERVIEW: 'bg-verified-bg text-verified-text',
  ACCEPTED: 'bg-light-secondary text-light-on-secondary',
  REJECTED: 'bg-light-error-container text-light-on-error-container',
  WITHDRAWN: 'bg-light-surface-container text-light-outline',
  DRAFT: 'bg-light-surface-container text-light-on-surface-variant',
  PUBLISHED: 'bg-verified-bg text-verified-text',
  CLOSED: 'bg-light-error-container text-light-on-error-container',
}

export function StatusBadge({ status }) {
  const { t } = useLanguage()
  const style = STATUS_STYLES[status] || 'bg-light-surface-container text-light-on-surface-variant'
  return (
    <span className={`inline-flex items-center px-2.5 py-1 rounded-full font-label text-label-sm w-fit ${style}`}>
      {t(`statuses.${status}`, status)}
    </span>
  )
}

export function daysUntil(dateIso) {
  if (!dateIso) return null
  const diffMs = new Date(dateIso).getTime() - Date.now()
  return Math.max(0, Math.ceil(diffMs / (1000 * 60 * 60 * 24)))
}

export function formatDateShort(dateIso, lang = 'en') {
  if (!dateIso) return '—'
  try {
    return new Intl.DateTimeFormat(lang === 'fr' ? 'fr-FR' : 'en-GB', {
      day: '2-digit',
      month: 'short',
      year: 'numeric',
    }).format(new Date(dateIso))
  } catch {
    return String(dateIso).slice(0, 10)
  }
}

export function initialsFrom(name = '') {
  const words = String(name).trim().split(/\s+/).filter(Boolean)
  if (!words.length) return 'S'
  if (words.length === 1) return words[0].slice(0, 2).toUpperCase()
  return (words[0][0] + words[1][0]).toUpperCase()
}
