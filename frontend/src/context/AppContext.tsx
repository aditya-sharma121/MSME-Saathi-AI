import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { api, getAuthToken, setAuthToken } from '../api/client';
import type {
  BusinessProfile,
  JourneySummary,
  LanguageCode,
  User,
  WorkflowProgress,
} from '../types';

interface AppContextValue {
  user: User | null;
  businessId: number | null;
  business: BusinessProfile | null;
  journey: JourneySummary | null;
  progress: WorkflowProgress | null;
  docReadiness: { ready: number; total: number };
  missingMandatoryCount: number;
  latestInteraction: { role: string; content: string; language: string; provider_mode?: string; created_at: string } | null;
  language: LanguageCode;
  setLanguage: (lang: LanguageCode) => void;
  providerMode: string;
  isSimulatedAi: boolean;
  loading: boolean;
  error: string | null;
  businesses: BusinessProfile[];
  loginDemo: (name?: string, email?: string, lang?: LanguageCode) => Promise<number>;
  logout: () => void;
  selectBusiness: (id: number) => Promise<void>;
  createNewBusiness: (name?: string) => Promise<number | null>;
  refreshOverview: (idOverride?: number) => Promise<void>;
}

const AppContext = createContext<AppContextValue | null>(null);

const STORAGE_USER = 'msme_saathi_user';
const STORAGE_BIZ = 'msme_saathi_biz_id';
const STORAGE_LANG = 'msme_saathi_lang';

export const AppProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(() => {
    try {
      const s = localStorage.getItem(STORAGE_USER);
      return s ? JSON.parse(s) : null;
    } catch {
      return null;
    }
  });
  const [businessId, setBusinessId] = useState<number | null>(() => {
    const v = localStorage.getItem(STORAGE_BIZ);
    return v ? Number(v) : null;
  });
  const [language, setLanguageState] = useState<LanguageCode>(() => {
    const v = localStorage.getItem(STORAGE_LANG) as LanguageCode | null;
    return v && ['en', 'hi', 'hinglish'].includes(v) ? v : 'en';
  });

  const [businesses, setBusinesses] = useState<BusinessProfile[]>([]);
  const [business, setBusiness] = useState<BusinessProfile | null>(null);
  const [journey, setJourney] = useState<JourneySummary | null>(null);
  const [progress, setProgress] = useState<WorkflowProgress | null>(null);
  const [docReadiness, setDocReadiness] = useState({ ready: 0, total: 0 });
  const [missingMandatoryCount, setMissingMandatoryCount] = useState(0);
  const [latestInteraction, setLatestInteraction] = useState<AppContextValue['latestInteraction']>(null);
  const [providerMode, setProviderMode] = useState('demo');
  const [isSimulatedAi, setIsSimulatedAi] = useState(true);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const setLanguage = useCallback((lang: LanguageCode) => {
    setLanguageState(lang);
    localStorage.setItem(STORAGE_LANG, lang);
  }, []);

  const refreshHealth = useCallback(async () => {
    try {
      const h = await api.health();
      setProviderMode(h.provider_mode);
      setIsSimulatedAi(h.is_simulated_ai);
    } catch {
      // backend may be starting up
    }
  }, []);

  const refreshOverview = useCallback(
    async (idOverride?: number) => {
      const targetId = idOverride ?? businessId;
      if (!targetId) return;
      setLoading(true);
      setError(null);
      try {
        const data = await api.getBusinessOverview(targetId);
        setBusiness(data.business);
        setJourney(data.journey);
        setProgress(data.progress);
        setDocReadiness(data.document_readiness);
        setMissingMandatoryCount(data.missing_mandatory_count);
        setLatestInteraction(data.latest_interaction);
        if (user) {
          const list = await api.listUserBusinesses(user.id);
          setBusinesses(list);
        }
      } catch (e: any) {
        const msg = e?.message || 'Could not load business profile.';
        if (
          msg.includes('Authentication required') ||
          msg.includes('Invalid or expired') ||
          msg.includes('Session user no longer exists') ||
          msg.includes('(401)')
        ) {
          setAuthToken(null);
          setUser(null);
          setBusinessId(null);
          setBusiness(null);
          localStorage.removeItem(STORAGE_USER);
          localStorage.removeItem(STORAGE_BIZ);
          setError(null);
        } else {
          setError(msg);
        }
      } finally {
        setLoading(false);
      }
    },
    [businessId, user]
  );

  useEffect(() => {
    refreshHealth();
  }, [refreshHealth]);

  useEffect(() => {
    if (user && businessId && getAuthToken()) {
      refreshOverview(businessId);
    } else if (user && !getAuthToken()) {
      // Force fresh login if legacy localStorage state has no signed session token
      setUser(null);
      localStorage.removeItem(STORAGE_USER);
    }
  }, [user, businessId]);

  const loginDemo = useCallback(
    async (name = 'Rajesh Kumar (Demo)', email?: string, lang: LanguageCode = language) => {
      setLoading(true);
      setError(null);
      try {
        const payload: { name: string; email?: string; preferred_language: LanguageCode } = {
          name,
          preferred_language: lang,
        };
        if (email && email.trim()) payload.email = email.trim();
        const res = await api.demoLogin(payload);
        setAuthToken(res.access_token);
        setUser(res.user);
        setBusinessId(res.default_business_id);
        setLanguage(lang);
        localStorage.setItem(STORAGE_USER, JSON.stringify(res.user));
        localStorage.setItem(STORAGE_BIZ, String(res.default_business_id));
        const list = await api.listUserBusinesses(res.user.id);
        setBusinesses(list);
        return res.default_business_id;
      } finally {
        setLoading(false);
      }
    },
    [language, setLanguage]
  );

  const logout = useCallback(() => {
    setAuthToken(null);
    setUser(null);
    setBusinessId(null);
    setBusiness(null);
    setJourney(null);
    setProgress(null);
    localStorage.removeItem(STORAGE_USER);
    localStorage.removeItem(STORAGE_BIZ);
  }, []);

  const selectBusiness = useCallback(
    async (id: number) => {
      setBusinessId(id);
      localStorage.setItem(STORAGE_BIZ, String(id));
      await refreshOverview(id);
    },
    [refreshOverview]
  );

  const createNewBusiness = useCallback(
    async (name?: string) => {
      if (!user) return null;
      const created = await api.createBusiness({
        user_id: user.id,
        business_name: name || undefined,
        owner_name: user.name.replace(' (Demo)', ''),
      });
      setBusinessId(created.id);
      localStorage.setItem(STORAGE_BIZ, String(created.id));
      await refreshOverview(created.id);
      return created.id;
    },
    [user, refreshOverview]
  );

  return (
    <AppContext.Provider
      value={{
        user,
        businessId,
        business,
        journey,
        progress,
        docReadiness,
        missingMandatoryCount,
        latestInteraction,
        language,
        setLanguage,
        providerMode,
        isSimulatedAi,
        loading,
        error,
        businesses,
        loginDemo,
        logout,
        selectBusiness,
        createNewBusiness,
        refreshOverview,
      }}
    >
      {children}
    </AppContext.Provider>
  );
};

export function useApp() {
  const ctx = useContext(AppContext);
  if (!ctx) throw new Error('useApp must be used inside AppProvider');
  return ctx;
}
