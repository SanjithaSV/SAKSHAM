import React, { useEffect, useState } from 'react';
import { ExternalLink, HelpingHand, Info, MapPin, PhoneCall, ShieldCheck } from 'lucide-react';
import { apiRequest } from '../api/client';

export const LegalAidPage: React.FC = () => {
  const [data, setData] = useState<any>(null);
  const [levelFilter, setLevelFilter] = useState('');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    const qs = levelFilter ? `?level=${levelFilter}` : '';
    apiRequest(`/knowledge/legal-aid${qs}`)
      .then(setData)
      .finally(() => setLoading(false));
  }, [levelFilter]);

  return (
    <div className="mx-auto max-w-6xl py-4 space-y-6">
      <div>
        <span className="text-xs font-bold uppercase tracking-wider text-tealMuted-700">
          Statutory Free Legal Services · India & Karnataka
        </span>
        <h1 className="text-2xl font-extrabold text-indigoDeep">Access to Free Legal Aid</h1>
        <p className="text-sm text-charcoal-muted">
          Official statutory institutions where women can apply for free legal advice, drafting, mediation, and court
          representation.
        </p>
      </div>

      {/* Statutory Section 12(c) Banner with Honest Section 13 Clarification */}
      {data?.statutory_entitlement && (
        <div className="saksham-card p-6 border-l-4 border-l-tealMuted space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1.5 rounded-md bg-tealMuted-50 px-2.5 py-1 text-xs font-extrabold text-tealMuted-700">
              <HelpingHand className="h-4 w-4" /> {data.statutory_entitlement.citation}
            </span>
            <div className="flex flex-wrap gap-2">
              <span className="inline-flex items-center gap-1.5 rounded-lg bg-indigoDeep px-3 py-1.5 text-xs font-bold text-white">
                <PhoneCall className="h-3.5 w-3.5 text-goldWarm-100" /> NALSA Helpline:{' '}
                {data.statutory_entitlement.national_toll_free_helpline}
              </span>
              <span className="inline-flex items-center gap-1.5 rounded-lg bg-red-50 border border-red-200 px-3 py-1.5 text-xs font-bold text-red-800">
                Women & Emergency Helpline: {data.statutory_entitlement.women_emergency_helpline}
              </span>
            </div>
          </div>

          <p className="text-sm font-semibold text-indigoDeep leading-relaxed">
            {data.statutory_entitlement.explanation}
          </p>

          <div className="rounded-xl bg-goldWarm-50/70 border border-goldWarm-100 p-3.5 text-xs text-charcoal flex items-start gap-2.5">
            <Info className="h-4 w-4 shrink-0 text-goldWarm-600 mt-0.5" />
            <div>
              <strong className="text-indigoDeep">Important Procedural Clarification (Section 13): </strong>
              {data.statutory_entitlement.important_clarification}
            </div>
          </div>
        </div>
      )}

      {/* Level Filter */}
      <div className="flex flex-wrap gap-2">
        {[
          { code: '', label: 'All Authorities & Centres' },
          { code: 'NATIONAL', label: 'NALSA (National)' },
          { code: 'STATE', label: 'KSLSA (Karnataka State)' },
          { code: 'DISTRICT', label: 'District Legal Services Authorities (DLSAs)' },
          { code: 'TALUK', label: 'Taluk Legal Services Committees (TLSCs)' },
          { code: 'SUPPORT_CENTRE', label: 'Sakhi One Stop Centres (181)' },
        ].map((lv) => (
          <button
            key={lv.code}
            onClick={() => setLevelFilter(lv.code)}
            className={`rounded-lg px-3 py-1.5 text-xs font-bold border ${
              levelFilter === lv.code
                ? 'bg-indigoDeep text-white border-indigoDeep'
                : 'bg-white text-charcoal-muted border-indigoDeep-100 hover:bg-indigoDeep-50'
            }`}
          >
            {lv.label}
          </button>
        ))}
      </div>

      {/* Institutions Grid */}
      {loading ? (
        <div className="py-10 text-center text-sm font-semibold text-charcoal-muted">Loading legal-aid authorities...</div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {(data?.institutions || []).map((inst: any) => (
            <div key={inst.id} className="saksham-card p-6 flex flex-col justify-between space-y-4">
              <div className="space-y-2.5">
                <div className="flex items-center justify-between gap-2">
                  <span className="rounded-md bg-indigoDeep-50 px-2.5 py-0.5 text-[11px] font-bold text-indigoDeep">
                    {inst.level.replace(/_/g, ' ')}
                  </span>
                  {inst.verified_official && (
                    <span className="inline-flex items-center gap-1 text-[11px] font-bold text-tealMuted-700">
                      <ShieldCheck className="h-3.5 w-3.5" /> Official Statutory Resource
                    </span>
                  )}
                </div>

                <h2 className="text-base font-extrabold text-indigoDeep">{inst.name}</h2>
                <p className="text-xs font-semibold text-tealMuted-700">{inst.jurisdiction}</p>

                <div className="text-xs text-charcoal-muted flex items-start gap-1.5">
                  <MapPin className="h-3.5 w-3.5 shrink-0 mt-0.5 text-indigoDeep" />
                  <span>{inst.address}</span>
                </div>

                <div className="rounded-lg bg-canvasWarm p-3 border border-indigoDeep-100/60 text-xs">
                  <div className="font-bold text-indigoDeep mb-1">Services Available:</div>
                  <ul className="space-y-1 text-charcoal-muted">
                    {(inst.services || []).map((sv: string, idx: number) => (
                      <li key={idx}>• {sv}</li>
                    ))}
                  </ul>
                </div>
              </div>

              <div className="pt-3 border-t border-indigoDeep-100/70 flex flex-wrap items-center justify-between gap-2 text-xs">
                <span className="font-bold text-indigoDeep flex items-center gap-1">
                  <PhoneCall className="h-3.5 w-3.5 text-tealMuted" /> {inst.helpline}
                </span>
                <div className="flex items-center gap-3">
                  {inst.website && (
                    <a
                      href={inst.website}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 font-bold text-tealMuted-700 hover:underline"
                    >
                      Official Website <ExternalLink className="h-3.5 w-3.5" />
                    </a>
                  )}
                  {inst.portal_url && (
                    <a
                      href={inst.portal_url}
                      target="_blank"
                      rel="noreferrer"
                      className="saksham-btn-teal py-1.5 px-3 text-xs"
                    >
                      Online Portal
                    </a>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
};
