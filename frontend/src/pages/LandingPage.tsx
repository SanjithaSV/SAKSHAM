import React from 'react';
import { Link } from 'react-router-dom';
import {
  ArrowRight,
  BookOpen,
  CheckCircle2,
  FolderLock,
  HelpingHand,
  Lock,
  PhoneCall,
  Scale,
  ShieldCheck,
  Sparkles,
  UserCheck,
} from 'lucide-react';
import { PublicHeader } from '../components/AppShell';
import { DomainIcon, LegalSafetyBanner, SakshamLogo } from '../components/DesignSystem';
import { useAuth } from '../context/AuthContext';
import { SUPPORTED_LANGUAGES, t } from '../i18n/translations';

const TEN_AREAS = [
  {
    id: 'inheritance_succession',
    title: "Women's Inheritance & Succession",
    desc: 'Equal rights of daughters (married or unmarried), widows, and mothers across applicable personal laws.',
  },
  {
    id: 'ancestral_self_acquired',
    title: 'Ancestral & Self-Acquired Property',
    desc: 'Understanding coparcenary family property versus individually purchased land or homes.',
  },
  {
    id: 'joint_ownership_partition',
    title: 'Joint Ownership & Partition',
    desc: 'Claiming your separate share and guarding against forced or unregistered release papers.',
  },
  {
    id: 'wills_testamentary',
    title: 'Wills & Testamentary Succession',
    desc: 'When a Will is legally valid, attestation rules, and challenging suspicious exclusions.',
  },
  {
    id: 'marriage_divorce_maintenance',
    title: 'Marriage, Divorce & Maintenance',
    desc: 'Interim and monthly financial support for wives and children, plus mandatory income disclosure.',
  },
  {
    id: 'stridhan_property',
    title: "Stridhan & Women's Property",
    desc: 'Exclusive legal ownership over wedding jewellery, gifts, cash, and personal belongings.',
  },
  {
    id: 'matrimonial_residence',
    title: 'Matrimonial Residence Rights',
    desc: 'Legal protection to reside in your shared household regardless of whose name holds the deed.',
  },
  {
    id: 'financial_assets_nominations',
    title: 'Financial Assets & Nominations',
    desc: 'Bank FDs, insurance, and EPF claims—why a listed nominee holds money on behalf of legal heirs.',
  },
  {
    id: 'property_disputes_remedies',
    title: 'Property Disputes & Legal Remedies',
    desc: 'Checking Karnataka RTC/Khata/EC records, filing mutation objections, and stopping secret sales.',
  },
  {
    id: 'free_legal_aid',
    title: 'Access to Free Legal Aid',
    desc: 'Statutory eligibility for women under Section 12(c) via NALSA, KSLSA, and District Authorities.',
  },
];

