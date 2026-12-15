import React from 'react';
import {
  AlertTriangle,
  BookOpen,
  CheckCircle2,
  Clock,
  FileSignature,
  FileText,
  Gem,
  Globe,
  HeartHandshake,
  HelpingHand,
  Home,
  Info,
  Landmark,
  Scale,
  ShieldAlert,
  ShieldCheck,
  Sparkles,
  Split,
  Wallet,
} from 'lucide-react';
import { SUPPORTED_LANGUAGES, SupportedLanguage } from '../i18n/translations';

export const SakshamLogo: React.FC<{ compact?: boolean }> = ({ compact }) => (
  <div className="flex items-center gap-2.5">
    <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-indigoDeep text-white shadow-sm ring-1 ring-goldWarm/40">
      <Scale className="h-5 w-5 text-goldWarm-100" />
    </div>
    <div>
      <div className="flex items-center gap-1.5">
        <span className="text-lg font-extrabold tracking-tight text-indigoDeep">SAKSHAM</span>
        <span className="rounded bg-lavenderSoft px-1.5 py-0.5 text-[10px] font-bold uppercase tracking-wider text-indigoDeep-700">
          India · KA
        </span>
      </div>
      {!compact && (
        <p className="text-[11px] font-medium text-charcoal-muted leading-none">
          Legal Empowerment & Case Platform
        </p>
      )}
    </div>
  </div>
);

export const LanguageSelector: React.FC<{
  language: SupportedLanguage;
  onChange: (lang: SupportedLanguage) => void;
}> = ({ language, onChange }) => {
  const active = SUPPORTED_LANGUAGES.find((l) => l.code === language) || SUPPORTED_LANGUAGES[0];
  return (
    <div className="flex items-center gap-2">
      <div className="relative flex items-center rounded-lg border border-indigoDeep-100 bg-white px-2.5 py-1.5 text-xs font-semibold text-indigoDeep">
        <Globe className="mr-1.5 h-3.5 w-3.5 text-tealMuted" />
        <select
          aria-label="Select interface language"
          value={language}
          onChange={(e) => onChange(e.target.value as SupportedLanguage)}
          className="bg-transparent pr-1 text-xs font-semibold text-indigoDeep focus:outline-none cursor-pointer"
        >
          {SUPPORTED_LANGUAGES.map((lang) => (
            <option key={lang.code} value={lang.code}>
              {lang.nativeLabel} ({lang.code.toUpperCase()})
            </option>
          ))}
        </select>
      </div>
      {active.coverageStatus === 'CORE_UI_PREVIEW' && (
        <span
          title={active.coverageNote}
          className="hidden sm:inline-flex items-center gap-1 rounded-md bg-goldWarm-50 border border-goldWarm-100 px-2 py-1 text-[11px] font-medium text-goldWarm-600"
        >
          <Info className="h-3 w-3" />
          UI Preview
        </span>
      )}
    </div>
  );
};

export const EpistemicBadge: React.FC<{ sourceType: string }> = ({ sourceType }) => {
  switch (sourceType) {
    case 'USER_STATED':
      return (
        <span className="inline-flex items-center gap-1.5 rounded-md bg-indigoDeep-50 px-2.5 py-1 text-xs font-semibold text-indigoDeep">
          <FileText className="h-3.5 w-3.5 shrink-0" /> Shared by Client
        </span>
      );
    case 'DOCUMENT_EXTRACTED':
      return (
        <span className="inline-flex items-center gap-1.5 rounded-md bg-tealMuted-50 px-2.5 py-1 text-xs font-semibold text-tealMuted-700">
          <BookOpen className="h-3.5 w-3.5 shrink-0" /> Extracted from Document (Unverified)
        </span>
      );
    case 'UNESTABLISHED':
      return (
        <span className="inline-flex items-center gap-1.5 rounded-md bg-goldWarm-50 border border-goldWarm-100 px-2.5 py-1 text-xs font-semibold text-goldWarm-600">
          <AlertTriangle className="h-3.5 w-3.5 shrink-0" /> Not Yet Established
        </span>
      );
    case 'PRELIMINARY_AI_INTERPRETATION':
      return (
        <span className="inline-flex items-center gap-1.5 rounded-md bg-lavenderSoft px-2.5 py-1 text-xs font-semibold text-indigoDeep-700">
          <Sparkles className="h-3.5 w-3.5 shrink-0" /> Preliminary AI Guidance
        </span>
      );
    case 'LAWYER_NOTE':
      return (
        <span className="inline-flex items-center gap-1.5 rounded-md bg-emerald-50 border border-emerald-200 px-2.5 py-1 text-xs font-semibold text-emerald-800">
          <ShieldCheck className="h-3.5 w-3.5 shrink-0" /> Advocate Note
        </span>
      );
    default:
      return (
        <span className="inline-flex items-center gap-1.5 rounded-md bg-gray-100 px-2.5 py-1 text-xs font-semibold text-gray-700">
          {sourceType}
        </span>
      );
  }
};

