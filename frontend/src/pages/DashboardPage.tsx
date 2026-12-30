import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
  AlertCircle,
  ArrowRight,
  CheckSquare,
  Compass,
  FileText,
  FlaskConical,
  Mic,
  Route,
  Sparkles,
} from 'lucide-react';
import { useApp } from '../context/AppContext';
import { StatusBadge } from '../components/Badges';

export const DashboardPage: React.FC = () => {
  const navigate = useNavigate();
  const {
    business,
    journey,
    progress,
    docReadiness,
    missingMandatoryCount,
    latestInteraction,
    createNewBusiness,
  } = useApp();

  const completion = progress?.completion_percent ?? 0;

  return (
    <div className="space-y-6">
      {/* Header Banner */}
      <div className="rounded-2xl bg-gradient-to-r from-navy-900 via-navy-800 to-indigo-900 text-white p-6 shadow-soft flex flex-col lg:flex-row lg:items-center lg:justify-between gap-5">
        <div>
          <div className="flex flex-wrap items-center gap-2 mb-2">
            <span className="rounded-full bg-white/10 px-2.5 py-0.5 text-[11px] font-semibold text-blue-200">
              {business?.business_name || 'Untitled Business Inquiry'}
            </span>
            {business?.district && (
              <span className="rounded-full bg-white/10 px-2.5 py-0.5 text-[11px] text-slate-200">
                {business.district}, {business.state}
              </span>
            )}
            <span className="rounded-full bg-emerald-400/20 text-emerald-200 px-2.5 py-0.5 text-[11px] font-semibold">
              {business?.msme_classification || 'Classification Pending'}
            </span>
          </div>
          <h1 className="text-2xl font-bold tracking-tight">
            {journey?.title || 'Udyam Registration (MSME) [PROVISIONAL]'}
          </h1>
          <p className="mt-1.5 text-sm text-blue-100/90 max-w-2xl">
            {progress?.next_recommended_action || 'Speak or type your business requirement to begin.'}
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5 shrink-0">
          <button
            onClick={() => navigate('/assistant')}
            className="inline-flex items-center gap-2 rounded-xl bg-blue-500 hover:bg-blue-400 px-4 py-2.5 text-sm font-semibold text-white transition shadow"
          >
            <Mic className="h-4 w-4" /> Open Voice Assistant
          </button>
          <button
            onClick={async () => {
              const id = await createNewBusiness('Fresh Business Inquiry');
              if (id) navigate('/assistant');
            }}
            className="inline-flex items-center gap-2 rounded-xl bg-white/10 hover:bg-white/20 px-4 py-2.5 text-sm font-semibold text-white transition"
          >
            Try Blank Scenario
          </button>
        </div>
      </div>

      {/* KPI Cards */}
      <div className="grid sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
          <div className="flex items-center justify-between text-xs font-semibold text-slate-500">
            <span>Workflow Completion</span>
            <Route className="h-4 w-4 text-blue-600" />
          </div>
          <div className="mt-2 text-3xl font-extrabold text-navy-900">{completion}%</div>
          <div className="mt-3 h-2 w-full rounded-full bg-slate-100 overflow-hidden">
            <div
              className="h-full rounded-full bg-gradient-to-r from-blue-600 to-purple-600 transition-all duration-500"
              style={{ width: `${completion}%` }}
            />
          </div>
          <div className="mt-2 text-[11px] text-slate-500">Step {progress?.current_step ?? 1} of 6</div>
        </div>

        <button
          onClick={() => navigate('/missing-info')}
          className="text-left rounded-2xl border border-slate-200 bg-white p-5 shadow-soft hover:border-amber-300 transition"
        >
          <div className="flex items-center justify-between text-xs font-semibold text-slate-500">
            <span>Missing Required Info</span>
            <AlertCircle className="h-4 w-4 text-amber-600" />
          </div>
          <div className="mt-2 text-3xl font-extrabold text-navy-900">{missingMandatoryCount}</div>
          <div className="mt-2 text-xs text-slate-600">
            {missingMandatoryCount === 0
              ? 'All mandatory details collected'
              : 'Click to answer remaining gaps →'}
          </div>
        </button>

        <button
          onClick={() => navigate('/checklist')}
          className="text-left rounded-2xl border border-slate-200 bg-white p-5 shadow-soft hover:border-emerald-300 transition"
        >
          <div className="flex items-center justify-between text-xs font-semibold text-slate-500">
            <span>Document Readiness</span>
            <CheckSquare className="h-4 w-4 text-emerald-600" />
          </div>
          <div className="mt-2 text-3xl font-extrabold text-navy-900">
            {docReadiness.ready} / {docReadiness.total}
          </div>
          <div className="mt-2 text-xs text-slate-600">Paperless Udyam details ready</div>
        </button>

        <button
          onClick={() => navigate('/mock-application')}
          className="text-left rounded-2xl border border-slate-200 bg-white p-5 shadow-soft hover:border-purple-300 transition"
        >
          <div className="flex items-center justify-between text-xs font-semibold text-slate-500">
            <span>Draft Status</span>
            <FileText className="h-4 w-4 text-purple-600" />
          </div>
          <div className="mt-3">
            <StatusBadge variant="mock">MOCK — NOT SUBMITTED</StatusBadge>
          </div>
          <div className="mt-2 text-xs text-slate-600">Edit, validate & download PDF →</div>
        </button>
      </div>

      {/* Main Split */}
      <div className="grid lg:grid-cols-12 gap-6">
        <div className="lg:col-span-7 rounded-2xl border border-slate-200 bg-white p-6 shadow-soft">
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-bold text-navy-900 flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-purple-600" /> Latest AI Interaction
            </h2>
            <button
              onClick={() => navigate('/assistant')}
              className="text-xs font-semibold text-blue-700 hover:underline flex items-center gap-1"
            >
              Continue chat <ArrowRight className="h-3 w-3" />
            </button>
          </div>
          {latestInteraction ? (
            <div className="rounded-xl bg-slate-50 border border-slate-200 p-4 text-sm text-slate-800 whitespace-pre-line leading-relaxed">
              <div className="flex items-center justify-between text-[11px] text-slate-500 mb-2">
                <span className="uppercase font-semibold">{latestInteraction.role}</span>
                <span>Language: {latestInteraction.language.toUpperCase()}</span>
              </div>
              {latestInteraction.content}
            </div>
          ) : (
            <div className="rounded-xl border border-dashed border-slate-300 p-6 text-center">
              <p className="text-sm text-slate-600">
                No conversation recorded yet for this business profile.
              </p>
              <button
                onClick={() => navigate('/assistant')}
                className="mt-3 inline-flex items-center gap-1.5 rounded-xl bg-blue-600 hover:bg-blue-500 px-4 py-2 text-xs font-semibold text-white transition"
              >
                <Mic className="h-3.5 w-3.5" /> Speak or Type Requirement
              </button>
            </div>
          )}
        </div>

        <div className="lg:col-span-5 rounded-2xl border border-slate-200 bg-white p-6 shadow-soft">
          <h2 className="text-base font-bold text-navy-900 mb-4">Quick Navigation</h2>
          <div className="space-y-2.5">
            {[
              { label: 'Update Business Profile & Classification', to: '/profile', icon: Route },
              { label: 'Inspect Evidence-Backed Document Checklist', to: '/checklist', icon: CheckSquare },
              { label: 'Preview & Export Mock Application PDF', to: '/mock-application', icon: FileText },
              { label: 'View Official Portals & DIC Escalation', to: '/referral', icon: Compass },
              { label: 'Run 34-Scenario Evaluation Suite', to: '/testing', icon: FlaskConical },
            ].map((item) => (
              <button
                key={item.to}
                onClick={() => navigate(item.to)}
                className="w-full flex items-center justify-between rounded-xl border border-slate-200 hover:border-blue-300 hover:bg-blue-50/40 px-4 py-3 text-left text-sm font-medium text-navy-900 transition"
              >
                <span className="flex items-center gap-2.5">
                  <item.icon className="h-4 w-4 text-blue-600" />
                  {item.label}
                </span>
                <ArrowRight className="h-4 w-4 text-slate-400" />
              </button>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
};
