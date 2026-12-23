import { apiRequest } from './client'

export const authApi = {
  login: (credentials) => apiRequest('/auth/login/', { method: 'POST', body: credentials, auth: false }),
  registerStudent: (data) => apiRequest('/auth/register/student/', { method: 'POST', body: data, auth: false }),
  registerCompany: (data) => apiRequest('/auth/register/company/', { method: 'POST', body: data, auth: false }),
  registerUniversity: (data) => apiRequest('/auth/register/university/', { method: 'POST', body: data, auth: false }),
  registerUniversityRepresentative: (data) => apiRequest('/auth/register/university-representative/', { method: 'POST', body: data, auth: false }),
  verifyEmail: (data) => apiRequest('/auth/email/verify/', { method: 'POST', body: data, auth: false }),
  resendVerification: (data) => apiRequest('/auth/email/verification/resend/', { method: 'POST', body: data, auth: false }),
  requestPasswordReset: (data) => apiRequest('/auth/password/reset/', { method: 'POST', body: data, auth: false }),
  confirmPasswordReset: (data) => apiRequest('/auth/password/reset/confirm/', { method: 'POST', body: data, auth: false }),
  getMe: () => apiRequest('/auth/me/'),
  logout: (refresh) => apiRequest('/auth/logout/', { method: 'POST', body: { refresh } }),
  changePassword: (data) => apiRequest('/auth/password/change/', { method: 'POST', body: data }),
}

export const taxonomyApi = {
  getCountries: () => apiRequest('/countries/', { auth: false }),
  getSpecialties: () => apiRequest('/specialties/', { auth: false }),
  getSkills: () => apiRequest('/skills/', { auth: false }),
  getDegrees: () => apiRequest('/degrees/', { auth: false }),
  getLanguages: () => apiRequest('/languages/', { auth: false }),
  getIndustries: () => apiRequest('/industries/', { auth: false }),
}

export const opportunitiesApi = {
  list: (params) => apiRequest('/opportunities/', { params, auth: false }),
  detail: (id) => apiRequest(`/opportunities/${id}/`, { auth: false }),
  eligibility: (id) => apiRequest(`/opportunities/${id}/eligibility/`),
  skillMatch: (id) => apiRequest(`/opportunities/${id}/skill-match/`),
  apply: (id, data) => apiRequest(`/opportunities/${id}/apply/`, { method: 'POST', body: data }),
  listSaved: () => apiRequest('/opportunities/saved/'),
  save: (opportunityId) => apiRequest('/opportunities/saved/', { method: 'POST', body: { opportunity: opportunityId } }),
  removeSaved: (savedId) => apiRequest(`/opportunities/saved/${savedId}/`, { method: 'DELETE' }),
}

export const organizationsApi = {
  listCompanies: (params) => apiRequest('/companies/', { params, auth: false }),
  getCompany: (id) => apiRequest(`/companies/${id}/`, { auth: false }),
  listUniversities: (params) => apiRequest('/universities/', { params, auth: false }),
  getUniversity: (id) => apiRequest(`/universities/${id}/`, { auth: false }),
}

export const studentApi = {
  getMe: () => apiRequest('/students/me/'),
  updateMe: (data) => apiRequest('/students/me/', { method: 'PATCH', body: data }),
  uploadCV: (file) => {
    const formData = new FormData()
    formData.append('cv', file)
    return apiRequest('/students/me/cv/', { method: 'POST', body: formData })
  },
  getDashboard: () => apiRequest('/students/me/dashboard/'),
  getApplications: () => apiRequest('/students/me/applications/'),
  getUniversityAnnouncements: () => apiRequest('/students/me/university-announcements/'),
  getUniversityReposts: () => apiRequest('/students/me/university-reposts/'),
  getProjects: () => apiRequest('/students/me/projects/'),
  createProject: (data) => apiRequest('/students/me/projects/', { method: 'POST', body: data }),
  deleteProject: (id) => apiRequest(`/students/me/projects/${id}/`, { method: 'DELETE' }),
  getExperiences: () => apiRequest('/students/me/experiences/'),
  createExperience: (data) => apiRequest('/students/me/experiences/', { method: 'POST', body: data }),
  deleteExperience: (id) => apiRequest(`/students/me/experiences/${id}/`, { method: 'DELETE' }),
  getPlacements: () => apiRequest('/me/placements/'),
  getConsents: () => apiRequest('/me/consents/'),
  grantConsent: (data) => apiRequest('/me/consents/', { method: 'POST', body: data }),
  revokeConsent: (id) => apiRequest(`/me/consents/${id}/revoke/`, { method: 'POST' }),
}

