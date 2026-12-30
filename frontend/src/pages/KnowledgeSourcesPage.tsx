import React, { useEffect, useState } from 'react';
import { BookOpen, ExternalLink, Search } from 'lucide-react';
import { api } from '../api/client';
import { useApp } from '../context/AppContext';
import type { SourceDocument } from '../types';
import { EvidencePill, StatusBadge } from '../components/Badges';

export const KnowledgeSourcesPage: React.FC = () => {
  const { businessId } = useApp();
  const [sources, setSources] = useState<SourceDocument[]>([]);
  const [query, setQuery] = useState('');
  const [searchResults, setSearchResults] = useState<any[] | null>(null);
  const [evidenceNote, setEvidenceNote] = useState('');
  const [searching, setSearching] = useState(false);

  useEffect(() => {
    api.listSources().then(setSources).catch(() => {});
  }, []);

  const handleSearch = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!query.trim()) return;
    setSearching(true);
    try {
      const res = await api.searchKnowledge({ query: query.trim(), top_k: 4, business_id: businessId || undefined });
      setSearchResults(res.results);
      setEvidenceNote(res.evidence_note);
    } finally {
      setSearching(false);
    }
  };

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-navy-900">Government Knowledge Base (RAG)</h1>
        <p className="text-sm text-slate-600">
          Verified official Ministry of MSME sources used for evidence-grounded retrieval. Zero fabricated rules.
        </p>
      </div>

      {/* Live RAG Search */}
      <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-soft space-y-4">
        <form onSubmit={handleSearch} className="flex gap-2">
          <div className="relative flex-1">
            <Search className="h-4 w-4 text-slate-400 absolute left-3.5 top-3" />
            <input
              type="text"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Test vector retrieval (e.g., 'revised micro limit 2025', 'gst exemption', 'बिना पैन', 'grievance')..."
              className="w-full rounded-xl border border-slate-300 pl-10 pr-4 py-2.5 text-sm focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100"
            />
          </div>
          <button
            type="submit"
            disabled={searching}
            className="rounded-xl bg-navy-900 hover:bg-navy-800 px-5 py-2.5 text-sm font-semibold text-white"
          >
            {searching ? 'Searching...' : 'Retrieve Evidence'}
          </button>
        </form>

        {searchResults && (
          <div className="space-y-2.5 pt-2">
            <div className="text-xs font-semibold text-slate-600">{evidenceNote}</div>
            {searchResults.map((r, i) => (
              <EvidencePill
                key={i}
                code={r.source_code}
                title={r.title}
                url={r.official_url}
                excerpt={r.excerpt}
                score={r.score}
              />
            ))}
          </div>
        )}
      </div>

      {/* All Verified Sources */}
      <div className="grid md:grid-cols-2 gap-4">
        {sources.map((src) => (
          <div key={src.id} className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft flex flex-col">
            <div className="flex items-start justify-between gap-2 mb-2">
              <div className="flex items-center gap-2">
                <BookOpen className="h-4 w-4 text-blue-600 shrink-0" />
                <span className="rounded bg-blue-50 border border-blue-100 px-2 py-0.5 font-mono text-[11px] font-semibold text-blue-800">
                  {src.source_code}
                </span>
              </div>
              <StatusBadge variant="verified">{src.document_type.toUpperCase()}</StatusBadge>
            </div>
            <h2 className="font-bold text-navy-900">{src.title}</h2>
            <p className="text-xs text-slate-500 mt-0.5">{src.authority} • {src.published_date}</p>
            <p className="text-sm text-slate-700 mt-2 flex-1">{src.summary}</p>
            <div className="mt-3 pt-3 border-t border-slate-100 flex items-center justify-between text-xs">
              <span className="text-slate-500">{src.chunks.length} indexed chunk(s)</span>
              <a
                href={src.official_url}
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 font-semibold text-blue-700 hover:underline"
              >
                Official URL <ExternalLink className="h-3 w-3" />
              </a>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};
