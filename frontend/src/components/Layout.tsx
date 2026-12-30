import React, { useState } from 'react';
import { NavLink, useNavigate } from 'react-router-dom';
import {
  AlertCircle,
  BookOpen,
  Building2,
  CheckSquare,
  Compass,
  FileText,
  FlaskConical,
  LayoutDashboard,
  LogOut,
  Menu,
  Mic,
  Plus,
  Route,
  X,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { StatusBadge } from './Badges';
import type { LanguageCode } from '../types';

const navItems = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/assistant', label: 'Voice Assistant', icon: Mic },
  { to: '/profile', label: 'Business Profile', icon: Building2 },
  { to: '/journey', label: 'Journey Progress', icon: Route },
  { to: '/missing-info', label: 'Missing Information', icon: AlertCircle },
  { to: '/checklist', label: 'Document Checklist', icon: CheckSquare },
  { to: '/mock-application', label: 'Mock Application', icon: FileText },
  { to: '/knowledge', label: 'Knowledge Sources', icon: BookOpen },
  { to: '/referral', label: 'Referral / Escalation', icon: Compass },
  { to: '/testing', label: 'Testing & Evaluation', icon: FlaskConical },
];

export const AppLayout: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const {
    user,
    business,
    businesses,
    businessId,
    selectBusiness,
    createNewBusiness,
    language,
    setLanguage,
    isSimulatedAi,
    providerMode,
    logout,
    missingMandatoryCount,
  } = useApp();
  const navigate = useNavigate();

  const handleNewBiz = async () => {
    const id = await createNewBusiness('New MSME Inquiry');
    if (id) navigate('/assistant');
  };

  return (
    <div className="min-h-screen bg-slate-50 flex">
      {/* Mobile overlay */}
      {sidebarOpen && (
        <div
          className="fixed inset-0 z-30 bg-slate-900/50 lg:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed inset-y-0 left-0 z-40 w-68 max-w-[272px] bg-navy-900 text-slate-100 flex flex-col transition-transform duration-200 lg:static lg:translate-x-0 ${
          sidebarOpen ? 'translate-x-0' : '-translate-x-full'
        }`}
      >
        <div className="flex items-center justify-between px-5 py-4 border-b border-white/10">
          <button
            onClick={() => navigate('/dashboard')}
            className="flex items-center gap-2.5 text-left"
          >
            <div className="h-9 w-9 rounded-xl bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center shadow-lg">
              <Mic className="h-5 w-5 text-white" />
            </div>
            <div>
              <div className="font-bold text-sm tracking-tight text-white">MSME Saathi AI</div>
              <div className="text-[11px] text-blue-200/80">EY Techathon 7</div>
            </div>
          </button>
          <button className="lg:hidden text-slate-300" onClick={() => setSidebarOpen(false)}>
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Active Business Switcher */}
        <div className="px-4 py-3 border-b border-white/10">
          <div className="text-[10px] uppercase tracking-wider font-semibold text-slate-400 mb-1.5">
            Active Business Profile
          </div>
          <select
            value={businessId || ''}
            onChange={(e) => selectBusiness(Number(e.target.value))}
            className="w-full rounded-lg bg-navy-800 border border-white/10 px-2.5 py-2 text-xs text-white focus:outline-none focus:ring-2 focus:ring-blue-500"
          >
            {businesses.map((b) => (
              <option key={b.id} value={b.id}>
                {b.business_name || `Business #${b.id}`} {b.district ? `(${b.district})` : ''}
              </option>
            ))}
          </select>
          <button
            onClick={handleNewBiz}
            className="mt-2 w-full flex items-center justify-center gap-1.5 rounded-lg bg-white/10 hover:bg-white/15 px-3 py-1.5 text-xs font-medium text-blue-100 transition"
          >
            <Plus className="h-3.5 w-3.5" /> Start New Business Journey
          </button>
        </div>

        {/* Nav */}
        <nav className="flex-1 overflow-y-auto px-3 py-3 space-y-0.5">
          {navItems.map(({ to, label, icon: Icon }) => (
            <NavLink
              key={to}
              to={to}
              onClick={() => setSidebarOpen(false)}
              className={({ isActive }) =>
                `flex items-center justify-between rounded-xl px-3 py-2.5 text-xs font-medium transition ${
                  isActive
                    ? 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white shadow'
                    : 'text-slate-300 hover:bg-white/5 hover:text-white'
                }`
              }
            >
              <span className="flex items-center gap-2.5">
                <Icon className="h-4 w-4 shrink-0" />
                {label}
              </span>
              {to === '/missing-info' && missingMandatoryCount > 0 && (
                <span className="rounded-full bg-amber-400/20 text-amber-300 px-1.5 py-0.5 text-[10px] font-bold">
                  {missingMandatoryCount}
                </span>
              )}
            </NavLink>
          ))}
        </nav>

        {/* User Footer */}
        <div className="p-4 border-t border-white/10 flex items-center justify-between gap-2">
          <div className="min-w-0">
            <div className="text-xs font-semibold text-white truncate">{user?.name || 'Demo User'}</div>
            <div className="text-[11px] text-slate-400 truncate">
              {business?.msme_classification ? `${business.msme_classification} tier` : 'Classification pending'}
            </div>
          </div>
          <button
            onClick={() => {
              logout();
              navigate('/login');
            }}
            title="Switch user / exit demo"
            className="rounded-lg p-2 text-slate-400 hover:bg-white/10 hover:text-white transition"
          >
            <LogOut className="h-4 w-4" />
          </button>
        </div>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="sticky top-0 z-20 bg-white/90 backdrop-blur border-b border-slate-200 px-4 lg:px-6 py-3 flex flex-wrap items-center justify-between gap-3">
          <div className="flex items-center gap-3">
            <button
              className="lg:hidden rounded-lg p-2 text-slate-700 hover:bg-slate-100"
              onClick={() => setSidebarOpen(true)}
            >
              <Menu className="h-5 w-5" />
            </button>
            <div className="flex flex-wrap items-center gap-2">
              <StatusBadge variant={business?.detected_journey_code === 'udyam_assist' ? 'verified' : business?.detected_journey_code === 'unsupported_referral' ? 'warning' : 'provisional'}>
                {business?.detected_journey_code === 'udyam_assist'
                  ? 'Journey: UAP (Informal)'
                  : business?.detected_journey_code === 'unsupported_referral'
                  ? 'Journey: Referral / Escalation'
                  : 'Journey: Udyam (Provisional)'}
              </StatusBadge>
              <StatusBadge variant={isSimulatedAi ? 'demo' : 'verified'}>
                {isSimulatedAi ? 'Demo Mode (Deterministic AI)' : `Live LLM (${providerMode.toUpperCase()})`}
              </StatusBadge>
              <StatusBadge variant="mock">Mock Draft Only — Never Submitted</StatusBadge>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <span className="text-xs text-slate-500 hidden sm:inline">Language:</span>
            {(['en', 'hi', 'hinglish'] as LanguageCode[]).map((lang) => (
              <button
                key={lang}
                onClick={() => setLanguage(lang)}
                className={`rounded-lg px-2.5 py-1 text-xs font-semibold transition ${
                  language === lang
                    ? 'bg-navy-900 text-white'
                    : 'bg-slate-100 text-slate-600 hover:bg-slate-200'
                }`}
              >
                {lang === 'en' ? 'EN' : lang === 'hi' ? 'हिन्दी' : 'Hinglish'}
              </button>
            ))}
          </div>
        </header>

        <main className="flex-1 p-4 lg:p-6 max-w-7xl w-full mx-auto">{children}</main>
      </div>
    </div>
  );
};
