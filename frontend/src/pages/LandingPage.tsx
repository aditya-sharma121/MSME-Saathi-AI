import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
  ArrowRight,
  CheckCircle2,
  FileCheck2,
  Globe2,
  Mic,
  ShieldCheck,
  Sparkles,
} from 'lucide-react';
import { useApp } from '../context/AppContext';

export const LandingPage: React.FC = () => {
  const navigate = useNavigate();
  const { loginDemo } = useApp();

  const handleQuickDemo = async () => {
    await loginDemo('Rajesh Kumar (Demo)', 'demo.owner@msmesaathi.local', 'en');
    navigate('/dashboard');
  };

  return (
    <div className="min-h-screen bg-white text-slate-900">
      {/* Hero */}
      <div className="gradient-hero text-white">
        <header className="max-w-7xl mx-auto px-6 py-5 flex items-center justify-between">
          <div className="flex items-center gap-2.5">
            <div className="h-10 w-10 rounded-xl bg-gradient-to-br from-blue-500 to-purple-600 flex items-center justify-center shadow-lg">
              <Mic className="h-5 w-5 text-white" />
            </div>
            <div>
              <div className="font-bold text-lg leading-tight">MSME Saathi AI</div>
              <div className="text-xs text-blue-200/80">EY Techathon 7 • AI for Every Business</div>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={() => navigate('/login')}
              className="rounded-xl px-4 py-2 text-sm font-medium text-blue-100 hover:bg-white/10 transition"
            >
              Demo Entry
            </button>
            <button
              onClick={handleQuickDemo}
              className="rounded-xl bg-white text-navy-900 px-4 py-2 text-sm font-semibold hover:bg-blue-50 transition shadow"
            >
              Launch App
            </button>
          </div>
        </header>

        <section className="max-w-7xl mx-auto px-6 pt-16 pb-24 grid lg:grid-cols-12 gap-12 items-center">
          <div className="lg:col-span-7">
            <div className="inline-flex items-center gap-2 rounded-full border border-blue-400/30 bg-blue-500/10 px-3.5 py-1.5 text-xs font-medium text-blue-200 mb-6">
              <Sparkles className="h-3.5 w-3.5" />
              Voice-First • Hindi, English & Hinglish • Source-Grounded RAG
            </div>
            <h1 className="text-4xl sm:text-5xl lg:text-6xl font-extrabold tracking-tight leading-tight">
              Turn spoken business ideas into{' '}
              <span className="bg-gradient-to-r from-blue-400 via-indigo-300 to-purple-400 bg-clip-text text-transparent">
                verified MSME workflows
              </span>
            </h1>
            <p className="mt-6 text-lg text-slate-300 leading-relaxed max-w-2xl">
              Helping Indian small business owners navigate Udyam Registration{' '}
              <span className="text-amber-300 font-medium">(Provisional candidate journey)</span>{' '}
              end-to-end — from voice understanding and gap detection to official document
              checklists, mock PDF drafts, and DIC/CHAMPIONS escalation.
            </p>
            <div className="mt-8 flex flex-wrap gap-4">
              <button
                onClick={handleQuickDemo}
                className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 px-6 py-3.5 text-sm font-semibold text-white shadow-lg shadow-blue-900/40 transition"
              >
                Start Guided Demo <ArrowRight className="h-4 w-4" />
              </button>
              <button
                onClick={() => navigate('/login')}
                className="inline-flex items-center gap-2 rounded-xl border border-white/20 bg-white/5 hover:bg-white/10 px-6 py-3.5 text-sm font-semibold text-white transition"
              >
                Choose Language & Scenario
              </button>
            </div>
            <p className="mt-5 text-xs text-slate-400">
              Safe-by-design: Zero fabricated fees or rules. Mock application drafts are clearly stamped{' '}
              <strong className="text-slate-200">NOT OFFICIALLY SUBMITTED</strong>.
            </p>
          </div>

          <div className="lg:col-span-5">
            <div className="rounded-3xl border border-white/15 bg-white/5 backdrop-blur-md p-6 shadow-2xl">
              <div className="flex items-center justify-between text-xs text-blue-200 mb-4">
                <span className="font-semibold">Live End-to-End Pipeline</span>
                <span className="rounded-full bg-emerald-500/20 text-emerald-300 px-2.5 py-0.5 font-semibold">
                  10 Steps
                </span>
              </div>
              <div className="rounded-2xl bg-navy-950/70 border border-white/10 p-4 mb-4">
                <div className="text-[11px] text-blue-300 font-semibold mb-1">Example Voice Input</div>
                <p className="text-sm text-white italic">
                  "I want to start a small leather footwear manufacturing business in Agra. Help me
                  understand the MSME registration process."
                </p>
              </div>
              <div className="space-y-2.5 text-xs">
                {[
                  'Extracts type (manufacturing), location (Agra, UP), activity (footwear)',
                  'Classifies Micro/Small/Medium per S.O. 1364(E) (w.e.f. 1 Apr 2025)',
                  'Asks ONLY missing required details without repeating questions',
                  'Generates evidence-backed checklist & paperless portal guidance',
                  'Outputs editable Mock Application PDF (NOT SUBMITTED)',
                ].map((line, i) => (
                  <div key={i} className="flex items-start gap-2.5 text-slate-200">
                    <CheckCircle2 className="h-4 w-4 text-emerald-400 shrink-0 mt-0.5" />
                    <span>{line}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>
      </div>

      {/* Pillars */}
      <section className="max-w-7xl mx-auto px-6 py-20">
        <div className="text-center max-w-2xl mx-auto mb-14">
          <h2 className="text-3xl font-bold text-navy-900">Built for Reliability, Evidence & Real Voices</h2>
          <p className="mt-3 text-slate-600">
            Not a generic chatbot. Every response is backed by official government citations,
            structured workflow state, and safe failure guardrails.
          </p>
        </div>
        <div className="grid md:grid-cols-3 gap-6">
          {[
            {
              icon: Globe2,
              title: 'Hindi, English & Hinglish Voice',
              desc: 'Web Speech STT/TTS with Devanagari & Hinglish understanding, microphone permission handling, and instant text fallback.',
              accent: 'bg-blue-50 text-blue-700',
            },
            {
              icon: ShieldCheck,
              title: 'Source-Grounded RAG Guardrails',
              desc: 'Retrieves verified official Ministry of MSME notifications (S.O. 2119(E), S.O. 1364(E)) with official URLs and refuses to guess missing rules.',
              accent: 'bg-purple-50 text-purple-700',
            },
            {
              icon: FileCheck2,
              title: 'Mock Application + Real PDF',
              desc: 'Auto-fills collected details, validates PAN/IFSC/PIN formats, masks Aadhaar to last 4 digits, and exports a watermarked ReportLab PDF draft.',
              accent: 'bg-emerald-50 text-emerald-700',
            },
          ].map((c, idx) => (
            <div key={idx} className="rounded-2xl border border-slate-200 bg-white p-6 shadow-soft">
              <div className={`h-11 w-11 rounded-xl ${c.accent} flex items-center justify-center mb-4`}>
                <c.icon className="h-5 w-5" />
              </div>
              <h3 className="font-bold text-navy-900 text-lg">{c.title}</h3>
              <p className="mt-2 text-sm text-slate-600 leading-relaxed">{c.desc}</p>
            </div>
          ))}
        </div>
      </section>
    </div>
  );
};
