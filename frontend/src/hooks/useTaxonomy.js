import { useEffect, useMemo, useState } from 'react'
import { taxonomyApi } from '../api/endpoints'

let cached = null

export function useTaxonomy() {
  const [data, setData] = useState(
    cached || {
      countries: [],
      specialties: [],
      skills: [],
      degrees: [],
      languages: [],
      industries: [],
    },
  )
  const [loading, setLoading] = useState(!cached)
  const [countriesError, setCountriesError] = useState('')
  const [retryKey, setRetryKey] = useState(0)

  useEffect(() => {
    if (cached) return
    let active = true
    Promise.all([
      taxonomyApi.getCountries().catch((error) => {
        if (active) setCountriesError(error.message || 'Could not load countries.')
        return []
      }),
      taxonomyApi.getSpecialties().catch(() => ({ results: [] })),
      taxonomyApi.getSkills().catch(() => ({ results: [] })),
      taxonomyApi.getDegrees().catch(() => ({ results: [] })),
      taxonomyApi.getLanguages().catch(() => ({ results: [] })),
      taxonomyApi.getIndustries().catch(() => ({ results: [] })),
    ])
      .then(([countries, specialties, skills, degrees, languages, industries]) => {
        if (countries?.length || countries?.results?.length) setCountriesError('')
        const next = {
          countries: countries?.results || countries || [],
          specialties: specialties?.results || specialties || [],
          skills: skills?.results || skills || [],
          degrees: degrees?.results || degrees || [],
          languages: languages?.results || languages || [],
          industries: industries?.results || industries || [],
        }
        cached = next
        if (active) setData(next)
      })
      .finally(() => {
        if (active) setLoading(false)
      })

    return () => {
      active = false
    }
  }, [retryKey])

  const skillsMap = useMemo(
    () => Object.fromEntries(data.skills.map((s) => [s.id, s.name])),
    [data.skills],
  )

  const retryCountries = () => {
    cached = null
    setCountriesError('')
    setLoading(true)
    setRetryKey((key) => key + 1)
  }

  return { ...data, skillsMap, loading, countriesError, retryCountries }
}
