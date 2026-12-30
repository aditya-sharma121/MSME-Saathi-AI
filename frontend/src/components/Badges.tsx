import React from 'react';
import { AlertTriangle, CheckCircle2, Info, ShieldAlert, ShieldCheck } from 'lucide-react';

export const StatusBadge: React.FC<{
  variant: 'verified' | 'provisional' | 'mock' | 'demo' | 'warning' | 'missing' | 'conditional' | 'pass' | 'fail';
  children: React.ReactNode;
}> = ({ variant, children }) => {
  const styles: Record<string, string> = {
    verified: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    pass: 'bg-emerald-50 text-emerald-700 border-emerald-200',
    provisional: 'bg-amber-50 text-amber-800 border-amber-200',
    conditional: 'bg-indigo-50 text-indigo-700 border-indigo-200',
    mock: 'bg-rose-50 text-rose-700 border-rose-200',
    fail: 'bg-rose-50 text-rose-700 border-rose-200',
    demo: 'bg-purple-50 text-purple-700 border-purple-200',
    warning: 'bg-amber-50 text-amber-800 border-amber-200',
    missing: 'bg-slate-100 text-slate-600 border-slate-200',
  };
  return (
    <span className={`inline-flex items-center gap-1 rounded-full border px-2.5 py-0.5 text-xs font-semibold ${styles[variant]}`}>
      {variant === 'verified' || variant === 'pass' ? <ShieldCheck className="h-3 w-3" /> : null}
      {variant === 'mock' || variant === 'fail' ? <ShieldAlert className="h-3 w-3" /> : null}
      {variant === 'provisional' || variant === 'warning' ? <AlertTriangle className="h-3 w-3" /> : null}
      {variant === 'demo' || variant === 'conditional' ? <Info className="h-3 w-3" /> : null}
      {children}
    </span>
  );
};

export const EvidencePill: React.FC<{
  code: string;
  title: string;
  url: string;
  excerpt?: string;
  score?: number;
}> = ({ code, title, url, excerpt, score }) => (
  <div className="rounded-xl border border-blue-100 bg-blue-50/60 p-3 text-xs">
    <div className="flex flex-wrap items-center justify-between gap-2">
      <div className="flex items-center gap-2 font-semibold text-navy-900">
        <CheckCircle2 className="h-3.5 w-3.5 text-blue-600" />
        <span className="rounded bg-blue-100 px-1.5 py-0.5 font-mono text-[10px] text-blue-800">{code}</span>
        <span>{title}</span>
      </div>
      {typeof score === 'number' && (
        <span className="rounded-full bg-white px-2 py-0.5 text-[10px] font-medium text-slate-600 border border-slate-200">
          match {(score * 100).toFixed(0)}%
        </span>
      )}
    </div>
    {excerpt && <p className="mt-1.5 leading-relaxed text-slate-700">{excerpt}</p>}
    <a
      href={url}
      target="_blank"
      rel="noreferrer"
      className="mt-1.5 inline-block font-medium text-blue-700 hover:underline"
    >
      {url} ↗
    </a>
  </div>
);