export const companyApi = {
  getMe: () => apiRequest('/companies/me/'),
  updateMe: (data) => apiRequest('/companies/me/', { method: 'PATCH', body: data }),
  getDashboard: () => apiRequest('/companies/me/dashboard/'),
  listOffers: () => apiRequest('/companies/me/opportunities/'),
  createOffer: (data) => apiRequest('/companies/me/opportunities/', { method: 'POST', body: data }),
  updateOffer: (id, data) => apiRequest(`/companies/me/opportunities/${id}/`, { method: 'PATCH', body: data }),
  deleteOffer: (id) => apiRequest(`/companies/me/opportunities/${id}/`, { method: 'DELETE' }),
  listApplicants: (params) => apiRequest('/companies/me/applicants/', { params }),
  requestUniversityValidation: (offerId, university) => apiRequest(`/companies/me/opportunities/${offerId}/university-validations/`, { method: 'POST', body: { university } }),
  changeApplicationStatus: (id, data) => apiRequest(`/applications/${id}/status/`, { method: 'PATCH', body: data }),
}

export const universityApi = {
  getMe: () => apiRequest('/universities/me/'),
  updateMe: (data) => apiRequest('/universities/me/', { method: 'PATCH', body: data }),
  getDashboard: () => apiRequest('/universities/me/dashboard/'),
  listRecommendations: () => apiRequest('/universities/me/recommended-opportunities/'),
  createRecommendation: (data) => apiRequest('/universities/me/recommended-opportunities/', { method: 'POST', body: data }),
  listPlacements: () => apiRequest('/universities/me/placements/'),
  listPartners: () => apiRequest('/universities/me/partner-companies/'),
  listRepresentatives: () => apiRequest('/universities/me/representatives/'),
  listAnnouncements: () => apiRequest('/universities/me/announcements/'),
  createAnnouncement: (data) => apiRequest('/universities/me/announcements/', { method: 'POST', body: data }),
  updateAnnouncement: (id, data) => apiRequest(`/universities/me/announcements/${id}/`, { method: 'PATCH', body: data }),
  deleteAnnouncement: (id) => apiRequest(`/universities/me/announcements/${id}/`, { method: 'DELETE' }),
  publishAnnouncement: (id) => apiRequest(`/universities/me/announcements/${id}/publish/`, { method: 'POST' }),
  listValidations: (params) => apiRequest('/universities/me/validations/', { params }),
  decideValidation: (id, data) => apiRequest(`/universities/me/validations/${id}/`, { method: 'PATCH', body: data }),
  listReposts: () => apiRequest('/universities/me/reposts/'),
  createRepost: (opportunity) => apiRequest('/universities/me/reposts/', { method: 'POST', body: { opportunity } }),
  removeRepost: (id) => apiRequest(`/universities/me/reposts/${id}/`, { method: 'DELETE' }),
}

export const applicationsApi = {
  detail: (id) => apiRequest(`/applications/${id}/`),
  withdraw: (id) => apiRequest(`/applications/${id}/withdraw/`, { method: 'POST' }),
}

export const notificationsApi = {
  list: () => apiRequest('/notifications/'),
  markRead: (id) => apiRequest(`/notifications/${id}/read/`, { method: 'PATCH' }),
  markAllRead: () => apiRequest('/notifications/read-all/', { method: 'POST' }),
  unreadCount: () => apiRequest('/notifications/unread-count/'),
}
