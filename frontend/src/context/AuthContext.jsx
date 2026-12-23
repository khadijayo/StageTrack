import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { tokenStorage } from '../api/client'
import { authApi } from '../api/endpoints'

const AuthContext = createContext(null)

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null)
  const [loading, setLoading] = useState(true)

  const refreshUser = useCallback(async () => {
    const access = tokenStorage.getAccess()
    if (!access) {
      setUser(null)
      setLoading(false)
      return null
    }
    try {
      const me = await authApi.getMe()
      setUser(me)
      return me
    } catch {
      tokenStorage.clear()
      setUser(null)
      return null
    } finally {
      setLoading(false)
    }
  }, [])

  useEffect(() => {
    refreshUser()
  }, [refreshUser])

  const login = useCallback(async (email, password) => {
    const tokens = await authApi.login({ email: email.trim().toLowerCase(), password })
    tokenStorage.setTokens(tokens)
    const me = await authApi.getMe()
    setUser(me)
    return me
  }, [])

  const registerAndLogin = useCallback(async (role, payload) => {
    if (role === 'STUDENT') {
      await authApi.registerStudent(payload)
    } else if (role === 'COMPANY') {
      await authApi.registerCompany(payload)
    } else if (role === 'UNIVERSITY') {
      await authApi.registerUniversity(payload)
    } else if (role === 'UNIVERSITY_REPRESENTATIVE') {
      await authApi.registerUniversityRepresentative(payload)
    } else {
      throw new Error('Invalid account role.')
    }
    return { email: payload.email }
  }, [])

  const logout = useCallback(async () => {
    const refresh = tokenStorage.getRefresh()
    try {
      if (refresh) await authApi.logout(refresh)
    } catch {
      // Clear local session regardless of backend status
    } finally {
      tokenStorage.clear()
      setUser(null)
    }
  }, [])

  const value = useMemo(
    () => ({
      user,
      loading,
      isAuthenticated: Boolean(user),
      login,
      registerAndLogin,
      logout,
      refreshUser,
    }),
    [user, loading, login, registerAndLogin, logout, refreshUser],
  )

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>
}

export function useAuth() {
  const ctx = useContext(AuthContext)
  if (!ctx) throw new Error('useAuth must be used within AuthProvider')
  return ctx
}
