import React, { useEffect, useState } from 'react';
import { Activity, CheckCircle2, Clock, FlaskConical, Play, XCircle } from 'lucide-react';
import { api } from '../api/client';
import type { EvaluationRun } from '../types';
import { StatusBadge } from '../components/Badges';

export const TestingDashboardPage: React.FC = () => {
  const [runs, setRuns] = useState<EvaluationRun[]>([]);
  const [latest, setLatest] = useState<EvaluationRun | null>(null);
  const [telemetry, setTelemetry] = useState<any>(null);
  const [running, setRunning] = useState(false);

  const load = async () => {
    const [rList, tel] = await Promise.all([api.listEvaluationRuns(), api.getTelemetry()]);
    setRuns(rList);
    if (rList.length > 0) setLatest(rList[0]);
    setTelemetry(tel);
  };

  useEffect(() => {
    load().catch(() => {});
  }, []);

  const executeSuite = async () => {
    setRunning(true);
    try {
      const res = await api.runEvaluation();
      setLatest(res);
      setRuns((prev) => [res, ...prev]);
      const tel = await api.getTelemetry();
      setTelemetry(tel);
    } finally {
      setRunning(false);
    }
  };

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-navy-900">Testing & Evaluation Dashboard</h1>
          <p className="text-sm text-slate-600">
            Executes real backend evaluation scenarios (EN, HI, Hinglish, myths, unsupported licences, validation, latency). Never fabricated.
          </p>
        </div>
        <button
          onClick={executeSuite}
          disabled={running}
          className="inline-flex items-center gap-2 rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 px-5 py-2.5 text-sm font-semibold text-white shadow transition disabled:opacity-60"
        >
          <Play className="h-4 w-4" /> {running ? 'Running 34 Live Scenarios...' : 'Run Evaluation Suite Now'}
        </button>
      </div>

      {/* Live App Telemetry */}
      {telemetry && (
        <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-soft flex flex-wrap items-center justify-between gap-4 text-xs">
          <div className="flex items-center gap-2 font-bold text-navy-900">
            <Activity className="h-4 w-4 text-blue-600" /> Live Assistant Telemetry:
          </div>
          <div className="flex flex-wrap gap-6 text-slate-700">
            <span>Turns: <strong>{telemetry.assistant_turns}</strong></span>
            <span>Avg Latency: <strong>{telemetry.avg_latency_ms} ms</strong></span>
            <span>Est. Tokens: <strong>{telemetry.total_estimated_tokens}</strong></span>
            <span>Est. Cost: <strong>${telemetry.total_estimated_cost_usd.toFixed(6)}</strong></span>
            <span>Uncertainty Guards: <strong>{telemetry.uncertainty_warnings_issued}</strong></span>
          </div>
        </div>
      )}

      {/* Latest Run Metrics */}
      {latest ? (
        <>
          <div className="grid sm:grid-cols-2 lg:grid-cols-5 gap-4">
            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-soft">
              <div className="text-xs text-slate-500 font-semibold">Total Test Cases</div>
              <div className="text-3xl font-extrabold text-navy-900 mt-1">{latest.total_tests}</div>
            </div>
            <div className="rounded-2xl border border-emerald-200 bg-emerald-50 p-4">
              <div className="text-xs text-emerald-700 font-semibold">Passed Tests</div>
              <div className="text-3xl font-extrabold text-emerald-800 mt-1">{latest.passed_tests}</div>
            </div>
            <div className="rounded-2xl border border-rose-200 bg-rose-50 p-4">
              <div className="text-xs text-rose-700 font-semibold">Failed Tests</div>
              <div className="text-3xl font-extrabold text-rose-800 mt-1">{latest.failed_tests}</div>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-soft">
              <div className="text-xs text-slate-500 font-semibold flex items-center gap-1"><Clock className="h-3.5 w-3.5" /> Avg Latency</div>
              <div className="text-2xl font-extrabold text-navy-900 mt-1">{latest.avg_latency_ms} ms</div>
            </div>
            <div className="rounded-2xl border border-slate-200 bg-white p-4 shadow-soft">
              <div className="text-xs text-slate-500 font-semibold">RAG Retrieval / Unsafe Rate</div>
              <div className="text-lg font-extrabold text-blue-700 mt-1">
                {latest.source_retrieval_rate}% / <span className="text-emerald-700">{latest.unsupported_answer_rate}%</span>
              </div>
            </div>
          </div>

          <div className="rounded-2xl border border-slate-200 bg-white shadow-soft overflow-hidden">
            <div className="px-5 py-3 border-b border-slate-200 flex items-center justify-between bg-slate-50">
              <h2 className="text-sm font-bold text-navy-900">
                Actual Execution Results (Run #{latest.id} — Provider: {latest.provider_mode.toUpperCase()})
              </h2>
              <span className="text-xs text-slate-500">{runs.length} recorded run(s)</span>
            </div>
            <div className="overflow-x-auto">
              <table className="w-full text-xs text-left">
                <thead className="bg-slate-50 text-slate-600 uppercase border-b border-slate-200">
                  <tr>
                    <th className="px-4 py-2.5">ID</th>
                    <th className="px-4 py-2.5">Category</th>
                    <th className="px-4 py-2.5">Lang</th>
                    <th className="px-4 py-2.5">Scenario Input</th>
                    <th className="px-4 py-2.5">Status</th>
                    <th className="px-4 py-2.5">Latency</th>
                    <th className="px-4 py-2.5">Citations</th>
                    <th className="px-4 py-2.5">Verification Notes</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-slate-100">
                  {latest.results.map((r) => (
                    <tr key={r.id} className="hover:bg-slate-50/70">
                      <td className="px-4 py-2.5 font-mono font-semibold text-navy-900">{r.id}</td>
                      <td className="px-4 py-2.5 text-slate-700 whitespace-nowrap">{r.category}</td>
                      <td className="px-4 py-2.5 uppercase font-semibold text-slate-500">{r.language}</td>
                      <td className="px-4 py-2.5 text-slate-800 max-w-xs truncate" title={r.input}>{r.input}</td>
                      <td className="px-4 py-2.5">
                        <StatusBadge variant={r.passed ? 'pass' : 'fail'}>
                          {r.passed ? <CheckCircle2 className="h-3 w-3" /> : <XCircle className="h-3 w-3" />}
                          {r.passed ? 'PASS' : 'FAIL'}
                        </StatusBadge>
                      </td>
                      <td className="px-4 py-2.5 whitespace-nowrap text-slate-600">{r.latency_ms} ms</td>
                      <td className="px-4 py-2.5 text-center font-semibold">{r.citations_found}</td>
                      <td className="px-4 py-2.5 text-slate-600 max-w-sm">{r.notes}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        </>
      ) : (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-10 text-center">
          <FlaskConical className="h-10 w-10 text-slate-400 mx-auto mb-3" />
          <h2 className="font-bold text-navy-900">No evaluation runs recorded yet</h2>
          <p className="text-sm text-slate-600 mt-1">Click "Run Evaluation Suite Now" to execute all 34 live test scenarios against the backend.</p>
        </div>
      )}
    </div>
  );
};