export const VerificationBadge: React.FC<{
  status: string;
  isDemo?: boolean;
}> = ({ status, isDemo }) => {
  return (
    <div className="inline-flex flex-wrap items-center gap-1.5">
      {isDemo && (
        <span className="inline-flex items-center gap-1 rounded-md bg-amber-100 border border-amber-300 px-2 py-0.5 text-xs font-bold uppercase tracking-wide text-amber-900">
          [Demo Profile]
        </span>
      )}
      {status === 'VERIFIED' ? (
        <span className="inline-flex items-center gap-1 rounded-md bg-tealMuted-50 border border-tealMuted-100 px-2.5 py-0.5 text-xs font-semibold text-tealMuted-700">
          <CheckCircle2 className="h-3.5 w-3.5" /> Bar Verified
        </span>
      ) : status === 'PENDING_VERIFICATION' ? (
        <span className="inline-flex items-center gap-1 rounded-md bg-goldWarm-50 border border-goldWarm-100 px-2.5 py-0.5 text-xs font-semibold text-goldWarm-600">
          <Clock className="h-3.5 w-3.5" /> Pending Verification
        </span>
      ) : (
        <span className="inline-flex items-center gap-1 rounded-md bg-gray-100 px-2.5 py-0.5 text-xs font-semibold text-charcoal-muted">
          Registered (Unverified)
        </span>
      )}
    </div>
  );
};

export const LegalSafetyBanner: React.FC<{ isDemoAi?: boolean; compact?: boolean }> = ({
  isDemoAi = true,
  compact = false,
}) => (
  <div className="rounded-xl border border-indigoDeep-100 bg-lavenderSoft-100 px-4 py-3.5 text-xs sm:text-[13px] text-charcoal leading-relaxed">
    <div className="flex items-start gap-2.5">
      <ShieldCheck className="mt-0.5 h-4 w-4 shrink-0 text-indigoDeep" />
      <div className="space-y-1">
        <div>
          <span className="font-bold text-indigoDeep">Legal Safeguard: </span>
          <span>
            SAKSHAM provides general legal information and preliminary organisation grounded in Indian statutory
            sources. It does not replace an advocate or determine final inheritance shares without verified facts.
          </span>
        </div>
        {!compact && isDemoAi && (
          <div className="font-semibold text-tealMuted-700">
            [AI Demonstration Mode active — strictly grounded in curated statutory corpus; zero unverified fabrication.]
          </div>
        )}
      </div>
    </div>
  </div>
);

export const DomainIcon: React.FC<{ domainId: string; className?: string }> = ({
  domainId,
  className = 'h-5 w-5',
}) => {
  switch (domainId) {
    case 'inheritance_succession':
      return <Scale className={className} />;
    case 'ancestral_self_acquired':
      return <Landmark className={className} />;
    case 'joint_ownership_partition':
      return <Split className={className} />;
    case 'wills_testamentary':
      return <FileSignature className={className} />;
    case 'marriage_divorce_maintenance':
      return <HeartHandshake className={className} />;
    case 'stridhan_property':
      return <Gem className={className} />;
    case 'matrimonial_residence':
      return <Home className={className} />;
    case 'financial_assets_nominations':
      return <Wallet className={className} />;
    case 'property_disputes_remedies':
      return <ShieldAlert className={className} />;
    case 'free_legal_aid':
      return <HelpingHand className={className} />;
    default:
      return <Scale className={className} />;
  }
};

export const DOMAIN_LABELS: Record<string, string> = {
  inheritance_succession: "Women's Inheritance & Succession",
  ancestral_self_acquired: 'Ancestral & Self-Acquired Property',
  joint_ownership_partition: 'Joint Ownership & Partition',
  wills_testamentary: 'Wills & Testamentary Succession',
  marriage_divorce_maintenance: 'Marriage, Divorce & Maintenance',
  stridhan_property: "Stridhan & Women's Property",
  matrimonial_residence: 'Matrimonial Residence Rights',
  financial_assets_nominations: 'Financial Assets & Nominations',
  property_disputes_remedies: 'Property Disputes & Remedies',
  free_legal_aid: 'Free Legal Aid (Sec 12(c))',
};

/** Formats backend enum codes (e.g. ACTIVE_LAWYER_ASSIGNED) into readable title case for display only. */
export const formatStatusLabel = (raw?: string | null): string => {
  if (!raw) return '';
  return raw
    .toLowerCase()
    .split('_')
    .map((word) => (word ? word[0].toUpperCase() + word.slice(1) : ''))
    .join(' ');
};
