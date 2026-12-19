const API_BASE = (
  import.meta.env.DEV ? '/api/v1' : import.meta.env.VITE_API_BASE_URL || '/api/v1'
).replace(/\/$/, '')

const ACCESS_KEY = 'st_access_token'
const REFRESH_KEY = 'st_refresh_token'

export const tokenStorage = {
  getAccess: () => {
    try {
      return localStorage.getItem(ACCESS_KEY)
    } catch {
      return null
    }
  },
  getRefresh: () => {
    try {
      return localStorage.getItem(REFRESH_KEY)
    } catch {
      return null
    }
  },
  setTokens: ({ access, refresh }) => {
    try {
      if (access) localStorage.setItem(ACCESS_KEY, access)
      if (refresh) localStorage.setItem(REFRESH_KEY, refresh)
    } catch {
      // Ignore storage quota errors
    }
  },
  clear: () => {
    try {
      localStorage.removeItem(ACCESS_KEY)
      localStorage.removeItem(REFRESH_KEY)
    } catch {
      // Ignore
    }
  },
}

export class ApiError extends Error {
  constructor(message, status, data = null) {
    super(message)
    this.name = 'ApiError'
    this.status = status
    this.data = data
  }
}

export function formatApiError(data, fallback = 'An unexpected error occurred.') {
  if (!data) return fallback
  if (typeof data === 'string') return data
  if (data.detail) return typeof data.detail === 'string' ? data.detail : JSON.stringify(data.detail)
  if (Array.isArray(data)) return data.map((item) => formatApiError(item, '')).filter(Boolean).join(' ')
  if (typeof data === 'object') {
    const parts = Object.entries(data).map(([field, val]) => {
      const msg = Array.isArray(val) ? val.join(', ') : typeof val === 'object' ? formatApiError(val) : String(val)
      return field === 'non_field_errors' ? msg : `${field}: ${msg}`
    })
    return parts.join(' | ') || fallback
  }
  return fallback
}

let refreshPromise = null

async function refreshAccessToken() {
  const refresh = tokenStorage.getRefresh()
  if (!refresh) return null

  if (!refreshPromise) {
    refreshPromise = fetch(`${API_BASE}/auth/token/refresh/`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ refresh }),
    })
      .then(async (res) => {
        if (!res.ok) {
          tokenStorage.clear()
          return null
        }
        const data = await res.json()
        tokenStorage.setTokens({ access: data.access, refresh: data.refresh })
        return data.access
      })
      .catch(() => null)
      .finally(() => {
        refreshPromise = null
      })
  }
  return refreshPromise
}

export async function apiRequest(path, options = {}) {
  const { method = 'GET', body, params, headers = {}, auth = true, _retried = false } = options

  let url = `${API_BASE}${path.startsWith('/') ? path : `/${path}`}`
  if (params) {
    const search = new URLSearchParams()
    Object.entries(params).forEach(([k, v]) => {
      if (v !== undefined && v !== null && v !== '') {
        search.append(k, String(v))
      }
    })
    const qs = search.toString()
    if (qs) url += `?${qs}`
  }

  const finalHeaders = { ...headers }
  const isFormData = typeof FormData !== 'undefined' && body instanceof FormData
  if (body && !isFormData && !finalHeaders['Content-Type']) {
    finalHeaders['Content-Type'] = 'application/json'
  }

  if (auth) {
    const access = tokenStorage.getAccess()
    if (access) {
      finalHeaders.Authorization = `Bearer ${access}`
    }
  }

  let response
  try {
    response = await fetch(url, {
      method,
      headers: finalHeaders,
      body: body ? (isFormData ? body : JSON.stringify(body)) : undefined,
    })
  } catch {
    throw new ApiError('Unable to reach the StageTrack backend server.', 0, null)
  }

  if (response.status === 401 && auth && !_retried && tokenStorage.getRefresh()) {
    const newAccess = await refreshAccessToken()
    if (newAccess) {
      return apiRequest(path, { ...options, _retried: true })
    }
  }

  const contentType = response.headers.get('content-type') || ''
  const data = contentType.includes('application/json')
    ? await response.json().catch(() => null)
    : await response.text().catch(() => null)

  if (!response.ok) {
    throw new ApiError(formatApiError(data, `Request failed (${response.status})`), response.status, data)
  }

  return data
}
