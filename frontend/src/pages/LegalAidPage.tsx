import React, { useEffect, useState } from 'react';
import { AlertTriangle, ExternalLink, MapPin, PhoneCall } from 'lucide-react';
import { apiRequest } from '../api/client';

const LEVEL_FILTERS = [
  { code: '', label: 'All Offices' },
  { code: 'NATIONAL', label: 'National (NALSA)' },
  { code: 'STATE', label: 'Karnataka State (KSLSA)' },
  { code: 'DISTRICT', label: 'District Courts (DLSA)' },
  { code: 'TALUK', label: 'Taluk Courts (TLSC)' },
  { code: 'SUPPORT_CENTRE', label: 'Sakhi Centres (181)' },
];

const FRIENDLY_LEVEL_LABELS: Record<string, string> = {
  NATIONAL: 'National Authority',
  STATE: 'Karnataka State Authority',
  DISTRICT: 'District Court Office',
  TALUK: 'Taluk Court Office',
  SUPPORT_CENTRE: 'Women’s Support Centre',
};

export const LegalAidPage: React.FC = () => {
  const [data, setData] = useState<any>(null);
  const [levelFilter, setLevelFilter] = useState('');
  const [loading, setLoading] = useState(true);
  const [errorMessage, setErrorMessage] = useState('');

  useEffect(() => {
    setLoading(true);
    setErrorMessage('');
    const qs = levelFilter ? `?level=${levelFilter}` : '';
    apiRequest(`/knowledge/legal-aid${qs}`)
      .then(setData)
      .catch((err: any) => {
        setErrorMessage(err?.message || 'Unable to load legal-aid directory right now. Please try again.');
      })
      .finally(() => setLoading(false));
  }, [levelFilter]);

  const entitlement = data?.statutory_entitlement;
  const institutions: any[] = data?.institutions || [];

  return (
    <div className="mx-auto max-w-5xl space-y-7 pb-6">
      {/* Calm, Clear Page Heading */}
      <header className="space-y-2">
        <span className="saksham-eyebrow">Free Legal Services · India & Karnataka</span>
        <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-indigoDeep leading-tight">
          Access to Free Legal Aid
        </h1>
        <p className="text-[15px] sm:text-base text-charcoal-muted leading-7 max-w-3xl">
          Verified government authorities where women can apply for free legal advice, notice or petition drafting,
          mediation, and a court lawyer.
        </p>
      </header>

      {errorMessage && (
        <div
          role="alert"
          className="rounded-xl border border-goldWarm-100 bg-goldWarm-50 px-4 py-3 text-sm text-charcoal flex items-start gap-2.5"
        >
          <AlertTriangle className="h-4 w-4 text-goldWarm-600 shrink-0 mt-0.5" />
          <span>{errorMessage}</span>
        </div>
      )}

      {/* Calm Two-Column Eligibility & Helplines Summary (no competing coloured boxes) */}
      {entitlement && (
        <section className="saksham-card p-5 sm:p-7">
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
            <div className="lg:col-span-7 space-y-3.5">
              <div className="text-xs font-bold uppercase tracking-wider text-tealMuted-700">
                Your Eligibility — {entitlement.citation}
              </div>
              <p className="text-[15px] sm:text-base text-charcoal leading-7">
                {entitlement.explanation}
              </p>
              <div className="border-t border-indigoDeep-100/75 pt-3 text-xs sm:text-sm text-charcoal-muted leading-relaxed">
                <strong className="text-indigoDeep">How applications are reviewed (Section 13): </strong>
                {entitlement.important_clarification}
              </div>
            </div>

            <div className="lg:col-span-5 rounded-xl bg-canvasWarm border border-indigoDeep-100/80 p-4 sm:p-5 space-y-3.5">
              <div className="text-xs font-extrabold uppercase tracking-wider text-indigoDeep">
                Toll-Free Helplines
              </div>

              <div className="space-y-2.5">
                <div className="flex items-baseline justify-between gap-3">
                  <span className="text-xs sm:text-sm text-charcoal-muted">National Legal Aid (NALSA)</span>
                  <a
                    href={`tel:${entitlement.national_toll_free_helpline}`}
                    className="inline-flex items-center gap-1.5 text-base sm:text-lg font-extrabold text-indigoDeep hover:text-tealMuted-700"
                  >
                    <PhoneCall className="h-4 w-4 text-tealMuted shrink-0" />
                    <span>{entitlement.national_toll_free_helpline}</span>
                  </a>
                </div>

                <div className="flex items-baseline justify-between gap-3 border-t border-indigoDeep-100/70 pt-2.5">
                  <span className="text-xs sm:text-sm text-charcoal-muted">Women & Emergency Support</span>
                  <span className="text-sm sm:text-base font-extrabold text-indigoDeep">
                    {entitlement.women_emergency_helpline}
                  </span>
                </div>
              </div>

              <div className="pt-1">
                <a
                  href="https://nalsa.gov.in/lsms/"
                  target="_blank"
                  rel="noreferrer"
                  className="saksham-btn-teal w-full text-xs sm:text-sm py-2.5"
                >
                  <span>Apply Online via NALSA Portal</span>
                  <ExternalLink className="h-3.5 w-3.5" />
                </a>
              </div>
            </div>
          </div>
        </section>
      )}

      {/* Clean, Concise Office Filter Bar */}
      <section aria-labelledby="legal-aid-directory-heading" className="space-y-4">
        <div className="space-y-2.5">
          <div className="flex flex-wrap items-baseline justify-between gap-2">
            <h2 id="legal-aid-directory-heading" className="text-lg sm:text-xl font-extrabold text-indigoDeep">
              Official Legal Aid Offices & Support Centres
            </h2>
            {!loading && (
              <span className="text-xs text-charcoal-muted">
                {institutions.length} verified official {institutions.length === 1 ? 'office' : 'offices'}
              </span>
            )}
          </div>

          <div className="flex flex-wrap gap-2" role="group" aria-label="Filter legal aid offices by level">
            {LEVEL_FILTERS.map((lv) => (
              <button
                key={lv.code}
                type="button"
                onClick={() => setLevelFilter(lv.code)}
                className={`rounded-lg px-3.5 py-2 text-xs sm:text-[13px] font-semibold border transition-colors ${
                  levelFilter === lv.code
                    ? 'bg-indigoDeep text-white border-indigoDeep'
                    : 'bg-surfaceWarm text-charcoal border-indigoDeep-100 hover:bg-indigoDeep-50'
                }`}
              >
                {lv.label}
              </button>
            ))}
          </div>
        </div>

        {/* Low-Stress Directory Cards (no nested inner boxes or repeated solid CTA buttons) */}
        {loading ? (
          <div className="saksham-card py-12 px-6 text-center text-sm font-semibold text-charcoal-muted">
            Loading legal-aid offices...
          </div>
        ) : institutions.length === 0 ? (
          <div className="saksham-card py-10 px-6 text-center space-y-2">
            <p className="text-sm font-bold text-indigoDeep">No offices found for this filter.</p>
            <button
              type="button"
              onClick={() => setLevelFilter('')}
              className="text-xs font-bold text-tealMuted-700 hover:underline"
            >
              Show all offices
            </button>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {institutions.map((inst: any) => {
              const hasDistinctPortal = Boolean(inst.portal_url && inst.portal_url !== inst.website);

              return (
                <article
                  key={inst.id}
                  className="saksham-card p-5 sm:p-6 flex flex-col justify-between gap-5"
                >
                  <div className="space-y-3">
                    <div className="space-y-1">
                      <span className="text-xs font-bold text-tealMuted-700">
                        {FRIENDLY_LEVEL_LABELS[inst.level] || inst.level.replace(/_/g, ' ')}
                        {inst.jurisdiction ? ` · ${inst.jurisdiction}` : ''}
                      </span>
                      <h3 className="text-base sm:text-[17px] font-extrabold text-indigoDeep leading-snug">
                        {inst.name}
                      </h3>
                    </div>

                    <div className="text-sm text-charcoal flex items-start gap-2 leading-relaxed">
                      <MapPin className="h-4 w-4 shrink-0 mt-1 text-charcoal-muted" />
                      <span>{inst.address}</span>
                    </div>

                    {inst.services?.length > 0 && (
                      <ul className="space-y-1.5 pt-1 text-[13px] sm:text-sm text-charcoal-muted leading-relaxed">
                        {inst.services.map((sv: string, idx: number) => (
                          <li key={idx} className="flex items-start gap-2">
                            <span className="mt-2 h-1.5 w-1.5 rounded-full bg-tealMuted shrink-0" />
                            <span>{sv}</span>
                          </li>
                        ))}
                      </ul>
                    )}
                  </div>

                  <div className="pt-3.5 border-t border-indigoDeep-100/75 flex flex-wrap items-center justify-between gap-3 text-xs sm:text-[13px]">
                    <span className="font-semibold text-indigoDeep inline-flex items-center gap-1.5">
                      <PhoneCall className="h-3.5 w-3.5 text-tealMuted shrink-0" />
                      <span>{inst.helpline}</span>
                    </span>

                    <div className="flex flex-wrap items-center gap-3">
                      {inst.website && (
                        <a
                          href={inst.website}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 font-bold text-tealMuted-700 hover:underline"
                        >
                          <span>Website</span>
                          <ExternalLink className="h-3.5 w-3.5" />
                        </a>
                      )}
                      {hasDistinctPortal && (
                        <a
                          href={inst.portal_url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1 font-bold text-indigoDeep hover:text-tealMuted-700 hover:underline"
                        >
                          <span>Online Portal</span>
                          <ExternalLink className="h-3.5 w-3.5" />
                        </a>
                      )}
                    </div>
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </section>
    </div>
  );
};
