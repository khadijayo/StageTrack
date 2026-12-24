import { useEffect, useState } from 'react'
import { Link, NavLink, Outlet, useNavigate } from 'react-router-dom'
import { notificationsApi } from '../api/endpoints'
import { useAuth } from '../context/AuthContext'
import { useLanguage } from '../context/LanguageContext'
import BrandLogo from './BrandLogo'
import Icon from './Icon'

const SIDEBAR_MENUS = {
  STUDENT: [
    { to: '/student', icon: 'dashboard', labelKey: 'sidebar.dashboard', end: true },
    { to: '/student/applications', icon: 'description', labelKey: 'sidebar.applications' },
    { to: '/student/saved', icon: 'bookmark', labelKey: 'sidebar.saved' },
    { to: '/student/profile', icon: 'person', labelKey: 'sidebar.profile' },
    { to: '/student/placements', icon: 'verified_user', labelKey: 'sidebar.placements' },
    { to: '/settings', icon: 'settings', labelKey: 'sidebar.settings' },
  ],
  COMPANY: [
    { to: '/company', icon: 'business_center', labelKey: 'sidebar.dashboard', end: true },
    { to: '/company/offers/new', icon: 'add_circle', labelKey: 'sidebar.postOffer' },
    { to: '/company/offers', icon: 'work_outline', labelKey: 'sidebar.manageOffers', end: true },
    { to: '/company/applicants', icon: 'group', labelKey: 'sidebar.candidates' },
    { to: '/company/profile', icon: 'verified', labelKey: 'sidebar.companyProfile' },
    { to: '/settings', icon: 'settings', labelKey: 'sidebar.settings' },
  ],
  UNIVERSITY_REPRESENTATIVE: [
    { to: '/university', icon: 'account_balance', labelKey: 'sidebar.dashboard', end: true },
    { to: '/university/recommendations', icon: 'recommend', labelKey: 'sidebar.recommended' },
    { to: '/university/partners', icon: 'handshake', labelKey: 'sidebar.partners' },
    { to: '/university/placements', icon: 'school', labelKey: 'sidebar.uniPlacements' },
    { to: '/university/profile', icon: 'domain', labelKey: 'sidebar.uniProfile' },
    { to: '/settings', icon: 'settings', labelKey: 'sidebar.settings' },
  ],
}

