import { Navigate, Outlet } from 'react-router-dom'
import { useAuth } from '../context/AuthContext'
import { useLanguage } from '../context/LanguageContext'

export function roleHomePath(role) {
  if (role === 'STUDENT') return '/student'
  if (role === 'COMPANY') return '/company'
  if (role === 'UNIVERSITY_REPRESENTATIVE') return '/university'
  return '/'
}

export default function ProtectedRoute({ allowedRoles }) {
  const { user, loading, isAuthenticated } = useAuth()
  const { t } = useLanguage()

  if (loading) {
    return (
      <div className="p-12 text-center font-body text-body-md text-light-on-surface-variant">
        {t('common.loading')}
      </div>
    )
  }

  if (!isAuthenticated) {
    return <Navigate to="/login" replace />
  }

  if (allowedRoles && !allowedRoles.includes(user.role)) {
    return <Navigate to={roleHomePath(user.role)} replace />
  }

  return <Outlet />
}
