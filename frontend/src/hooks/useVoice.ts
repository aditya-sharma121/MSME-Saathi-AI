import { useCallback, useEffect, useRef, useState } from 'react';
import type { LanguageCode } from '../types';

declare global {
  interface Window {
    SpeechRecognition?: any;
    webkitSpeechRecognition?: any;
  }
}

export function useVoice(language: LanguageCode) {
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [voiceError, setVoiceError] = useState<string | null>(null);
  const [sttSupported, setSttSupported] = useState(false);
  const [ttsSupported, setTtsSupported] = useState(false);
  const recRef = useRef<any>(null);

  useEffect(() => {
    const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
    setSttSupported(Boolean(SpeechRec));
    setTtsSupported(typeof window !== 'undefined' && 'speechSynthesis' in window);
    return () => {
      try {
        recRef.current?.stop();
      } catch {
        // ignore
      }
      if (typeof window !== 'undefined' && 'speechSynthesis' in window) {
        window.speechSynthesis.cancel();
      }
    };
  }, []);

  const getLocale = (lang: LanguageCode) => {
    if (lang === 'hi') return 'hi-IN';
    if (lang === 'hinglish') return 'en-IN';
    return 'en-IN';
  };

  const startListening = useCallback(
    (onFinal?: (text: string) => void) => {
      setVoiceError(null);
      const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
      if (!SpeechRec) {
        setVoiceError(
          'Browser Speech Recognition is not supported here. Please use Chrome/Edge or type your message below.'
        );
        return;
      }
      try {
        const rec = new SpeechRec();
        rec.lang = getLocale(language);
        rec.continuous = false;
        rec.interimResults = true;
        recRef.current = rec;

        let latestText = '';
        rec.onstart = () => {
          setIsListening(true);
          setTranscript('');
        };
        rec.onresult = (event: any) => {
          let combined = '';
          for (let i = 0; i < event.results.length; i++) {
            combined += event.results[i][0].transcript;
          }
          latestText = combined;
          setTranscript(combined);
        };
        rec.onerror = (event: any) => {
          if (event.error === 'not-allowed' || event.error === 'permission-denied') {
            setVoiceError(
              'Microphone permission denied. Please allow microphone access in your browser settings or use text input below.'
            );
          } else if (event.error === 'audio-capture') {
            setVoiceError(
              'No working microphone was found on this device. Text input fallback is ready below.'
            );
          } else if (event.error === 'no-speech') {
            setVoiceError('No speech detected. Please speak clearly into the microphone or type below.');
          } else if (event.error === 'network') {
            setVoiceError(
              'Speech recognition service could not be reached in this browser. Please check internet access or use text input below.'
            );
          } else {
            setVoiceError(`Voice capture error: ${event.error}. Text input fallback is ready below.`);
          }
          setIsListening(false);
        };
        rec.onend = () => {
          setIsListening(false);
          if (latestText.trim() && onFinal) {
            onFinal(latestText.trim());
          }
        };
        rec.start();
      } catch (e: any) {
        setVoiceError(e?.message || 'Unable to start microphone.');
        setIsListening(false);
      }
    },
    [language]
  );

  const stopListening = useCallback(() => {
    try {
      recRef.current?.stop();
    } catch {
      // ignore
    }
    setIsListening(false);
  }, []);

  const speak = useCallback(
    (rawText: string, langOverride?: LanguageCode) => {
      if (!('speechSynthesis' in window)) {
        setVoiceError('Text-to-speech is unavailable in this browser.');
        return;
      }
      try {
        window.speechSynthesis.cancel();
        // Strip markdown symbols for cleaner spoken output
        const clean = rawText
          .replace(/\*\*/g, '')
          .replace(/\[SRC-[A-Z0-9-]+\]/g, '')
          .replace(/https?:\/\/\S+/g, 'the official government portal')
          .replace(/[⚠️✅💰📄🧾🧭ℹ️🎉❓]/g, '')
          .trim();
        const utter = new SpeechSynthesisUtterance(clean);
        const targetLocale = getLocale(langOverride || language);
        utter.lang = targetLocale;
        const voices = window.speechSynthesis.getVoices?.() || [];
        const matchedVoice =
          voices.find((v) => v.lang === targetLocale) ||
          voices.find((v) => v.lang.toLowerCase().startsWith(targetLocale.slice(0, 2)));
        if (matchedVoice) {
          utter.voice = matchedVoice;
        }
        utter.rate = 0.96;
        utter.onstart = () => setIsSpeaking(true);
        utter.onend = () => setIsSpeaking(false);
        utter.onerror = () => setIsSpeaking(false);
        window.speechSynthesis.speak(utter);
      } catch {
        setIsSpeaking(false);
      }
    },
    [language]
  );

  const stopSpeaking = useCallback(() => {
    if ('speechSynthesis' in window) {
      window.speechSynthesis.cancel();
    }
    setIsSpeaking(false);
  }, []);

  return {
    isListening,
    isSpeaking,
    transcript,
    voiceError,
    sttSupported,
    ttsSupported,
    startListening,
    stopListening,
    speak,
    stopSpeaking,
    clearVoiceError: () => setVoiceError(null),
  };
}
