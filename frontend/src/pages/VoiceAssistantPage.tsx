import React, { useEffect, useRef, useState } from 'react';
import {
  AlertTriangle,
  Mic,
  MicOff,
  Send,
  Sparkles,
  Square,
  Volume2,
  VolumeX,
} from 'lucide-react';
import { api } from '../api/client';
import { useApp } from '../context/AppContext';
import { useVoice } from '../hooks/useVoice';
import type { ConversationMessage } from '../types';
import { EvidencePill, StatusBadge } from '../components/Badges';

const QUICK_PROMPTS = [
  'I want to start a small footwear manufacturing proprietorship in Agra. Investment 45 lakh, turnover 1.8 crore.',
  'Mera kapde ka small business hai Jaipur mein, GST nahi hai, kaise register karu?',
  'मेरा छोटा किराना काम है कानपुर में, मेरे पास पैन कार्ड नहीं है।',
  'Do I need to pay an agent fee or upload scanned documents for Udyam Registration?',
  'I need an FSSAI food license and pollution NOC for my bakery.',
  'What is the exact Mudra loan interest rate and subsidy deadline next month?',
];

export const VoiceAssistantPage: React.FC = () => {
  const { businessId, business, language, refreshOverview, isSimulatedAi } = useApp();
  const voice = useVoice(language);

  const [conversationId, setConversationId] = useState<number | null>(null);
  const [messages, setMessages] = useState<ConversationMessage[]>([]);
  const [input, setInput] = useState('');
  const [sending, setSending] = useState(false);
  const [autoSpeak, setAutoSpeak] = useState(false);
  const [apiError, setApiError] = useState<string | null>(null);
  const endRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!businessId) return;
    setConversationId(null);
    setMessages([]);
    api
      .listConversations(businessId)
      .then((convs) => {
        if (convs.length > 0) {
          const cid = convs[0].id;
          setConversationId(cid);
          return api.getMessages(cid).then(setMessages);
        }
      })
      .catch(() => {});
  }, [businessId]);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, [messages, sending]);

  const sendMessage = async (text: string, mode: 'text' | 'voice' = 'text') => {
    const trimmed = text.trim();
    if (!trimmed || !businessId || sending) return;
    setSending(true);
    setApiError(null);
    try {
      const res = await api.chat({
        business_id: businessId,
        conversation_id: conversationId,
        message: trimmed,
        language,
        input_mode: mode,
      });
      setConversationId(res.conversation_id);
      setMessages((prev) => [...prev, res.user_message, res.assistant_message]);
      setInput('');
      await refreshOverview(businessId);
      if (autoSpeak && voice.ttsSupported) {
        voice.speak(res.assistant_message.content, res.assistant_message.language);
      }
    } catch (e: any) {
      setApiError(e?.message || 'Failed to reach AI backend. Please retry.');
    } finally {
      setSending(false);
    }
  };

  const handleMicToggle = () => {
    if (voice.isListening) {
      voice.stopListening();
    } else {
      voice.startListening((finalText) => {
        setInput(finalText);
        sendMessage(finalText, 'voice');
      });
    }
  };

  return (
    <div className="grid lg:grid-cols-12 gap-6">
      {/* Main Chat Panel */}
      <div className="lg:col-span-8 flex flex-col rounded-2xl border border-slate-200 bg-white shadow-soft overflow-hidden h-[calc(100vh-140px)] min-h-[560px]">
        <div className="px-5 py-3.5 border-b border-slate-200 flex flex-wrap items-center justify-between gap-2 bg-slate-50/70">
          <div>
            <h1 className="text-base font-bold text-navy-900 flex items-center gap-2">
              <Sparkles className="h-4 w-4 text-purple-600" /> Voice-First AI Navigator
            </h1>
            <p className="text-xs text-slate-500">
              Speak in English, Hindi, or Hinglish — responses cite verified official sources only.
            </p>
          </div>
          <div className="flex items-center gap-2">
            <button
              onClick={() => {
                if (voice.isSpeaking) voice.stopSpeaking();
                setAutoSpeak((v) => !v);
              }}
              className={`inline-flex items-center gap-1.5 rounded-lg border px-2.5 py-1.5 text-xs font-semibold transition ${
                autoSpeak
                  ? 'border-blue-300 bg-blue-50 text-blue-700'
                  : 'border-slate-200 bg-white text-slate-600 hover:bg-slate-100'
              }`}
            >
              {autoSpeak ? <Volume2 className="h-3.5 w-3.5" /> : <VolumeX className="h-3.5 w-3.5" />}
              Auto-Speak {autoSpeak ? 'ON' : 'OFF'}
            </button>
          </div>
        </div>

        {/* Messages */}
        <div className="flex-1 overflow-y-auto p-5 space-y-4">
          {messages.length === 0 && (
            <div className="rounded-2xl border border-dashed border-slate-300 bg-slate-50 p-6 text-center">
              <div className="mx-auto h-12 w-12 rounded-2xl bg-gradient-to-br from-blue-600 to-purple-600 text-white flex items-center justify-center mb-3">
                <Mic className="h-6 w-6" />
              </div>
              <h2 className="font-bold text-navy-900">Explain your business need</h2>
              <p className="mt-1 text-xs text-slate-600 max-w-md mx-auto">
                Tap the microphone button to speak, or select a sample prompt below to test English,
                Hindi, Hinglish, myths, or unsupported licence guardrails.
              </p>
              <div className="mt-4 flex flex-wrap justify-center gap-2">
                {QUICK_PROMPTS.map((q, i) => (
                  <button
                    key={i}
                    onClick={() => sendMessage(q, 'text')}
                    className="rounded-xl border border-slate-200 bg-white hover:border-blue-300 hover:bg-blue-50 px-3 py-2 text-xs text-left text-slate-700 transition max-w-xs"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          )}

          {messages.map((m) => (
            <div key={m.id} className={`flex ${m.role === 'user' ? 'justify-end' : 'justify-start'}`}>
              <div
                className={`max-w-[88%] rounded-2xl px-4 py-3 text-sm leading-relaxed ${
                  m.role === 'user'
                    ? 'bg-gradient-to-r from-blue-600 to-indigo-600 text-white'
                    : 'bg-slate-50 border border-slate-200 text-slate-900'
                }`}
              >
                <div className="flex flex-wrap items-center justify-between gap-2 text-[10px] opacity-80 mb-1.5">
                  <span className="font-semibold uppercase">
                    {m.role === 'user' ? `You (${m.input_mode})` : 'MSME Saathi AI'} • {m.language.toUpperCase()}
                  </span>
                  {m.role === 'assistant' && (
                    <span className="flex items-center gap-2">
                      {m.latency_ms != null && <span>{m.latency_ms.toFixed(0)} ms</span>}
                      {m.provider_mode && (
                        <span className="rounded bg-slate-200 px-1.5 py-0.5 font-mono text-[9px] text-slate-700">
                          {m.provider_mode}
                        </span>
                      )}
                      {voice.ttsSupported && (
                        <button
                          onClick={() => (voice.isSpeaking ? voice.stopSpeaking() : voice.speak(m.content, m.language))}
                          className="text-blue-700 hover:text-blue-900"
                          title="Read aloud"
                        >
                          {voice.isSpeaking ? <Square className="h-3 w-3" /> : <Volume2 className="h-3.5 w-3.5" />}
                        </button>
                      )}
                    </span>
                  )}
                </div>

                <div className="whitespace-pre-line">{m.content}</div>

                {m.uncertainty_flag && (
                  <div className="mt-2 rounded-lg border border-amber-200 bg-amber-50 px-2.5 py-1.5 text-[11px] text-amber-800 flex items-center gap-1.5">
                    <AlertTriangle className="h-3.5 w-3.5 shrink-0" />
                    Uncertainty flagged: insufficient verified evidence in knowledge base.
                  </div>
                )}

                {m.citations && m.citations.length > 0 && (
                  <div className="mt-3 space-y-2">
                    <div className="text-[10px] font-bold uppercase tracking-wider text-slate-500">
                      Verified Official Evidence ({m.citations.length})
                    </div>
                    {m.citations.map((c, idx) => (
                      <EvidencePill
                        key={idx}
                        code={c.source_code}
                        title={c.title}
                        url={c.official_url}
                        excerpt={c.excerpt}
                        score={c.score}
                      />
                    ))}
                  </div>
                )}
              </div>
            </div>
          ))}

          {sending && (
            <div className="flex justify-start">
              <div className="rounded-2xl border border-slate-200 bg-slate-50 px-4 py-3 text-xs text-slate-600 animate-pulse">
                Retrieving official evidence & analyzing business details...
              </div>
            </div>
          )}
          <div ref={endRef} />
        </div>

        {/* Voice / API Error Notice */}
        {(voice.voiceError || apiError) && (
          <div className="mx-4 mb-2 rounded-xl border border-amber-200 bg-amber-50 px-3 py-2 text-xs text-amber-900 flex items-center justify-between gap-2">
            <span>{voice.voiceError || apiError}</span>
            <button
              onClick={() => {
                voice.clearVoiceError();
                setApiError(null);
              }}
              className="font-semibold underline"
            >
              Dismiss
            </button>
          </div>
        )}

        {/* Composer */}
        <div className="p-4 border-t border-slate-200 bg-white">
          {voice.isListening && (
            <div className="mb-2 flex items-center justify-between rounded-xl bg-rose-50 border border-rose-200 px-3 py-2 text-xs text-rose-700">
              <span className="font-semibold">● Listening ({language.toUpperCase()})... {voice.transcript}</span>
              <button onClick={voice.stopListening} className="font-semibold underline">
                Stop
              </button>
            </div>
          )}
          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage(input, 'text');
            }}
            className="flex items-center gap-2 min-w-0"
          >
            <button
              type="button"
              onClick={handleMicToggle}
              title={voice.sttSupported ? 'Speak your business requirement' : 'Browser voice recognition unavailable — use text'}
              className={`h-11 w-11 shrink-0 rounded-xl flex items-center justify-center transition ${
                voice.isListening
                  ? 'bg-rose-600 text-white pulse-ring'
                  : 'bg-navy-900 hover:bg-navy-800 text-white'
              }`}
            >
              {voice.isListening ? <MicOff className="h-5 w-5" /> : <Mic className="h-5 w-5" />}
            </button>
            <input
              type="text"
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder={
                language === 'hi'
                  ? 'अपना व्यवसाय प्रश्न बोलें या लिखें...'
                  : language === 'hinglish'
                  ? 'Apna business sawaal bolein ya type karein...'
                  : 'Type or speak your business requirement...'
              }
              className="flex-1 min-w-0 rounded-xl border border-slate-300 px-3 sm:px-4 py-2.5 text-sm focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100"
            />
            <button
              type="submit"
              disabled={sending || !input.trim()}
              className="h-11 shrink-0 px-3.5 sm:px-4 rounded-xl bg-gradient-to-r from-blue-600 to-purple-600 hover:from-blue-500 hover:to-purple-500 text-white text-sm font-semibold flex items-center gap-1.5 transition disabled:opacity-50"
            >
              <Send className="h-4 w-4" /> <span className="hidden sm:inline">Send</span>
            </button>
          </form>
        </div>
      </div>

      {/* Live Extracted State Sidebar */}
      <div className="lg:col-span-4 space-y-4">
        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
          <div className="flex items-center justify-between mb-3">
            <h2 className="text-sm font-bold text-navy-900">Live Extracted Profile</h2>
            <StatusBadge variant={isSimulatedAi ? 'demo' : 'verified'}>
              {isSimulatedAi ? 'Simulated' : 'LLM'}
            </StatusBadge>
          </div>
          <div className="space-y-2 text-xs">
            {[
              ['Business Name', business?.business_name],
              ['Business Type', business?.business_type],
              ['Organisation', business?.entity_constitution],
              ['Location', business?.district || business?.state ? `${business?.district || '—'}, ${business?.state || '—'}` : null],
              ['Activity', business?.business_activity],
              ['Investment', business?.investment_lakhs != null ? `₹${business.investment_lakhs} Lakh` : null],
              ['Turnover', business?.turnover_lakhs != null ? `₹${business.turnover_lakhs} Lakh` : null],
              ['MSME Tier', business?.msme_classification],
              ['Aadhaar Ready', business?.has_aadhaar != null ? (business.has_aadhaar ? 'Yes' : 'No') : null],
              ['PAN Ready', business?.has_pan != null ? (business.has_pan ? 'Yes' : 'No') : null],
              ['GSTIN', business?.has_gstin != null ? (business.has_gstin ? 'Yes' : 'No / Exempt') : null],
            ].map(([label, val]) => (
              <div key={String(label)} className="flex justify-between gap-2 py-1 border-b border-slate-100 last:border-0">
                <span className="text-slate-500">{label}</span>
                <span className={`font-semibold text-right ${val ? 'text-navy-900' : 'text-slate-300'}`}>
                  {val || 'Pending'}
                </span>
              </div>
            ))}
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 bg-white p-5 shadow-soft">
          <h2 className="text-sm font-bold text-navy-900 mb-2">Voice Support Status</h2>
          <div className="space-y-1.5 text-xs text-slate-600">
            <div>Speech-to-Text (STT): <strong>{voice.sttSupported ? 'Supported in this browser' : 'Fallback to text'}</strong></div>
            <div>Text-to-Speech (TTS): <strong>{voice.ttsSupported ? 'Supported' : 'Unavailable'}</strong></div>
            <div>Text Input Fallback: <strong className="text-emerald-700">Always Available</strong></div>
          </div>
        </div>
      </div>
    </div>
  );
};
