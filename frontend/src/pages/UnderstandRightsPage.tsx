import React, { useEffect, useState } from 'react';
import { useSearchParams } from 'react-router-dom';
import { BookOpen, ExternalLink, HelpCircle, Search, ShieldCheck, Sparkles } from 'lucide-react';
import { apiRequest } from '../api/client';
import { DOMAIN_LABELS, DomainIcon, LegalSafetyBanner } from '../components/DesignSystem';
import { useAuth } from '../context/AuthContext';

export const UnderstandRightsPage: React.FC = () => {
  const { systemHealth } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();
  const activeDomain = searchParams.get('domain') || '';

  const [searchQuery, setSearchQuery] = useState('');
  const [provisions, setProvisions] = useState<any[]>([]);
  const [corpusNotice, setCorpusNotice] = useState('');
  const [ragAnswer, setRagAnswer] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [askingAi, setAskingAi] = useState(false);

  const loadProvisions = async (q: string, domain: string) => {
    setLoading(true);
    try {
      const qs = new URLSearchParams();
      if (q.trim()) qs.set('q', q.trim());
      if (domain) qs.set('domain', domain);
      const res = await apiRequest(`/knowledge/provisions?${qs.toString()}`);
      setProvisions(res.items || []);
      setCorpusNotice(res.demonstration_corpus_notice || '');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProvisions(searchQuery, activeDomain);
  }, [activeDomain]);

  const handleSearchSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await loadProvisions(searchQuery, activeDomain);
    if (searchQuery.trim().length >= 5) {
      setAskingAi(true);
      try {
        const aiRes = await apiRequest('/knowledge/rag/query', {
          method: 'POST',
          body: JSON.stringify({
            query: searchQuery,
            domain_category: activeDomain || null,
            audience: 'CLIENT',
          }),
        });
        setRagAnswer(aiRes);
      } finally {
        setAskingAi(false);
      }
    } else {
      setRagAnswer(null);
    }
  };

  return (
    <div className="mx-auto max-w-6xl py-4 space-y-6">
      <div>
        <span className="text-xs font-bold uppercase tracking-wider text-tealMuted-700">
          Plain-Language Legal Knowledge Hub
        </span>
        <h1 className="text-2xl font-extrabold text-indigoDeep">Understand My Rights</h1>
        <p className="text-sm text-charcoal-muted">
          Simplified explanations of Indian property, inheritance, matrimonial, and financial rights—every guide cites
          its statutory provision and applicable personal-law scope.
        </p>
      </div>

      {corpusNotice && (
        <div className="rounded-xl border border-tealMuted-100 bg-tealMuted-50/80 px-4 py-2.5 text-xs text-tealMuted-700 font-medium flex items-center gap-2">
          <ShieldCheck className="h-4 w-4 shrink-0" />
          <span>{corpusNotice}</span>
        </div>
      )}

      {/* Search & Grounded RAG Query Bar */}
      <form onSubmit={handleSearchSubmit} className="saksham-card p-4 flex flex-col sm:flex-row gap-3">
        <div className="relative flex-1">
          <Search className="absolute left-3.5 top-3 h-4 w-4 text-charcoal-muted" />
          <input
            type="text"
            value={searchQuery}
            onChange={(e) => setSearchQuery(e.target.value)}
            placeholder="Ask a question or search (e.g., 'married daughter ancestral property', 'shared household', 'nominee bank FD')..."
            className="saksham-input pl-10"
          />
        </div>
        <button type="submit" disabled={askingAi} className="saksham-btn-primary shrink-0">
          <Sparkles className="h-4 w-4" />
          <span>{askingAi ? 'Retrieving Sources...' : 'Search & Explain'}</span>
        </button>
      </form>

      {/* Domain Category Pills */}
      <div className="flex flex-wrap gap-2">
        <button
          onClick={() => {
            setSearchParams({});
            setRagAnswer(null);
          }}
          className={`rounded-lg px-3 py-1.5 text-xs font-bold border transition-colors ${
            activeDomain === ''
              ? 'bg-indigoDeep text-white border-indigoDeep'
              : 'bg-white text-charcoal-muted border-indigoDeep-100 hover:bg-indigoDeep-50'
          }`}
        >
          All 10 Legal Topics
        </button>
        {Object.entries(DOMAIN_LABELS).map(([id, label]) => (
          <button
            key={id}
            onClick={() => {
              setSearchParams({ domain: id });
              setRagAnswer(null);
            }}
            className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-bold border transition-colors ${
              activeDomain === id
                ? 'bg-tealMuted text-white border-tealMuted'
                : 'bg-white text-charcoal-muted border-indigoDeep-100 hover:bg-indigoDeep-50'
            }`}
          >
            <DomainIcon domainId={id} className="h-3.5 w-3.5" />
            <span>{label}</span>
          </button>
        ))}
      </div>

      {/* Grounded RAG Answer Card when user enters a natural language query */}
      {ragAnswer && (
        <div className="saksham-card p-6 border-l-4 border-l-indigoDeep bg-lavenderSoft-100/60 space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="inline-flex items-center gap-1.5 text-xs font-extrabold uppercase tracking-wider text-indigoDeep">
              <Sparkles className="h-4 w-4 text-tealMuted" /> Grounded Legal Assistant Summary
            </span>
            <span className="rounded bg-white px-2.5 py-0.5 text-[11px] font-bold text-tealMuted-700 border border-indigoDeep-100">
              {ragAnswer.mode_banner}
            </span>
          </div>
          <div className="whitespace-pre-line text-sm text-charcoal leading-relaxed">
            {ragAnswer.answer_markdown}
          </div>
          <div className="text-[11px] text-charcoal-muted border-t border-indigoDeep-100 pt-2">
            <strong>Uncertainty & Qualification Notice:</strong> {ragAnswer.uncertainty_notice}
          </div>
        </div>
      )}

      {/* Provisions List */}
      {loading ? (
        <div className="py-10 text-center text-sm font-semibold text-charcoal-muted">Loading verified statutory guides...</div>
      ) : provisions.length === 0 ? (
        <div className="saksham-card p-8 text-center text-sm text-charcoal-muted">
          No matching guides found in the current filter. Try clearing the topic filter or searching with simpler words.
        </div>
      ) : (
        <div className="space-y-5">
          {provisions.map((item) => (
            <article key={item.provision_id} className="saksham-card p-6 space-y-4">
              <div className="flex flex-wrap items-start justify-between gap-3 border-b border-indigoDeep-100/70 pb-3.5">
                <div className="space-y-1">
                  <div className="flex flex-wrap items-center gap-2">
                    <span className="rounded-md bg-tealMuted-50 px-2.5 py-0.5 text-xs font-bold text-tealMuted-700">
                      {DOMAIN_LABELS[item.domain_category] || item.domain_category}
                    </span>
                    <span className="rounded-md bg-indigoDeep-50 px-2.5 py-0.5 text-xs font-bold text-indigoDeep">
                      {item.section_or_citation}
                    </span>
                  </div>
                  <h2 className="text-lg font-extrabold text-indigoDeep pt-1">{item.heading}</h2>
                </div>
                {item.source?.official_reference_url && (
                  <a
                    href={item.source.official_reference_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1 text-xs font-bold text-tealMuted-700 hover:underline shrink-0"
                  >
                    <span>Official Source ({item.source.source_type.replace(/_/g, ' ')})</span>
                    <ExternalLink className="h-3.5 w-3.5" />
                  </a>
                )}
              </div>

              <div className="space-y-2">
                <h3 className="text-xs font-extrabold uppercase tracking-wider text-charcoal-muted">
                  In Simple Words
                </h3>
                <p className="text-sm text-charcoal leading-relaxed">{item.plain_language_explanation}</p>
              </div>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="rounded-xl bg-canvasWarm p-4 border border-indigoDeep-100/60 space-y-1.5">
                  <div className="text-xs font-bold text-indigoDeep flex items-center gap-1.5">
                    <BookOpen className="h-3.5 w-3.5 text-tealMuted" /> Legal Provision & Personal Law Scope
                  </div>
                  <p className="text-xs text-charcoal-muted leading-relaxed">{item.legal_text_or_principle}</p>
                  <p className="text-xs font-semibold text-indigoDeep pt-1">
                    Scope: {item.personal_law_applicability}
                  </p>
                </div>

                {item.karnataka_implementation_note && (
                  <div className="rounded-xl bg-tealMuted-50/50 p-4 border border-tealMuted-100 space-y-1.5">
                    <div className="text-xs font-bold text-tealMuted-700">
                      Karnataka Procedural & Revenue Context
                    </div>
                    <p className="text-xs text-charcoal leading-relaxed">{item.karnataka_implementation_note}</p>
                  </div>
                )}
              </div>

              {item.practical_next_steps?.length > 0 && (
                <div>
                  <h4 className="text-xs font-extrabold uppercase tracking-wider text-charcoal-muted mb-2">
                    Practical Next Steps
                  </h4>
                  <ul className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-xs text-charcoal">
                    {item.practical_next_steps.map((step: string, idx: number) => (
                      <li key={idx} className="flex items-start gap-2 rounded-lg bg-indigoDeep-50/40 p-2.5">
                        <span className="font-extrabold text-tealMuted-700">{idx + 1}.</span>
                        <span>{step}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {item.faqs?.length > 0 && (
                <div className="border-t border-indigoDeep-100/60 pt-3 space-y-2">
                  <h4 className="text-xs font-extrabold uppercase tracking-wider text-charcoal-muted flex items-center gap-1">
                    <HelpCircle className="h-3.5 w-3.5 text-tealMuted" /> Frequently Asked Questions
                  </h4>
                  {item.faqs.map((faq: any, idx: number) => (
                    <div key={idx} className="text-xs space-y-0.5">
                      <div className="font-bold text-indigoDeep">Q: {faq.q}</div>
                      <div className="text-charcoal-muted">A: {faq.a}</div>
                    </div>
                  ))}
                </div>
              )}

              <div className="rounded-lg bg-goldWarm-50/70 border border-goldWarm-100 px-3.5 py-2 text-[11px] text-charcoal-muted flex flex-wrap justify-between gap-2">
                <span>
                  <strong>Important Caution:</strong> {item.caution_note}
                </span>
                <span className="font-semibold text-indigoDeep">
                  Source Provenance: {item.source?.title} ({item.source?.version_or_amendment_note})
                </span>
              </div>
            </article>
          ))}
        </div>
      )}

      <LegalSafetyBanner isDemoAi={systemHealth?.ai_is_demo_mode ?? true} />
    </div>
  );
};
