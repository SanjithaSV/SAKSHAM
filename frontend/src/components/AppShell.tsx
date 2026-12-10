import React, { useState } from 'react';
import { Link, NavLink, useNavigate } from 'react-router-dom';
import {
  BookOpen,
  Briefcase,
  Calendar,
  CheckSquare,
  FileSearch,
  FileText,
  FolderLock,
  HelpingHand,
  LayoutDashboard,
  LogOut,
  Menu,
  MessageSquare,
  PenTool,
  Search,
  Settings,
  Shield,
  Sparkles,
  UserCheck,
  Users,
  X,
} from 'lucide-react';
import { useAuth } from '../context/AuthContext';
import { t } from '../i18n/translations';
import { LanguageSelector, SakshamLogo, VerificationBadge } from './DesignSystem';

export const PublicHeader: React.FC = () => {
  const { user, language, setLanguage } = useAuth();
  const navigate = useNavigate();

  return (
    <header className="sticky top-0 z-30 border-b border-indigoDeep-100/80 bg-surfaceWarm/95 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-4 py-3.5 sm:px-6 lg:px-8">
        <Link to="/" className="focus:outline-none">
          <SakshamLogo />
        </Link>

        <nav className="hidden md:flex items-center gap-6 text-sm font-semibold text-charcoal-muted">
          <Link to="/get-help" className="hover:text-indigoDeep transition-colors">
            {t(language, 'navGetHelp')}
          </Link>
          <Link to="/rights" className="hover:text-indigoDeep transition-colors">
            {t(language, 'navRights')}
          </Link>
          <Link to="/find-lawyer" className="hover:text-indigoDeep transition-colors">
            {t(language, 'navFindLawyer')}
          </Link>
          <Link to="/legal-aid" className="hover:text-indigoDeep transition-colors">
            {t(language, 'navLegalAid')}
          </Link>
        </nav>

        <div className="flex items-center gap-2.5">
          <LanguageSelector language={language} onChange={setLanguage} />
          {user ? (
            <button
              onClick={() => navigate(user.role === 'LAWYER' ? '/lawyer/dashboard' : '/client/dashboard')}
              className="saksham-btn-primary text-xs sm:text-sm"
            >
              Go to {user.role === 'LAWYER' ? 'Lawyer Workspace' : 'My Dashboard'}
            </button>
          ) : (
            <div className="flex items-center gap-2">
              <Link to="/auth?mode=login" className="saksham-btn-secondary text-xs sm:text-sm py-2 px-3">
                {t(language, 'signIn')}
              </Link>
              <Link to="/get-help" className="hidden sm:inline-flex saksham-btn-teal text-xs sm:text-sm py-2 px-3.5">
                {t(language, 'ctaClient')}
              </Link>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};

export const AppShell: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const { user, logout, language, setLanguage, systemHealth } = useAuth();
  const [mobileOpen, setMobileOpen] = useState(false);
  const navigate = useNavigate();

  const isLawyer = user?.role === 'LAWYER';

  const clientNav = [
    { to: '/client/dashboard', label: t(language, 'navDashboard'), icon: LayoutDashboard },
    { to: '/get-help', label: t(language, 'navGetHelp'), icon: Sparkles },
    { to: '/rights', label: t(language, 'navRights'), icon: BookOpen },
    { to: '/client/documents', label: t(language, 'navDocuments'), icon: FolderLock },
    { to: '/client/cases', label: t(language, 'navCases'), icon: Briefcase },
    { to: '/find-lawyer', label: t(language, 'navFindLawyer'), icon: Users },
    { to: '/legal-aid', label: t(language, 'navLegalAid'), icon: HelpingHand },
    { to: '/client/profile', label: t(language, 'navProfile'), icon: Settings },
  ];

  const lawyerNav = [
    { to: '/lawyer/dashboard', label: 'Dashboard', icon: LayoutDashboard },
    { to: '/lawyer/cases', label: 'My Cases', icon: Briefcase },
    { to: '/lawyer/consultations', label: 'Consultation Requests', icon: UserCheck },
    { to: '/lawyer/evidence', label: 'Evidence Repository', icon: FolderLock },
    { to: '/lawyer/research', label: 'Legal Research', icon: FileSearch },
    { to: '/lawyer/drafting', label: 'Drafting Assistant', icon: PenTool },
    { to: '/lawyer/communication', label: 'Client Communication', icon: MessageSquare },
    { to: '/lawyer/appointments', label: 'Appointments', icon: Calendar },
    { to: '/lawyer/tasks', label: 'Tasks & Deadlines', icon: CheckSquare },
    { to: '/lawyer/profile', label: 'Professional Profile', icon: Settings },
  ];

  const navItems = isLawyer ? lawyerNav : clientNav;

  const handleLogout = async () => {
    await logout();
    navigate('/');
  };

  // If visitor is exploring public pages while unauthenticated, show clean Public layout
  if (!user) {
    return (
      <div className="min-h-screen flex flex-col bg-canvasWarm">
        <PublicHeader />
        <main className="flex-1">{children}</main>
      </div>
    );
  }

  return (
    <div className="min-h-screen flex bg-canvasWarm">
      {/* Desktop Persistent Sidebar */}
      <aside className="hidden lg:flex lg:w-64 lg:flex-col lg:fixed lg:inset-y-0 border-r border-indigoDeep-100 bg-surfaceWarm">
        <div className="flex items-center justify-between px-5 py-4 border-b border-indigoDeep-100/70">
          <Link to="/">
            <SakshamLogo compact />
          </Link>
        </div>

        <div className="px-4 py-3 border-b border-indigoDeep-100/60 bg-indigoDeep-50/50">
          <div className="text-xs font-bold uppercase tracking-wider text-tealMuted-700">
            {isLawyer ? 'Advocate Workspace' : 'Personal Assistance Centre'}
          </div>
          <div className="mt-0.5 text-sm font-bold text-indigoDeep truncate">{user.full_name}</div>
          {isLawyer && user.lawyer_profile && (
            <div className="mt-1.5">
              <VerificationBadge
                status={user.lawyer_profile.verification_status}
                isDemo={user.is_demo}
              />
            </div>
          )}
          {!isLawyer && user.is_demo && (
            <span className="mt-1 inline-block rounded bg-amber-100 px-1.5 py-0.5 text-[10px] font-bold text-amber-900">
              DEMO CLIENT ACCOUNT
            </span>
          )}
        </div>

        <nav className="flex-1 overflow-y-auto px-3 py-3 space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <NavLink
                key={item.to}
                to={item.to}
                className={({ isActive }) =>
                  `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-semibold transition-colors ${
                    isActive
                      ? 'bg-indigoDeep text-white shadow-sm'
                      : 'text-charcoal-muted hover:bg-indigoDeep-50 hover:text-indigoDeep'
                  }`
                }
              >
                <Icon className="h-4 w-4 shrink-0" />
                <span className="truncate">{item.label}</span>
              </NavLink>
            );
          })}
        </nav>

        <div className="p-3 border-t border-indigoDeep-100/70 space-y-2">
          <div className="rounded-lg bg-tealMuted-50 px-3 py-2 text-[11px] text-tealMuted-700">
            <div className="font-bold flex items-center gap-1">
              <Shield className="h-3.5 w-3.5" /> NALSA Helpline: 15100
            </div>
            <div>Women Helpline: 181 · Emergency: 112</div>
          </div>
          <button
            onClick={handleLogout}
            className="flex w-full items-center gap-2.5 rounded-lg px-3 py-2 text-sm font-semibold text-charcoal-muted hover:bg-red-50 hover:text-red-700 transition-colors"
          >
            <LogOut className="h-4 w-4" />
            <span>{t(language, 'signOut')}</span>
          </button>
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div className="fixed inset-0 bg-indigoDeep/40" onClick={() => setMobileOpen(false)} />
          <div className="relative flex w-72 max-w-xs flex-1 flex-col bg-surfaceWarm pb-4">
            <div className="flex items-center justify-between px-4 py-3.5 border-b border-indigoDeep-100">
              <SakshamLogo compact />
              <button
                onClick={() => setMobileOpen(false)}
                className="rounded-lg p-1.5 text-charcoal-muted hover:bg-indigoDeep-50"
                aria-label="Close navigation menu"
              >
                <X className="h-5 w-5" />
              </button>
            </div>
            <nav className="flex-1 overflow-y-auto px-3 py-3 space-y-1">
              {navItems.map((item) => {
                const Icon = item.icon;
                return (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    onClick={() => setMobileOpen(false)}
                    className={({ isActive }) =>
                      `flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-semibold ${
                        isActive ? 'bg-indigoDeep text-white' : 'text-charcoal hover:bg-indigoDeep-50'
                      }`
                    }
                  >
                    <Icon className="h-4 w-4 shrink-0" />
                    <span>{item.label}</span>
                  </NavLink>
                );
              })}
            </nav>
            <div className="px-3 pt-2 border-t border-indigoDeep-100">
              <button
                onClick={handleLogout}
                className="flex w-full items-center gap-2 rounded-lg px-3 py-2 text-sm font-semibold text-red-700 hover:bg-red-50"
              >
                <LogOut className="h-4 w-4" /> {t(language, 'signOut')}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Main Content Area */}
      <div className="flex flex-1 flex-col lg:pl-64">
        <header className="sticky top-0 z-20 flex items-center justify-between border-b border-indigoDeep-100/80 bg-surfaceWarm/95 px-4 py-3 backdrop-blur sm:px-6">
          <div className="flex items-center gap-3">
            <button
              onClick={() => setMobileOpen(true)}
              className="lg:hidden rounded-lg border border-indigoDeep-100 p-2 text-indigoDeep"
              aria-label="Open navigation menu"
            >
              <Menu className="h-5 w-5" />
            </button>
            <div className="hidden sm:flex items-center gap-2 text-xs font-medium text-charcoal-muted">
              <span className="inline-block h-2 w-2 rounded-full bg-tealMuted" />
              <span>
                {systemHealth?.ai_is_demo_mode
                  ? 'Grounded RAG Mode (Curated Indian Legal Corpus)'
                  : `AI Connected (${systemHealth?.ai_provider || 'Active'})`}
              </span>
            </div>
          </div>

          <div className="flex items-center gap-2.5">
            {user.client_profile?.safety_quick_exit_enabled && (
              <a
                href="https://www.google.com"
                rel="noreferrer"
                className="rounded-lg bg-red-600 px-3 py-1.5 text-xs font-bold text-white hover:bg-red-700"
                title="Immediately leave SAKSHAM to a neutral search page"
              >
                Quick Exit
              </a>
            )}
            <LanguageSelector language={language} onChange={setLanguage} />
          </div>
        </header>

        <main className="flex-1 px-4 py-6 sm:px-6 lg:px-8 max-w-7xl w-full mx-auto">{children}</main>
      </div>
    </div>
  );
};
