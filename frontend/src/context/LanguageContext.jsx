import { createContext, useContext, useEffect, useMemo, useState } from 'react'
import { TRANSLATIONS } from '../i18n/translations'

const LanguageContext = createContext(null)
const LANG_KEY = 'st_lang'

export function LanguageProvider({ children }) {
  const [lang, setLangState] = useState(() => {
    try {
      const saved = localStorage.getItem(LANG_KEY)
      return saved === 'fr' ? 'fr' : 'en'
    } catch {
      return 'en'
    }
  })

  const setLang = (next) => {
    const valid = next === 'fr' ? 'fr' : 'en'
    setLangState(valid)
    try {
      localStorage.setItem(LANG_KEY, valid)
    } catch {
      // Ignore
    }
  }

  useEffect(() => {
    document.documentElement.lang = lang
  }, [lang])

  const value = useMemo(() => {
    const dict = TRANSLATIONS[lang] || TRANSLATIONS.en
    const t = (path, fallback = '') => {
      const keys = path.split('.')
      let cur = dict
      for (const k of keys) {
        if (cur && Object.prototype.hasOwnProperty.call(cur, k)) {
          cur = cur[k]
        } else {
          return fallback || path
        }
      }
      return typeof cur === 'string' ? cur : fallback || path
    }
    return { lang, setLang, t }
  }, [lang])

  return <LanguageContext.Provider value={value}>{children}</LanguageContext.Provider>
}

export function useLanguage() {
  const ctx = useContext(LanguageContext)
  if (!ctx) throw new Error('useLanguage must be used within LanguageProvider')
  return ctx
}
