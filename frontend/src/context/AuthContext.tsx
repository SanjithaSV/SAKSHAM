import React, { createContext, useContext, useEffect, useState } from 'react';
import { apiRequest, getStoredToken, setStoredToken } from '../api/client';
import { SupportedLanguage } from '../i18n/translations';

export interface UserBundle {
  id: string;
  email: string;
  full_name: string;
  phone?: string;
  role: 'CLIENT' | 'LAWYER' | 'ADMIN';
  preferred_language: SupportedLanguage;
  is_demo: boolean;
  client_profile?: {
    state: string;
    district?: string;
    taluk_or_city?: string;
    marital_status?: string;
    preferred_contact_mode: string;
    legal_aid_interest: boolean;
    safety_quick_exit_enabled: boolean;
    onboarding_completed: boolean;
  } | null;
  lawyer_profile?: {
    id: string;
    bar_council_number: string;
    state_bar_council: string;
    enrollment_year?: number;
    years_experience: number;
    practice_districts: string[];
    practice_courts: string[];
    specialisations: string[];
    languages: string[];
    office_city: string;
    bio?: string;
    consultation_mode: string;
    fee_structure_note: string;
    accepts_legal_aid_referrals: boolean;
    verification_status: 'REGISTERED' | 'PENDING_VERIFICATION' | 'VERIFIED' | 'REJECTED';
    is_demo: boolean;
  } | null;
}

export interface StorageSecurityInfo {
  storage_backend: string;
  encryption_at_rest_active: boolean;
  extracted_text_encrypted: boolean;
  key_status: string;
  security_mode_code: string;
  security_mode_label: string;
}

export interface SystemHealth {
  status: string;
  ai_provider: string;
  ai_is_demo_mode: boolean;
  initial_jurisdiction: string;
  embedding_space?: {
    provider: string;
    model: string;
    dimensions: number;
  };
  storage_security?: StorageSecurityInfo;
}

interface AuthContextValue {
  user: UserBundle | null;
  loading: boolean;
  language: SupportedLanguage;
  setLanguage: (lang: SupportedLanguage) => void;
  systemHealth: SystemHealth | null;
  loginWithToken: (token: string, user: UserBundle) => void;
  logout: () => Promise<void>;
  refreshUser: () => Promise<void>;
}

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<UserBundle | null>(null);
  const [loading, setLoading] = useState<boolean>(true);
  const [language, setLanguageState] = useState<SupportedLanguage>(
    (localStorage.getItem('saksham_lang') as SupportedLanguage) || 'en'
  );
  const [systemHealth, setSystemHealth] = useState<SystemHealth | null>(null);

  const setLanguage = (lang: SupportedLanguage) => {
    setLanguageState(lang);
    localStorage.setItem('saksham_lang', lang);
  };

  const refreshUser = async () => {
    const token = getStoredToken();
    if (!token) {
      setUser(null);
      setLoading(false);
      return;
    }
    try {
      const me = await apiRequest<UserBundle>('/auth/me');
      setUser(me);
    } catch {
      setStoredToken(null);
      setUser(null);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    apiRequest<SystemHealth>('/health')
      .then(setSystemHealth)
      .catch(() => null);
    refreshUser();
  }, []);

  const loginWithToken = (token: string, loggedUser: UserBundle) => {
    setStoredToken(token);
    setUser(loggedUser);
    if (loggedUser.preferred_language && ['en', 'hi', 'kn'].includes(loggedUser.preferred_language)) {
      setLanguage(loggedUser.preferred_language as SupportedLanguage);
    }
  };

  const logout = async () => {
    try {
      await apiRequest('/auth/logout', { method: 'POST' });
    } catch {
      // ignore logout audit network failures
    }
    setStoredToken(null);
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        language,
        setLanguage,
        systemHealth,
        loginWithToken,
        logout,
        refreshUser,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
};

export function useAuth(): AuthContextValue {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