export const LandingPage: React.FC = () => {
  const { language, setLanguage, systemHealth } = useAuth();
  const activeLangMeta = SUPPORTED_LANGUAGES.find((l) => l.code === language);

  return (
    <div className="min-h-screen flex flex-col bg-canvasWarm text-charcoal">
      <PublicHeader />

      {/* Hero Section */}
      <section className="border-b border-indigoDeep-100/90 bg-surfaceWarm">
        <div className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8 lg:py-16">
          <div className="grid grid-cols-1 gap-10 lg:grid-cols-12 lg:items-center">
            <div className="lg:col-span-7 space-y-6">
              <div className="inline-flex items-center gap-2 rounded-full border border-tealMuted-100 bg-tealMuted-50 px-3.5 py-1.5 text-xs font-bold text-tealMuted-700">
                <ShieldCheck className="h-3.5 w-3.5 shrink-0" />
                <span>Women's Property & Financial Rights · Initial Region: Karnataka, India</span>
              </div>

              <h1 className="text-3xl font-extrabold tracking-tight text-indigoDeep sm:text-4xl lg:text-[2.6rem] lg:leading-[1.18]">
                {t(language, 'tagline')}
              </h1>

              <p className="text-base sm:text-[17px] text-charcoal-muted leading-relaxed max-w-2xl">
                {t(language, 'heroSub')}
              </p>

              {activeLangMeta?.coverageStatus === 'CORE_UI_PREVIEW' && (
                <div className="rounded-lg border border-goldWarm-100 bg-goldWarm-50 px-4 py-2.5 text-xs text-goldWarm-600 font-medium leading-relaxed">
                  {activeLangMeta.coverageNote}
                </div>
              )}

              {/* Primary Dual Role Entry Points */}
              <div className="flex flex-col sm:flex-row gap-3.5 pt-1">
                <Link
                  to="/get-help"
                  className="inline-flex items-center justify-center gap-2.5 rounded-xl bg-indigoDeep px-6 py-3.5 text-base font-bold text-white shadow-card hover:bg-indigoDeep-600 transition-colors"
                >
                  <Sparkles className="h-5 w-5 text-goldWarm-100 shrink-0" />
                  <span>{t(language, 'ctaClient')}</span>
                  <ArrowRight className="h-4 w-4 shrink-0" />
                </Link>

                <Link
                  to="/auth?mode=login&role=LAWYER"
                  className="inline-flex items-center justify-center gap-2 rounded-xl border-2 border-indigoDeep-100 bg-white px-5 py-3.5 text-base font-bold text-indigoDeep hover:bg-indigoDeep-50 transition-colors"
                >
                  <Scale className="h-5 w-5 text-tealMuted shrink-0" />
                  <span>{t(language, 'ctaLawyer')}</span>
                </Link>
              </div>

              <div className="flex flex-wrap items-center gap-x-6 gap-y-2.5 pt-2 text-xs sm:text-[13px] font-semibold text-charcoal-muted">
                <span className="flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4 text-tealMuted shrink-0" /> Explore publicly without signing up
                </span>
                <span className="flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4 text-tealMuted shrink-0" /> No legal jargon required
                </span>
                <span className="flex items-center gap-1.5">
                  <CheckCircle2 className="h-4 w-4 text-tealMuted shrink-0" /> No Aadhaar required
                </span>
              </div>
            </div>

            {/* Reassuring Guided Preview Card */}
            <div className="lg:col-span-5">
              <div className="saksham-card p-6 sm:p-7 space-y-5 border-indigoDeep-100">
                <div className="flex items-center justify-between gap-2 border-b border-indigoDeep-100/80 pb-3.5">
                  <span className="text-xs font-bold uppercase tracking-wider text-tealMuted-700">
                    You Do Not Need Legal Jargon
                  </span>
                  <span className="rounded-md bg-lavenderSoft px-2.5 py-0.5 text-xs font-semibold text-indigoDeep">
                    Step-by-Step
                  </span>
                </div>

                <div className="rounded-lg bg-canvasWarm p-4 border border-indigoDeep-100/70 text-sm text-charcoal leading-relaxed">
                  <p className="text-xs font-bold text-charcoal-muted mb-1">Example situation you can share:</p>
                  <p className="italic">
                    "My father passed away in Mysuru. My brothers say I have no right to our property because I am married."
                  </p>
                </div>

                <div className="space-y-3 text-sm leading-relaxed">
                  <div className="flex items-start gap-3">
                    <span className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-indigoDeep text-xs font-bold text-white">
                      1
                    </span>
                    <p className="text-charcoal">
                      <span className="font-bold">Progressive questions:</span> SAKSHAM asks simple follow-ups one by one
                      (personal law, Will status, property type).
                    </p>
                  </div>
                  <div className="flex items-start gap-3">
                    <span className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-tealMuted text-xs font-bold text-white">
                      2
                    </span>
                    <p className="text-charcoal">
                      <span className="font-bold">Cited legal clarity:</span> Explains relevant statutes (e.g., Section 6
                      Hindu Succession Act) while separating facts from open questions.
                    </p>
                  </div>
                  <div className="flex items-start gap-3">
                    <span className="mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full bg-goldWarm text-xs font-bold text-white">
                      3
                    </span>
                    <p className="text-charcoal">
                      <span className="font-bold">Controlled sharing:</span> Keep documents private until you explicitly
                      authorise a lawyer or prepare a Legal Aid referral.
                    </p>
                  </div>
                </div>

                <div className="pt-3 flex items-center justify-between border-t border-indigoDeep-100/80 text-xs sm:text-sm">
                  <Link to="/rights" className="font-bold text-tealMuted-700 hover:underline">
                    Browse Rights Library →
                  </Link>
                  <Link to="/auth?mode=login" className="font-bold text-indigoDeep hover:underline">
                    Try Demo Accounts →
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* How SAKSHAM Works */}
      <section className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8">
        <div className="mb-8 max-w-2xl">
          <h2 className="text-2xl font-extrabold text-indigoDeep">How SAKSHAM Supports You</h2>
          <p className="mt-1.5 text-sm text-charcoal-muted">
            One connected platform bridging plain-language legal clarity, private document organisation, and trusted legal professionals.
          </p>
        </div>

        <div className="grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-4">
          {[
            {
              icon: Sparkles,
              step: 'Step 1',
              title: 'Share in Your Own Words',
              body: 'Describe what happened without needing section numbers. Answer gentle, one-at-a-time questions.',
            },
            {
              icon: BookOpen,
              step: 'Step 2',
              title: 'Understand Applicable Laws',
              body: 'Read plain-language explanations backed by official statutory citations and personal-law context.',
            },
            {
              icon: FolderLock,
              step: 'Step 3',
              title: 'Organise Your Evidence',
              body: systemHealth?.storage_security?.encryption_at_rest_active
                ? 'Store deeds, RTC/Khata extracts, certificates, or bills in an AES-256-GCM encrypted vault with clear checklists.'
                : 'Store deeds, RTC/Khata extracts, certificates, or bills in a private permission-gated vault (AES-256-GCM encryption activates when DOCUMENT_ENCRYPTION_KEY is configured).',
            },
            {
              icon: UserCheck,
              step: 'Step 4',
              title: 'Connect with Control',
              body: 'Approach free Legal Aid (Section 12(c)) or request a lawyer—sharing only the files you approve.',
            },
          ].map((card) => {
            const Icon = card.icon;
            return (
              <div key={card.step} className="saksham-card p-5 flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between mb-3.5">
                    <span className="rounded-md bg-indigoDeep-50 px-2.5 py-1 text-xs font-bold text-indigoDeep">
                      {card.step}
                    </span>
                    <Icon className="h-5 w-5 text-tealMuted" />
                  </div>
                  <h3 className="text-base font-bold text-indigoDeep">{card.title}</h3>
                  <p className="mt-2 text-sm text-charcoal-muted leading-relaxed">{card.body}</p>
                </div>
              </div>
            );
          })}
        </div>
      </section>

      {/* 10 Areas of Legal Assistance */}
      <section className="bg-surfaceWarm border-y border-indigoDeep-100/80 py-12">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col sm:flex-row sm:items-end justify-between gap-4 mb-8">
            <div>
              <h2 className="text-2xl font-extrabold text-indigoDeep">Areas of Legal Assistance</h2>
              <p className="mt-1 text-sm text-charcoal-muted">
                Designed around Indian personal laws, property frameworks, and Karnataka revenue & family procedures.
              </p>
            </div>
            <Link to="/rights" className="saksham-btn-secondary text-xs sm:text-sm shrink-0">
              Explore All Legal Guides <ArrowRight className="h-4 w-4" />
            </Link>
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
            {TEN_AREAS.map((area) => (
              <Link
                key={area.id}
                to={`/rights?domain=${area.id}`}
                className="group rounded-xl border border-indigoDeep-100/90 bg-canvasWarm/75 p-4.5 p-4 transition-colors hover:border-tealMuted hover:bg-white hover:shadow-card flex flex-col"
              >
                <div className="mb-3 inline-flex h-9 w-9 items-center justify-center rounded-lg bg-indigoDeep-50 text-indigoDeep group-hover:bg-tealMuted group-hover:text-white transition-colors">
                  <DomainIcon domainId={area.id} className="h-4 w-4" />
                </div>
                <h3 className="text-sm font-bold text-indigoDeep leading-snug">{area.title}</h3>
                <p className="mt-2 text-[13px] text-charcoal-muted leading-relaxed">{area.desc}</p>
              </Link>
            ))}
          </div>
        </div>
      </section>

      {/* Free Legal Aid & Privacy Commitments */}
      <section className="mx-auto max-w-7xl px-4 py-12 sm:px-6 lg:px-8 space-y-8">
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {/* Free Legal Aid Card */}
          <div className="saksham-card p-6 border-l-4 border-l-tealMuted">
            <div className="flex items-center gap-2.5 text-tealMuted-700 font-bold text-xs uppercase tracking-wider">
              <HelpingHand className="h-4 w-4" /> Statutory Right to Apply for Free Legal Services
            </div>
            <h3 className="mt-2 text-xl font-extrabold text-indigoDeep">
              Free Legal Aid for Women — Section 12(c)
            </h3>
            <p className="mt-2 text-sm text-charcoal-muted leading-relaxed">
              Under <strong>Section 12(c) of the Legal Services Authorities Act, 1987</strong>, every woman in India is
              eligible to apply for free legal services—regardless of income—through NALSA, the{' '}
              <strong>Karnataka State Legal Services Authority (KSLSA)</strong>, District Legal Services Authorities
              (DLSAs), and Taluk Legal Services Committees.
            </p>
            <p className="mt-2 text-xs text-charcoal-muted">
              Note: Applying initiates statutory assessment under Section 13 (prima facie case verification) by the
              Legal Services Authority and does not automatically guarantee representation on every request.
            </p>
            <div className="mt-4 flex flex-wrap items-center gap-3">
              <Link to="/legal-aid" className="saksham-btn-teal text-xs sm:text-sm">
                View NALSA & Karnataka Legal Aid Directory
              </Link>
              <span className="inline-flex items-center gap-1.5 rounded-lg bg-tealMuted-50 px-3 py-2 text-xs font-bold text-tealMuted-700">
                <PhoneCall className="h-3.5 w-3.5" /> Toll-Free Helpline: 15100
              </span>
            </div>
          </div>

          {/* Privacy, Security & Consent Card */}
          <div className="saksham-card p-6 border-l-4 border-l-indigoDeep">
            <div className="flex items-center gap-2.5 text-indigoDeep font-bold text-xs uppercase tracking-wider">
              <Lock className="h-4 w-4" /> Privacy, Consent & Security by Design
            </div>
            <h3 className="mt-2 text-xl font-extrabold text-indigoDeep">
              Your Documents Stay Private Under Your Control
            </h3>
            <ul className="mt-3 space-y-2 text-sm text-charcoal-muted">
              <li className="flex items-start gap-2">
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-tealMuted" />
                <span>
                  <strong>Granular, revocable consent:</strong> Assigning or consulting a lawyer never automatically
                  exposes all your documents. You choose file-by-file and can revoke access instantly.
                </span>
              </li>
              <li className="flex items-start gap-2">
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-tealMuted" />
                <span>
                  <strong>No mandatory registration to learn:</strong> Read legal guides, check Legal Aid offices, and
                  try guided intake before creating an account.
                </span>
              </li>
              <li className="flex items-start gap-2">
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-tealMuted" />
                <span>
                  <strong>No Aadhaar requirement & no public file URLs:</strong> Every uploaded file is served only
                  through authenticated, permission-checked streams with full audit logging.
                </span>
              </li>
              <li className="flex items-start gap-2">
                <CheckCircle2 className="mt-0.5 h-4 w-4 shrink-0 text-tealMuted" />
                <span>
                  <strong>Configured storage protection:</strong>{' '}
                  {systemHealth?.storage_security?.security_mode_label ||
                    'Private permission-gated document storage (AES-256-GCM encryption at rest requires DOCUMENT_ENCRYPTION_KEY).'}
                </span>
              </li>
            </ul>
          </div>
        </div>

        <LegalSafetyBanner isDemoAi={systemHealth?.ai_is_demo_mode ?? true} />
      </section>

      {/* Footer */}
      <footer className="mt-auto border-t border-indigoDeep-100 bg-surfaceWarm py-8">
        <div className="mx-auto max-w-7xl px-4 sm:px-6 lg:px-8 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
          <div className="space-y-1">
            <SakshamLogo compact />
            <p className="text-xs text-charcoal-muted">
              AI-Assisted Legal Empowerment & Case Management Platform · Initial Jurisdiction: India (Karnataka)
            </p>
          </div>
          <div className="flex flex-wrap items-center gap-4 text-xs font-semibold text-charcoal-muted">
            <button onClick={() => setLanguage('en')} className={language === 'en' ? 'text-indigoDeep underline' : ''}>
              English
            </button>
            <button onClick={() => setLanguage('kn')} className={language === 'kn' ? 'text-indigoDeep underline' : ''}>
              ಕನ್ನಡ (UI Preview)
            </button>
            <button onClick={() => setLanguage('hi')} className={language === 'hi' ? 'text-indigoDeep underline' : ''}>
              हिन्दी (UI Preview)
            </button>
            <span>·</span>
            <Link to="/legal-aid" className="hover:text-indigoDeep">
              NALSA 15100
            </Link>
            <Link to="/auth?mode=login" className="hover:text-indigoDeep">
              Client & Lawyer Portal
            </Link>
          </div>
        </div>
      </footer>
    </div>
  );
};
