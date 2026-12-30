import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowRight, Mic, ShieldAlert } from 'lucide-react';
import { useApp } from '../context/AppContext';
import type { LanguageCode } from '../types';

export const LoginPage: React.FC = () => {
  const navigate = useNavigate();
  const { loginDemo, loading } = useApp();
  const [name, setName] = useState('Rajesh Kumar');
  const [email, setEmail] = useState('');
  const [lang, setLang] = useState<LanguageCode>('en');
  const [err, setErr] = useState<string | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr(null);
    try {
      await loginDemo(`${name} (Demo)`, email.trim() || undefined, lang);
      navigate('/dashboard');
    } catch (ex: any) {
      setErr(ex?.message || 'Unable to start demo session. Is the FastAPI backend running?');
    }
  };

  return (
    <div className="min-h-screen gradient-hero flex items-center justify-center p-6">
      <div className="w-full max-w-md rounded-3xl bg-white p-8 shadow-2xl">
        <div className="flex items-center gap-3 mb-6">
          <div className="h-11 w-11 rounded-xl bg-gradient-to-br from-blue-600 to-purple-600 flex items-center justify-center">
            <Mic className="h-5 w-5 text-white" />
          </div>
          <div>
            <h1 className="text-xl font-bold text-navy-900">MSME Saathi AI</h1>
            <p className="text-xs text-slate-500">Demo Entry — No government login required</p>
          </div>
        </div>

        <div className="rounded-xl border border-amber-200 bg-amber-50 p-3 text-xs text-amber-900 flex gap-2 mb-5">
          <ShieldAlert className="h-4 w-4 shrink-0 mt-0.5 text-amber-700" />
          <span>
            This demo workspace uses fictional MSME profiles and local SQLite persistence. It never
            submits applications to any government portal.
          </span>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Entrepreneur Name</label>
            <input
              type="text"
              required
              value={name}
              onChange={(e) => setName(e.target.value)}
              className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1">Optional Email (Blank = Fresh Isolated Demo Session)</label>
            <input
              type="email"
              placeholder="Leave blank for isolated demo session"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="w-full rounded-xl border border-slate-300 px-3.5 py-2.5 text-sm focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100"
            />
          </div>
          <div>
            <label className="block text-xs font-semibold text-slate-700 mb-1.5">Preferred Language</label>
            <div className="grid grid-cols-3 gap-2">
              {(
                [
                  ['en', 'English'],
                  ['hi', 'हिन्दी'],
                  ['hinglish', 'Hinglish'],
                ] as [LanguageCode, string][]
              ).map(([code, label]) => (
                <button
                  type="button"
                  key={code}
                  onClick={() => setLang(code)}
                  className={`rounded-xl border py-2 text-xs font-semibold transition ${
                    lang === code
                      ? 'border-blue-600 bg-blue-50 text-blue-700'
                      : 'border-slate-200 text-slate-600 hover:bg-slate-50'
                  }`}
                >
                  {label}
                </button>
              ))}
            </div>
          </div>

          {err && <div className="rounded-xl bg-rose-50 border border-rose-200 p-3 text-xs text-rose-700">{err}</div>}

          <button
            type="submit"
            disabled={loading}
            className="w-full flex items-center justify-center gap-2 rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 py-3 text-sm font-semibold text-white shadow transition disabled:opacity-60"
          >
            {loading ? 'Starting workspace...' : 'Enter Dashboard'} <ArrowRight className="h-4 w-4" />
          </button>
        </form>

        <button
          onClick={() => navigate('/')}
          className="mt-4 w-full text-center text-xs text-slate-500 hover:text-slate-700"
        >
          ← Back to landing page
        </button>
      </div>
    </div>
  );
};
