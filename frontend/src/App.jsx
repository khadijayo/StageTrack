import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom'
import AppShell from './components/AppShell'
import ProtectedRoute from './components/ProtectedRoute'
import { AuthProvider } from './context/AuthContext'
import { LanguageProvider } from './context/LanguageContext'
import AboutPage from './pages/AboutPage'
import CompaniesPage from './pages/CompaniesPage'
import CompanyProfilePage from './pages/CompanyProfilePage'
import HomePage from './pages/HomePage'
import LoginPage from './pages/LoginPage'
import OpportunitiesPage from './pages/OpportunitiesPage'
import RegisterPage from './pages/RegisterPage'
import { ForgotPasswordPage, ResetPasswordPage, VerifyEmailPage } from './pages/AccountEmailPages'
import SettingsPage from './pages/SettingsPage'
import CompanyApplicantsPage from './pages/company/CompanyApplicantsPage'
import CompanyDashboardPage from './pages/company/CompanyDashboardPage'
import CompanyOffersPage from './pages/company/CompanyOffersPage'
import CompanyProfileEditorPage from './pages/company/CompanyProfileEditorPage'
import StudentApplicationsPage from './pages/student/StudentApplicationsPage'
import StudentDashboardPage from './pages/student/StudentDashboardPage'
import StudentPlacementsPage from './pages/student/StudentPlacementsPage'
import StudentProfilePage from './pages/student/StudentProfilePage'
import StudentSavedPage from './pages/student/StudentSavedPage'
import UniversityDashboardPage from './pages/university/UniversityDashboardPage'
import UniversityPartnersPage from './pages/university/UniversityPartnersPage'
import UniversityPlacementsPage from './pages/university/UniversityPlacementsPage'
import UniversityProfileEditorPage from './pages/university/UniversityProfileEditorPage'
import UniversityRecommendationsPage from './pages/university/UniversityRecommendationsPage'

export default function App() {
  return (
    <LanguageProvider>
      <AuthProvider>
        <BrowserRouter>
          <Routes>
            <Route path="/login" element={<LoginPage />} />
            <Route path="/register" element={<RegisterPage />} />
            <Route path="/verify-email" element={<VerifyEmailPage />} />
            <Route path="/forgot-password" element={<ForgotPasswordPage />} />
            <Route path="/reset-password" element={<ResetPasswordPage />} />

            <Route element={<AppShell />}>
              <Route path="/" element={<HomePage />} />
              <Route path="/opportunities" element={<OpportunitiesPage />} />
              <Route path="/companies" element={<CompaniesPage />} />
              <Route path="/companies/:id" element={<CompanyProfilePage />} />
              <Route path="/about" element={<AboutPage />} />

              <Route element={<ProtectedRoute allowedRoles={['STUDENT', 'COMPANY', 'UNIVERSITY']} />}>
                <Route path="/settings" element={<SettingsPage />} />
              </Route>

              <Route element={<ProtectedRoute allowedRoles={['STUDENT']} />}>
                <Route path="/student" element={<StudentDashboardPage />} />
                <Route path="/student/applications" element={<StudentApplicationsPage />} />
                <Route path="/student/saved" element={<StudentSavedPage />} />
                <Route path="/student/profile" element={<StudentProfilePage />} />
                <Route path="/student/placements" element={<StudentPlacementsPage />} />
              </Route>

              <Route element={<ProtectedRoute allowedRoles={['COMPANY']} />}>
                <Route path="/company" element={<CompanyDashboardPage />} />
                <Route path="/company/offers" element={<CompanyOffersPage />} />
                <Route path="/company/offers/new" element={<CompanyOffersPage />} />
                <Route path="/company/applicants" element={<CompanyApplicantsPage />} />
                <Route path="/company/profile" element={<CompanyProfileEditorPage />} />
              </Route>

              <Route element={<ProtectedRoute allowedRoles={['UNIVERSITY']} />}>
                <Route path="/university" element={<UniversityDashboardPage />} />
                <Route path="/university/recommendations" element={<UniversityRecommendationsPage />} />
                <Route path="/university/partners" element={<UniversityPartnersPage />} />
                <Route path="/university/placements" element={<UniversityPlacementsPage />} />
                <Route path="/university/profile" element={<UniversityProfileEditorPage />} />
              </Route>

              <Route path="*" element={<Navigate to="/" replace />} />
            </Route>
          </Routes>
        </BrowserRouter>
      </AuthProvider>
    </LanguageProvider>
  )
}
