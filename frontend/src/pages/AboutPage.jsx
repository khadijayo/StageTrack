import Icon from '../components/Icon'
import { useLanguage } from '../context/LanguageContext'

export default function AboutPage() {
  const { t } = useLanguage()

  return (
    <div>
      <section className="bg-hero-bg text-on-hero py-14 px-4 sm:px-6 border-b border-hero-border">
        <div className="max-w-5xl mx-auto">
          <p className="font-label text-label-sm uppercase tracking-wider text-on-hero-muted mb-2">
            {t('about.eyebrow')}
          </p>
          <h1 className="font-headline text-headline-lg-mobile lg:text-display-lg-mobile text-on-hero text-balance max-w-3xl">
            {t('about.title')}
          </h1>
          <p className="font-body text-body-lg text-on-hero-muted mt-4 max-w-2xl text-pretty">
            {t('about.subtitle')}
          </p>
        </div>
      </section>

      <section className="max-w-5xl mx-auto px-4 sm:px-6 py-12">
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          <article className="bg-light-surface border border-light-outline-variant rounded-md p-6 flex flex-col gap-3">
            <span className="w-10 h-10 rounded bg-light-surface-container flex items-center justify-center text-light-on-surface">
              <Icon name="flag" />
            </span>
            <h2 className="font-headline text-headline-sm text-light-on-surface">
              {t('about.missionTitle')}
            </h2>
            <p className="font-body text-body-md text-light-on-surface-variant">
              {t('about.missionDesc')}
            </p>
          </article>

          <article className="bg-light-surface border border-light-outline-variant rounded-md p-6 flex flex-col gap-3">
            <span className="w-10 h-10 rounded bg-light-surface-container flex items-center justify-center text-light-on-surface">
              <Icon name="visibility" />
            </span>
            <h2 className="font-headline text-headline-sm text-light-on-surface">
              {t('about.visionTitle')}
            </h2>
            <p className="font-body text-body-md text-light-on-surface-variant">
              {t('about.visionDesc')}
            </p>
          </article>

          <article className="bg-light-surface border border-light-outline-variant rounded-md p-6 flex flex-col gap-3">
            <span className="w-10 h-10 rounded bg-light-surface-container flex items-center justify-center text-light-on-surface">
              <Icon name="handshake" />
            </span>
            <h2 className="font-headline text-headline-sm text-light-on-surface">
              {t('about.purposeTitle')}
            </h2>
            <p className="font-body text-body-md text-light-on-surface-variant">
              {t('about.purposeDesc')}
            </p>
          </article>
        </div>
      </section>
    </div>
  )
}
