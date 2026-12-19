import { useLanguage } from '../context/LanguageContext'
import { daysUntil, initialsFrom } from './Badges'
import Icon from './Icon'

export default function OpportunityCard({
  opportunity,
  isSaved = false,
  onToggleSave,
  onSelect,
  skillsMap = {},
}) {
  const { lang, t } = useLanguage()
  const daysLeft = daysUntil(opportunity.application_deadline)
  const urgent = daysLeft !== null && daysLeft <= 14
  const skillIds = Array.isArray(opportunity.required_skills) ? opportunity.required_skills : []

  return (
    <article className="opportunity-card bg-light-surface border border-light-outline-variant rounded-md p-6 flex flex-col justify-between gap-4 hover:border-light-outline transition-all duration-state-change shadow-sm h-full">
      <div className="flex flex-col gap-3">
        <div className="flex items-start justify-between gap-3">
          <div className="flex items-center gap-3 min-w-0">
            <span className="w-10 h-10 rounded bg-light-surface-container border border-light-outline-variant flex items-center justify-center font-headline text-title-md text-light-on-surface shrink-0">
              {initialsFrom(opportunity.company_name)}
            </span>
            <div className="min-w-0">
              <h3 className="font-title text-title-md text-light-on-surface truncate">
                {opportunity.company_name || 'Partner Organisation'}
              </h3>
              <p className="font-body text-body-sm text-light-on-surface-variant truncate">
                {[opportunity.city, opportunity.country_name].filter(Boolean).join(', ')}
              </p>
            </div>
          </div>

          {onToggleSave && (
            <button
              type="button"
              onClick={() => onToggleSave(opportunity)}
              aria-label={isSaved ? t('opportunities.saved') : t('opportunities.save')}
              className={`w-8 h-8 rounded border flex items-center justify-center transition-colors duration-state-change shrink-0 ${
                isSaved
                  ? 'border-light-primary bg-light-primary text-light-on-primary'
                  : 'border-light-outline-variant text-light-on-surface-variant hover:text-light-on-surface hover:bg-light-surface-container'
              }`}
            >
              <Icon name={isSaved ? 'bookmark' : 'bookmark_border'} className="text-[18px]" />
            </button>
          )}
        </div>

        <div>
          <h4 className="font-headline text-headline-sm text-light-on-surface mb-1">
            {opportunity.title}
          </h4>
          <p className="font-body text-body-sm text-light-on-surface-variant line-clamp-2">
            {opportunity.description}
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          <span className="px-2.5 py-0.5 rounded-full bg-light-surface-container text-light-on-surface font-label text-label-sm">
            {t(`types.${opportunity.opportunity_type}`, opportunity.opportunity_type)}
          </span>
          <span className="px-2.5 py-0.5 rounded-full bg-light-surface-container text-light-on-surface-variant font-label text-label-sm">
            {t(`modes.${opportunity.work_arrangement}`, opportunity.work_arrangement)}
          </span>
          <span className="px-2.5 py-0.5 rounded-full bg-verified-bg text-verified-text font-label text-label-sm">
            {t(`scopes.${opportunity.applicant_scope}`, opportunity.applicant_scope)}
          </span>
        </div>

        {skillIds.length > 0 && (
          <div className="flex flex-wrap gap-1.5 pt-1">
            {skillIds.slice(0, 3).map((sid) => (
              <span
                key={sid}
                className="px-2 py-0.5 rounded-sm bg-light-surface-container text-light-on-surface font-label text-label-md"
              >
                {skillsMap[sid] || `#${sid}`}
              </span>
            ))}
            {skillIds.length > 3 && (
              <span className="px-2 py-0.5 rounded-sm bg-light-surface-container text-light-on-surface-variant font-label text-label-md">
                +{skillIds.length - 3}
              </span>
            )}
          </div>
        )}
      </div>

      <footer className="pt-3 border-t border-light-outline-variant flex items-center justify-between gap-2">
        <div
          className={`font-mono text-mono-sm tabular-nums ${
            urgent ? 'text-light-error' : 'text-light-on-surface-variant'
          }`}
        >
          {opportunity.duration_weeks ? `${opportunity.duration_weeks}w · ` : ''}
          {daysLeft !== null
            ? lang === 'fr'
              ? `${daysLeft} j restants`
              : `${daysLeft} days left`
            : '—'}
        </div>
        <button
          type="button"
          onClick={() => onSelect?.(opportunity)}
          className="px-3.5 py-1.5 rounded bg-light-primary text-light-on-primary font-label text-label-md hover:bg-light-primary-container transition-colors duration-state-change"
        >
          {t('opportunities.viewDetails')}
        </button>
      </footer>
    </article>
  )
}