export default function AppShell() {
  const { user, isAuthenticated, logout } = useAuth()
  const { lang, setLang, t } = useLanguage()
  const navigate = useNavigate()

  const [collapsed, setCollapsed] = useState(false)
  const [mobileDrawerOpen, setMobileDrawerOpen] = useState(false)
  const [notifOpen, setNotifOpen] = useState(false)
  const [notifications, setNotifications] = useState([])

  useEffect(() => {
    if (!isAuthenticated) {
      setNotifications([])
      return
    }
    notificationsApi
      .list()
      .then((res) => setNotifications(res?.results || res || []))
      .catch(() => {})
  }, [isAuthenticated])

  const unreadCount = notifications.filter((n) => !n.is_read).length

  const handleMarkRead = async (id) => {
    try {
      await notificationsApi.markRead(id)
      setNotifications((prev) => prev.map((n) => (n.id === id ? { ...n, is_read: true } : n)))
    } catch {
      // ignore
    }
  }

  const handleMarkAllRead = async () => {
    try {
      await notificationsApi.markAllRead()
      setNotifications((prev) => prev.map((n) => ({ ...n, is_read: true })))
    } catch {
      // ignore
    }
  }

  const handleLogout = async () => {
    await logout()
    navigate('/')
  }

  const roleMenu = user?.role ? SIDEBAR_MENUS[user.role] || [] : []
  const roleHeading =
    user?.role === 'STUDENT'
      ? t('sidebar.studentHeading')
      : user?.role === 'COMPANY'
        ? t('sidebar.companyHeading')
        : t('sidebar.universityHeading')

  const workspaceHome =
    user?.role === 'STUDENT' ? '/student' : user?.role === 'COMPANY' ? '/company' : '/university'

  const navLinkClass = ({ isActive }) =>
    `px-3.5 py-1.5 rounded-full font-label text-label-lg transition-colors duration-state-change whitespace-nowrap ${
      isActive
        ? 'bg-light-primary text-light-on-primary'
        : 'text-light-on-surface-variant hover:text-light-on-surface hover:bg-light-surface-container'
    }`

  return (
    <div className="min-h-screen flex flex-col bg-light-background text-light-on-background">
      {/* TOP NAVIGATION BAR */}
      <header className="sticky top-0 z-40 bg-light-surface border-b border-light-outline-variant">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            {isAuthenticated && (
              <button
                type="button"
                onClick={() => setMobileDrawerOpen((o) => !o)}
                aria-label="Toggle sidebar"
                className="lg:hidden inline-flex items-center justify-center w-9 h-9 rounded border border-light-outline-variant bg-light-surface text-light-on-surface hover:bg-light-surface-container"
              >
                <Icon name="menu" />
              </button>
            )}

            <Link
              to="/"
              className="flex items-center focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-light-primary rounded"
            >
              <BrandLogo className="h-12 w-auto" />
            </Link>
          </div>

          <nav aria-label="Primary" className="hidden md:flex items-center gap-1">
            <NavLink to="/" end className={navLinkClass}>
              {t('nav.home')}
            </NavLink>
            <NavLink to="/opportunities" className={navLinkClass}>
              {t('nav.opportunities')}
            </NavLink>
            <NavLink to="/companies" className={navLinkClass}>
              {t('nav.companies')}
            </NavLink>
            <NavLink to="/about" className={navLinkClass}>
              {t('nav.about')}
            </NavLink>
          </nav>

          <div className="flex items-center gap-2">
            {/* EN / FR Switch */}
            <div
              role="group"
              aria-label="Language selector"
              className="inline-flex items-center rounded border border-light-outline-variant bg-light-surface-container p-0.5"
            >
              <button
                type="button"
                onClick={() => setLang('en')}
                className={`px-2.5 py-1 rounded-sm font-label text-label-md transition-colors duration-state-change ${
                  lang === 'en'
                    ? 'bg-light-surface text-light-on-surface shadow-sm'
                    : 'text-light-on-surface-variant hover:text-light-on-surface'
                }`}
              >
                EN
              </button>
              <button
                type="button"
                onClick={() => setLang('fr')}
                className={`px-2.5 py-1 rounded-sm font-label text-label-md transition-colors duration-state-change ${
                  lang === 'fr'
                    ? 'bg-light-surface text-light-on-surface shadow-sm'
                    : 'text-light-on-surface-variant hover:text-light-on-surface'
                }`}
              >
                FR
              </button>
            </div>

            {!isAuthenticated ? (
              <div className="flex items-center gap-2">
                <Link
                  to="/login"
                  className="px-3.5 py-2 rounded border border-light-outline-variant bg-light-surface text-light-on-surface font-label text-label-lg hover:bg-light-surface-container transition-colors duration-state-change"
                >
                  {t('nav.login')}
                </Link>
                <Link
                  to="/register"
                  className="px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-lg hover:bg-light-primary-container transition-colors duration-state-change"
                >
                  {t('nav.signup')}
                </Link>
              </div>
            ) : (
              <div className="flex items-center gap-2 relative">
                {/* Notifications */}
                <button
                  type="button"
                  onClick={() => setNotifOpen((o) => !o)}
                  aria-label={t('nav.notifications')}
                  className="relative inline-flex items-center justify-center w-9 h-9 rounded border border-light-outline-variant bg-light-surface text-light-on-surface hover:bg-light-surface-container"
                >
                  <Icon name="notifications" className="text-[18px]" />
                  {unreadCount > 0 && (
                    <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-light-secondary" />
                  )}
                </button>

                {notifOpen && (
                  <div className="absolute right-0 top-12 w-80 bg-light-surface border border-light-outline-variant rounded-md shadow-lg z-50 overflow-hidden">
                    <div className="px-4 py-3 border-b border-light-outline-variant flex items-center justify-between">
                      <span className="font-label text-label-md text-light-on-surface">
                        {t('nav.notifications')}
                      </span>
                      {unreadCount > 0 && (
                        <button
                          type="button"
                          onClick={handleMarkAllRead}
                          className="font-label text-label-sm text-light-secondary hover:underline"
                        >
                          {t('nav.markAllRead')}
                        </button>
                      )}
                    </div>
                    <div className="max-h-72 overflow-y-auto divide-y divide-light-outline-variant">
                      {notifications.length === 0 ? (
                        <p className="p-4 font-body text-body-sm text-light-on-surface-variant text-center">
                          {t('nav.noNotifications')}
                        </p>
                      ) : (
                        notifications.slice(0, 8).map((n) => (
                          <button
                            key={n.id}
                            type="button"
                            onClick={() => handleMarkRead(n.id)}
                            className={`w-full text-left p-3 hover:bg-light-surface-container-low ${
                              !n.is_read ? 'bg-verified-bg/30' : ''
                            }`}
                          >
                            <p className="font-label text-label-md text-light-on-surface">{n.title}</p>
                            <p className="font-body text-body-sm text-light-on-surface-variant mt-0.5">
                              {n.message}
                            </p>
                          </button>
                        ))
                      )}
                    </div>
                  </div>
                )}

                <Link
                  to={workspaceHome}
                  className="hidden sm:inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full bg-verified-bg text-verified-text font-label text-label-md"
                >
                  {t(`roles.${user.role}`, user.role)}
                </Link>
                <button
                  type="button"
                  onClick={handleLogout}
                  className="px-3 py-1.5 rounded border border-light-outline-variant bg-light-surface text-light-on-surface-variant hover:text-light-on-surface font-label text-label-md"
                >
                  {t('nav.logout')}
                </button>
              </div>
            )}
          </div>
        </div>

        {/* Mobile nav row */}
        <div className="md:hidden border-t border-light-outline-variant px-4 py-2 flex items-center gap-2 overflow-x-auto bg-light-surface">
          <NavLink to="/" end className={navLinkClass}>
            {t('nav.home')}
          </NavLink>
          <NavLink to="/opportunities" className={navLinkClass}>
            {t('nav.opportunities')}
          </NavLink>
          <NavLink to="/companies" className={navLinkClass}>
            {t('nav.companies')}
          </NavLink>
          <NavLink to="/about" className={navLinkClass}>
            {t('nav.about')}
          </NavLink>
        </div>
      </header>

      {/* BODY SHELL */}
      <div className="flex flex-1 relative">
        {isAuthenticated && mobileDrawerOpen && (
          <div
            onClick={() => setMobileDrawerOpen(false)}
            className="fixed inset-0 z-30 bg-hero-bg/50 lg:hidden"
          />
        )}

        {isAuthenticated && (
          <aside
            aria-label="Workspace sidebar"
            className={`sidebar-panel fixed lg:sticky top-16 left-0 z-30 h-[calc(100vh-4rem)] bg-light-surface border-r border-light-outline-variant flex flex-col justify-between shrink-0 ${
              collapsed ? 'w-[72px]' : 'w-64'
            } ${mobileDrawerOpen ? 'translate-x-0' : '-translate-x-full lg:translate-x-0'}`}
          >
            <div className="p-3 flex flex-col gap-4 overflow-y-auto">
              <div className="flex items-center justify-between px-2 pt-1">
                {!collapsed && (
                  <span className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant">
                    {roleHeading}
                  </span>
                )}
                <button
                  type="button"
                  onClick={() => setCollapsed((c) => !c)}
                  aria-label={collapsed ? t('sidebar.expand') : t('sidebar.collapse')}
                  className="hidden lg:inline-flex items-center justify-center w-7 h-7 rounded hover:bg-light-surface-container text-light-on-surface-variant"
                >
                  <Icon name={collapsed ? 'chevron_right' : 'chevron_left'} className="text-[18px]" />
                </button>
              </div>

              <nav className="flex flex-col gap-1" aria-label="Workspace navigation">
                {roleMenu.map((item) => (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    end={item.end}
                    onClick={() => setMobileDrawerOpen(false)}
                    className={({ isActive }) =>
                      `flex items-center gap-3 px-3 py-2.5 rounded font-label text-label-lg transition-colors duration-state-change ${
                        isActive
                          ? 'bg-light-primary text-light-on-primary'
                          : 'text-light-on-surface-variant hover:bg-light-surface-container hover:text-light-on-surface'
                      }`
                    }
                  >
                    <Icon name={item.icon} />
                    {!collapsed && <span className="truncate">{t(item.labelKey)}</span>}
                  </NavLink>
                ))}
              </nav>
            </div>

            {!collapsed && (
              <div className="p-3 border-t border-light-outline-variant">
                <div className="px-2.5 py-2 rounded bg-light-surface-container-low border border-light-outline-variant">
                  <p className="font-label text-label-md text-light-on-surface truncate">
                    {user?.first_name || user?.last_name
                      ? `${user.first_name} ${user.last_name}`.trim()
                      : user?.email}
                  </p>
                  {!user?.is_demo_account && (
                    <p className="font-body text-body-sm text-light-on-surface-variant truncate">
                      {user?.email}
                    </p>
                  )}
                </div>
              </div>
            )}
          </aside>
        )}

        <main className="flex-1 min-w-0 flex flex-col">
          <div className="flex-1">
            <Outlet />
          </div>

          <footer className="border-t border-light-outline-variant bg-light-surface mt-12">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 py-10 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-8">
              <div>
                <BrandLogo className="h-16 w-auto mb-3" />
                <p className="font-body text-body-sm text-light-on-surface-variant">
                  {t('footer.desc')}
                </p>
              </div>
              <div>
                <h3 className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant mb-3">
                  {t('footer.discover')}
                </h3>
                <ul className="flex flex-col gap-2 font-body text-body-sm text-light-on-surface">
                  <li>
                    <Link to="/opportunities" className="hover:underline">
                      {t('nav.opportunities')}
                    </Link>
                  </li>
                  <li>
                    <Link to="/opportunities#institutions" className="hover:underline">
                      {t('footer.institutions')}
                    </Link>
                  </li>
                  <li>
                    <Link to="/companies" className="hover:underline">
                      {t('nav.companies')}
                    </Link>
                  </li>
                </ul>
              </div>
              <div>
                <h3 className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant mb-3">
                  {t('footer.forStudents')}
                </h3>
                <ul className="flex flex-col gap-2 font-body text-body-sm text-light-on-surface">
                  <li>
                    <Link to="/student/applications" className="hover:underline">
                      {t('footer.apps')}
                    </Link>
                  </li>
                  <li>
                    <Link to="/student/saved" className="hover:underline">
                      {t('footer.saved')}
                    </Link>
                  </li>
                  <li>
                    <Link to="/about" className="hover:underline">
                      {t('footer.elig')}
                    </Link>
                  </li>
                </ul>
              </div>
              <div>
                <h3 className="font-label text-label-sm uppercase tracking-wider text-light-on-surface-variant mb-3">
                  {t('footer.platform')}
                </h3>
                <ul className="flex flex-col gap-2 font-body text-body-sm text-light-on-surface">
                  <li>
                    <Link to="/about" className="hover:underline">
                      {t('footer.about')}
                    </Link>
                  </li>
                  <li>
                    <Link to="/login" className="hover:underline">
                      {t('nav.login')}
                    </Link>
                  </li>
                  <li>
                    <Link to="/register" className="hover:underline">
                      {t('nav.signup')}
                    </Link>
                  </li>
                </ul>
              </div>
            </div>
            <div className="border-t border-light-outline-variant py-4 px-4 sm:px-6 max-w-7xl mx-auto flex flex-col sm:flex-row items-center justify-between gap-2 font-body text-body-sm text-light-on-surface-variant">
              <span>{t('footer.copy')}</span>
              <span className="font-mono text-mono-sm">Django REST · React</span>
            </div>
          </footer>
        </main>
      </div>
    </div>
  )
}
