import React, { useEffect, useMemo, useState } from 'react';
import { Link, useSearchParams } from 'react-router-dom';
import {
  AlertTriangle,
  ArrowRight,
  ArrowUp,
  BookOpen,
  CheckCircle2,
  ChevronDown,
  ChevronUp,
  Compass,
  ExternalLink,
  FileText,
  HelpCircle,
  HelpingHand,
  Info,
  Lightbulb,
  MapPin,
  MessageSquareHeart,
  RotateCcw,
  Scale,
  Search,
  ShieldCheck,
  Sparkles,
  UserCheck,
  X,
} from 'lucide-react';
import { apiRequest } from '../api/client';
import { DOMAIN_LABELS, DomainIcon, LegalSafetyBanner } from '../components/DesignSystem';
import {
  ConcernGroup,
  FRIENDLY_DOMAIN_LABELS,
  PLAIN_LEGAL_TERMS,
  SAMPLE_EVERYDAY_SEARCHES,
  USER_CONCERN_GROUPS,
  findConcernGroupForDomain,
  getLaypersonPresentation,
} from '../components/rightsGuideContent';
import { useAuth } from '../context/AuthContext';

/**
 * Renders inline `**bold**` segments cleanly without exposing raw markdown asterisks to lay readers.
 */
const renderInlineBold = (line: string): React.ReactNode => {
  const parts = line.split(/(\*\*[^*]+\*\*)/g);
  return parts.map((part, idx) => {
    if (part.startsWith('**') && part.endsWith('**') && part.length > 4) {
      return (
        <strong key={idx} className="font-bold text-indigoDeep">
          {part.slice(2, -2)}
        </strong>
      );
    }
    return <React.Fragment key={idx}>{part}</React.Fragment>;
  });
};

/**
 * Formats RAG markdown explanations into clean, readable paragraphs and bullet lists.
 */
const FormattedExplanationText: React.FC<{ markdown: string }> = ({ markdown }) => {
  const blocks = useMemo(() => {
    const rawLines = (markdown || '').split('\n');
    const parsed: Array<{ type: 'p' | 'ul'; lines: string[] }> = [];

    for (const raw of rawLines) {
      const trimmed = raw.trim();
      if (!trimmed) continue;

      const bulletMatch = trimmed.match(/^(?:[-*•]|\d+\.)\s+(.*)$/);
      if (bulletMatch) {
        const prev = parsed[parsed.length - 1];
        if (prev && prev.type === 'ul') {
          prev.lines.push(bulletMatch[1]);
        } else {
          parsed.push({ type: 'ul', lines: [bulletMatch[1]] });
        }
      } else {
        parsed.push({ type: 'p', lines: [trimmed] });
      }
    }
    return parsed;
  }, [markdown]);

  return (
    <div className="space-y-3 text-[15px] sm:text-base text-charcoal leading-7 max-w-3xl">
      {blocks.map((block, idx) =>
        block.type === 'ul' ? (
          <ul key={idx} className="space-y-2 pl-1">
            {block.lines.map((item, liIdx) => (
              <li key={liIdx} className="flex items-start gap-2.5">
                <span className="mt-2.5 h-1.5 w-1.5 rounded-full bg-tealMuted shrink-0" />
                <span>{renderInlineBold(item)}</span>
              </li>
            ))}
          </ul>
        ) : (
          <p key={idx}>{renderInlineBold(block.lines[0])}</p>
        )
      )}
    </div>
  );
};

export const UnderstandRightsPage: React.FC = () => {
  const { user, systemHealth } = useAuth();
  const [searchParams, setSearchParams] = useSearchParams();
  const activeDomain = searchParams.get('domain') || '';
  const concernParam = searchParams.get('concern') || '';

  const [searchQuery, setSearchQuery] = useState('');
  const [submittedQuery, setSubmittedQuery] = useState('');
  const [provisions, setProvisions] = useState<any[]>([]);
  const [corpusNotice, setCorpusNotice] = useState('');
  const [ragAnswer, setRagAnswer] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [askingAi, setAskingAi] = useState(false);
  const [errorMessage, setErrorMessage] = useState('');
  const [showGlossary, setShowGlossary] = useState(false);
  const [glossaryFilter, setGlossaryFilter] = useState('');
  const [openTechnicalLawIds, setOpenTechnicalLawIds] = useState<Record<string, boolean>>({});

  const derivedConcernGroup: ConcernGroup | undefined = useMemo(() => {
    if (activeDomain) {
      return findConcernGroupForDomain(activeDomain);
    }
    if (concernParam) {
      return USER_CONCERN_GROUPS.find((g) => g.id === concernParam);
    }
    return undefined;
  }, [activeDomain, concernParam]);

  const loadProvisions = async (q: string, domain: string) => {
    setLoading(true);
    setErrorMessage('');
    try {
      const qs = new URLSearchParams();
      if (q.trim()) qs.set('q', q.trim());
      if (domain) qs.set('domain', domain);
      const res = await apiRequest(`/knowledge/provisions?${qs.toString()}`);
      setProvisions(res.items || []);
      setCorpusNotice(res.demonstration_corpus_notice || '');
    } catch (err: any) {
      setErrorMessage(
        err?.message || 'We could not load the rights guides right now. Please try refreshing the page.'
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadProvisions(submittedQuery, activeDomain);
  }, [activeDomain]);

  const executeQuery = async (queryText: string, domainToUse: string) => {
    const cleaned = queryText.trim();
    setSubmittedQuery(cleaned);
    await loadProvisions(cleaned, domainToUse);

    if (cleaned.length >= 5) {
      setAskingAi(true);
      try {
        const aiRes = await apiRequest('/knowledge/rag/query', {
          method: 'POST',
          body: JSON.stringify({
            query: cleaned,
            domain_category: domainToUse || null,
            audience: 'CLIENT',
          }),
        });
        setRagAnswer(aiRes);
      } catch (err: any) {
        setErrorMessage(
          err?.message || 'We found matching guides below, though the summary assistant encountered a temporary issue.'
        );
      } finally {
        setAskingAi(false);
      }
    } else {
      setRagAnswer(null);
    }
  };

  const handleSearchSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    await executeQuery(searchQuery, activeDomain);
  };

  const handleSampleQuestionClick = async (sampleQuestion: string) => {
    setSearchQuery(sampleQuestion);
    if (activeDomain || concernParam) {
      setSearchParams({});
    }
    await executeQuery(sampleQuestion, '');
  };

  const handleClearAll = async () => {
    setSearchQuery('');
    setSubmittedQuery('');
    setRagAnswer(null);
    setErrorMessage('');
    if (activeDomain || concernParam) {
      setSearchParams({});
    }
    await loadProvisions('', '');
  };

  const handleSelectConcernGroup = (group: ConcernGroup) => {
    setRagAnswer(null);
    if (derivedConcernGroup?.id === group.id && !activeDomain) {
      setSearchParams({});
      return;
    }
    if (group.domains.length === 1) {
      setSearchParams({ domain: group.domains[0] });
    } else {
      setSearchParams({ concern: group.id });
    }
  };

  const handleSelectDomainTopic = (domainId: string) => {
    setRagAnswer(null);
    if (!domainId) {
      setSearchParams({});
    } else {
      setSearchParams({ domain: domainId });
    }
  };

  const toggleTechnicalLaw = (provisionId: string) => {
    setOpenTechnicalLawIds((prev) => ({
      ...prev,
      [provisionId]: !prev[provisionId],
    }));
  };

  const visibleProvisions = useMemo(() => {
    if (!activeDomain && derivedConcernGroup) {
      return provisions.filter((item) => derivedConcernGroup.domains.includes(item.domain_category));
    }
    return provisions;
  }, [provisions, activeDomain, derivedConcernGroup]);

  const filteredGlossaryTerms = useMemo(() => {
    const allTerms = Object.values(PLAIN_LEGAL_TERMS);
    const q = glossaryFilter.trim().toLowerCase();
    if (!q) return allTerms;
    return allTerms.filter(
      (t) =>
        t.term.toLowerCase().includes(q) ||
        t.simpleMeaning.toLowerCase().includes(q) ||
        t.whyItMatters.toLowerCase().includes(q)
    );
  }, [glossaryFilter]);

  const hasActiveFilterOrSearch = Boolean(activeDomain || derivedConcernGroup || submittedQuery);

  return (
    <div id="rights-top" className="mx-auto max-w-5xl space-y-7 pb-6">
      {/* 1. Clear and Welcoming Layperson Introduction */}
      <section className="saksham-card p-5 sm:p-7 bg-surfaceWarm space-y-5">
        <div className="space-y-2.5">
          <span className="saksham-eyebrow">Step-by-Step Plain-Language Guide · India & Karnataka</span>
          <h1 className="text-2xl sm:text-3xl font-extrabold tracking-tight text-indigoDeep leading-tight">
            Understand My Rights
          </h1>
          <p className="text-[15px] sm:text-base text-charcoal leading-7 max-w-3xl">
            You do not need to know the names of laws or complicated legal words to start here. Choose the everyday
            situation closest to yours—or ask a question in your own words—to read calm, clear explanations of your
            property, family, home, and financial rights.
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-1">
          <div className="rounded-xl bg-canvasWarm border border-indigoDeep-100/75 px-4 py-3 space-y-1">
            <div className="text-xs font-extrabold text-indigoDeep flex items-center gap-1.5">
              <Compass className="h-4 w-4 text-tealMuted shrink-0" />
              <span>1. Start with your concern</span>
            </div>
            <p className="text-xs sm:text-[13px] text-charcoal-muted leading-relaxed">
              Topics are grouped around real family, marriage, property, and money situations—not law-book chapters.
            </p>
          </div>

          <div className="rounded-xl bg-canvasWarm border border-indigoDeep-100/75 px-4 py-3 space-y-1">
            <div className="text-xs font-extrabold text-indigoDeep flex items-center gap-1.5">
              <BookOpen className="h-4 w-4 text-tealMuted shrink-0" />
              <span>2. Simple words first</span>
            </div>
            <p className="text-xs sm:text-[13px] text-charcoal-muted leading-relaxed">
              Every guide explains what the rule means in everyday English and defines unfamiliar legal terms right on
              the card.
            </p>
          </div>

          <div className="rounded-xl bg-canvasWarm border border-indigoDeep-100/75 px-4 py-3 space-y-1">
            <div className="text-xs font-extrabold text-indigoDeep flex items-center gap-1.5">
              <Scale className="h-4 w-4 text-tealMuted shrink-0" />
              <span>3. Honest about conditions</span>
            </div>
            <p className="text-xs sm:text-[13px] text-charcoal-muted leading-relaxed">
              Rights can depend on personal law (religion/marriage law), Wills, and documents—important conditions are
              always highlighted.
            </p>
          </div>
        </div>
      </section>

      {/* 2. Everyday Question Search & Sample Prompts */}
      <section aria-labelledby="ask-rights-heading" className="saksham-card p-5 sm:p-6 space-y-4">
        <div className="space-y-1">
          <h2 id="ask-rights-heading" className="text-base sm:text-lg font-extrabold text-indigoDeep">
            Ask a question in your own words
          </h2>
          <p className="text-xs sm:text-sm text-charcoal-muted leading-relaxed">
            Describe what you are wondering about in everyday language—no section numbers needed.
          </p>
        </div>

        <form onSubmit={handleSearchSubmit} className="flex flex-col sm:flex-row gap-2.5">
          <div className="relative flex-1">
            <Search className="absolute left-3.5 top-3.5 h-4 w-4 text-charcoal-muted pointer-events-none" />
            <input
              type="text"
              aria-label="Ask a question about your rights in simple words"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="For example: 'Can my brothers deny my share because I am married?' or 'wedding jewellery in locker'"
              className="saksham-input pl-10 pr-9 text-sm sm:text-[15px]"
            />
            {searchQuery && (
              <button
                type="button"
                aria-label="Clear question text"
                onClick={() => setSearchQuery('')}
                className="absolute right-2.5 top-2.5 rounded-md p-1 text-charcoal-muted hover:bg-indigoDeep-50 hover:text-indigoDeep"
              >
                <X className="h-4 w-4" />
              </button>
            )}
          </div>
          <div className="flex gap-2 shrink-0">
            <button type="submit" disabled={askingAi || loading} className="saksham-btn-primary flex-1 sm:flex-initial">
              <Sparkles className="h-4 w-4" />
              <span>{askingAi ? 'Finding Answer...' : 'Find Guidance'}</span>
            </button>
            {hasActiveFilterOrSearch && (
              <button
                type="button"
                onClick={handleClearAll}
                className="saksham-btn-secondary px-3"
                title="Reset search and show all topics"
              >
                <RotateCcw className="h-4 w-4" />
                <span className="hidden sm:inline">Reset</span>
              </button>
            )}
          </div>
        </form>

        <div className="space-y-2 pt-0.5">
          <div className="text-xs font-semibold text-charcoal-muted">
            Not sure what to search? Tap a common question:
          </div>
          <div className="flex flex-wrap gap-2">
            {SAMPLE_EVERYDAY_SEARCHES.map((sample) => (
              <button
                key={sample}
                type="button"
                onClick={() => handleSampleQuestionClick(sample)}
                className={`rounded-lg border px-3 py-1.5 text-left text-xs sm:text-[13px] font-medium transition-colors ${
                  submittedQuery === sample
                    ? 'border-tealMuted bg-tealMuted-50 text-tealMuted-700 font-semibold'
                    : 'border-indigoDeep-100 bg-canvasWarm text-indigoDeep hover:bg-indigoDeep-50'
                }`}
              >
                “{sample}”
              </button>
            ))}
          </div>
        </div>
      </section>

      {errorMessage && (
        <div
          role="alert"
          className="rounded-xl border border-goldWarm-100 bg-goldWarm-50 px-4 py-3 text-sm text-charcoal flex items-start gap-2.5"
        >
          <AlertTriangle className="h-4 w-4 text-goldWarm-600 shrink-0 mt-0.5" />
          <span>{errorMessage}</span>
        </div>
      )}

      {/* Grounded RAG Explanation Card (when user asks a question >= 5 chars) */}
      {ragAnswer && (
        <section
          aria-label="Simple explanation from retrieved legal sources"
          className="saksham-card p-5 sm:p-7 border-l-4 border-l-tealMuted bg-surfaceWarm space-y-4"
        >
          <div className="flex flex-wrap items-start justify-between gap-3 border-b border-indigoDeep-100/75 pb-3.5">
            <div className="space-y-1">
              <span className="inline-flex items-center gap-1.5 text-xs font-extrabold uppercase tracking-wider text-tealMuted-700">
                <Sparkles className="h-4 w-4 text-tealMuted" /> Plain-Language Explanation Based on SAKSHAM Guides
              </span>
              <h3 className="text-base sm:text-lg font-extrabold text-indigoDeep">
                Your question: “{ragAnswer.query}”
              </h3>
            </div>
            <div className="flex items-center gap-2">
              {ragAnswer.mode_banner && (
                <span className="rounded-md bg-lavenderSoft-100 px-2.5 py-1 text-[11px] sm:text-xs font-semibold text-indigoDeep border border-indigoDeep-100">
                  {ragAnswer.mode_banner}
                </span>
              )}
              <button
                type="button"
                onClick={() => setRagAnswer(null)}
                aria-label="Close summary answer"
                className="rounded-lg p-1.5 text-charcoal-muted hover:bg-indigoDeep-50 hover:text-indigoDeep"
              >
                <X className="h-4 w-4" />
              </button>
            </div>
          </div>

          {/* Explicit Coverage Honesty Alert if user asked about missing/partially covered law */}
          {ragAnswer.corpus_coverage?.coverage_status === 'MISSING_SOURCE' && (
            <div className="rounded-xl border border-goldWarm-100 bg-goldWarm-50 px-4 py-3.5 text-xs sm:text-sm text-charcoal space-y-1 leading-relaxed">
              <div className="font-bold text-indigoDeep flex items-center gap-1.5">
                <AlertTriangle className="h-4 w-4 text-goldWarm-600 shrink-0" />
                <span>Important Note — Law Not Yet in This Guide Collection</span>
              </div>
              <p>
                Your question mentions{' '}
                <strong>{(ragAnswer.corpus_coverage.missing_sources || []).join(', ') || 'a specific Act'}</strong>,
                which is not yet verified inside SAKSHAM’s current guide collection. To protect you from inaccurate
                assumptions, we do not guess what unindexed laws say—please check with an advocate or free Legal Aid
                (Helpline 15100).
              </p>
            </div>
          )}

          {ragAnswer.corpus_coverage?.coverage_status === 'PARTIAL_COVERAGE' && (
            <div className="rounded-xl border border-goldWarm-100 bg-goldWarm-50/80 px-4 py-3 text-xs sm:text-sm text-charcoal leading-relaxed">
              <strong className="text-indigoDeep">Scope Note: </strong>
              SAKSHAM currently has partial cross-reference notes for{' '}
              <strong>{(ragAnswer.corpus_coverage.partial_sources || []).join(', ')}</strong>. Detailed rules and
              exceptions should be confirmed with a qualified lawyer.
            </div>
          )}

          <FormattedExplanationText markdown={ragAnswer.answer_markdown} />

          {ragAnswer.retrieved_sources?.length > 0 && (
            <div className="rounded-xl bg-canvasWarm border border-indigoDeep-100/75 p-4 space-y-2">
              <div className="text-xs font-extrabold uppercase tracking-wide text-indigoDeep">
                Legal sources used for this explanation (click to read full guide below):
              </div>
              <div className="flex flex-wrap gap-2">
                {ragAnswer.retrieved_sources.map((src: any) => {
                  const friendly = getLaypersonPresentation(src);
                  return (
                    <a
                      key={src.provision_id}
                      href={`#guide-${src.provision_id}`}
                      className="inline-flex items-center gap-1.5 rounded-lg border border-indigoDeep-100 bg-white px-3 py-1.5 text-xs font-semibold text-indigoDeep hover:border-tealMuted hover:bg-tealMuted-50/50 transition-colors"
                    >
                      <BookOpen className="h-3.5 w-3.5 text-tealMuted shrink-0" />
                      <span>{friendly ? friendly.everydayQuestionHeading : src.heading}</span>
                    </a>
                  );
                })}
              </div>
            </div>
          )}

          <div className="rounded-lg bg-lavenderSoft-100/80 border border-indigoDeep-100 px-4 py-3 text-xs sm:text-[13px] text-charcoal leading-relaxed">
            <strong className="text-indigoDeep">Please keep in mind: </strong>
            {ragAnswer.uncertainty_notice}
          </div>
        </section>
      )}

      {/* 3. Plain-English Legal Words Helper (Expandable Dictionary) */}
      <section className="saksham-card overflow-hidden">
        <button
          type="button"
          aria-expanded={showGlossary}
          onClick={() => setShowGlossary((prev) => !prev)}
          className="w-full px-5 py-4 flex items-center justify-between gap-3 text-left hover:bg-canvasWarm/70 transition-colors"
        >
          <div className="flex items-start sm:items-center gap-3">
            <div className="mt-0.5 sm:mt-0 flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-tealMuted-50 text-tealMuted-700 border border-tealMuted-100">
              <HelpCircle className="h-4 w-4" />
            </div>
            <div>
              <div className="text-sm sm:text-[15px] font-extrabold text-indigoDeep">
                Unfamiliar with legal words like “Intestate”, “Coparcenary”, “Partition”, or “RTC”?
              </div>
              <div className="text-xs sm:text-[13px] text-charcoal-muted">
                Open this quick plain-English word guide anytime—every topic below also explains its own legal words.
              </div>
            </div>
          </div>
          <span className="inline-flex items-center gap-1 rounded-lg border border-indigoDeep-100 bg-white px-3 py-1.5 text-xs font-bold text-indigoDeep shrink-0">
            <span>{showGlossary ? 'Hide Words' : 'Explain Legal Words'}</span>
            {showGlossary ? <ChevronUp className="h-3.5 w-3.5" /> : <ChevronDown className="h-3.5 w-3.5" />}
          </span>
        </button>

        {showGlossary && (
          <div className="border-t border-indigoDeep-100/80 bg-canvasWarm p-5 space-y-4">
            <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
              <p className="text-xs sm:text-[13px] text-charcoal-muted leading-relaxed max-w-2xl">
                These everyday explanations are designed to help you read comfortably. They are simplified reading aids,
                not complete legal definitions.
              </p>
              <input
                type="text"
                aria-label="Filter legal terms"
                value={glossaryFilter}
                onChange={(e) => setGlossaryFilter(e.target.value)}
                placeholder="Filter words (e.g., Will, Khata, Stridhan)..."
                className="saksham-input sm:max-w-xs py-2 text-xs sm:text-sm"
              />
            </div>

            <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
              {filteredGlossaryTerms.map((termItem) => (
                <div
                  key={termItem.id}
                  className="rounded-xl bg-surfaceWarm border border-indigoDeep-100/80 p-4 space-y-1.5"
                >
                  <div className="text-sm font-extrabold text-indigoDeep">{termItem.term}</div>
                  <p className="text-[13px] sm:text-sm text-charcoal leading-relaxed">
                    <strong className="text-tealMuted-700">In simple words: </strong>
                    {termItem.simpleMeaning}
                  </p>
                  <p className="text-xs text-charcoal-muted leading-relaxed">
                    <strong className="text-indigoDeep">Why it matters: </strong>
                    {termItem.whyItMatters}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}
      </section>

      {/* 4. Organise Legal Topics Around User Concerns */}
      <section aria-labelledby="browse-concerns-heading" className="space-y-4">
        <div className="flex flex-wrap items-end justify-between gap-2">
          <div>
            <h2 id="browse-concerns-heading" className="text-lg sm:text-xl font-extrabold text-indigoDeep">
              Browse by Your Situation
            </h2>
            <p className="text-xs sm:text-sm text-charcoal-muted">
              Choose the life area closest to your concern to narrow down the guides below.
            </p>
          </div>
          {(activeDomain || derivedConcernGroup) && (
            <button
              type="button"
              onClick={() => handleSelectDomainTopic('')}
              className="inline-flex items-center gap-1.5 rounded-lg border border-indigoDeep-100 bg-surfaceWarm px-3 py-1.5 text-xs font-bold text-indigoDeep hover:bg-indigoDeep-50"
            >
              <RotateCcw className="h-3.5 w-3.5 text-tealMuted" />
              <span>Return to All Topics</span>
            </button>
          )}
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
          {USER_CONCERN_GROUPS.map((group) => {
            const isSelected = derivedConcernGroup?.id === group.id;
            return (
              <button
                key={group.id}
                type="button"
                onClick={() => handleSelectConcernGroup(group)}
                className={`text-left rounded-xl border p-4 sm:p-5 transition-all flex flex-col justify-between gap-3 ${
                  isSelected
                    ? 'bg-tealMuted-50/75 border-tealMuted ring-1 ring-tealMuted/35 shadow-card'
                    : 'bg-surfaceWarm border-indigoDeep-100/90 hover:border-tealMuted/60 hover:bg-canvasWarm/60 shadow-card'
                }`}
              >
                <div className="space-y-2">
                  <div className="flex items-center justify-between gap-2">
                    <span className="inline-flex items-center gap-1.5 rounded-md bg-indigoDeep-50 px-2.5 py-1 text-[11px] font-bold text-indigoDeep">
                      <DomainIcon domainId={group.domains[0]} className="h-3.5 w-3.5 text-tealMuted" />
                      <span>
                        {group.domains.length} {group.domains.length === 1 ? 'topic' : 'related topics'}
                      </span>
                    </span>
                    {isSelected && (
                      <span className="text-[11px] font-extrabold uppercase tracking-wide text-tealMuted-700">
                        Selected
                      </span>
                    )}
                  </div>
                  <h3 className="text-[15px] sm:text-base font-extrabold text-indigoDeep leading-snug">
                    {group.title}
                  </h3>
                  <p className="text-xs sm:text-[13px] text-charcoal-muted leading-relaxed">
                    {group.everydaySubtitle}
                  </p>
                </div>

                <ul className="space-y-1 border-t border-indigoDeep-100/60 pt-2.5 text-xs text-indigoDeep/90">
                  {group.sampleQuestions.slice(0, 2).map((q) => (
                    <li key={q} className="flex items-start gap-1.5 leading-snug">
                      <span className="text-tealMuted font-bold shrink-0">•</span>
                      <span>{q}</span>
                    </li>
                  ))}
                </ul>
              </button>
            );
          })}
        </div>

        {/* Specific Legal Sub-Topic Filter Bar (Preserves all 10 existing domain_category routes & deep-links) */}
        <div className="saksham-card p-4 bg-canvasWarm/75 space-y-2.5">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="text-xs font-bold text-indigoDeep">
              {derivedConcernGroup
                ? `Specific topics inside "${derivedConcernGroup.title.replace(/^\d+\.\s*/, '')}":`
                : 'Or jump directly to a specific topic:'}
            </span>
            {activeDomain && (
              <span className="text-xs text-charcoal-muted">
                Official category: <strong>{DOMAIN_LABELS[activeDomain] || activeDomain}</strong>
              </span>
            )}
          </div>

          <div className="flex flex-wrap gap-2">
            <button
              type="button"
              onClick={() => handleSelectDomainTopic('')}
              className={`rounded-lg px-3 py-1.5 text-xs sm:text-[13px] font-semibold border transition-colors ${
                activeDomain === '' && !derivedConcernGroup
                  ? 'bg-indigoDeep text-white border-indigoDeep'
                  : 'bg-white text-charcoal border-indigoDeep-100 hover:bg-indigoDeep-50'
              }`}
            >
              All Rights Guides
            </button>

            {(derivedConcernGroup ? derivedConcernGroup.domains : Object.keys(DOMAIN_LABELS)).map((id) => (
              <button
                key={id}
                type="button"
                title={DOMAIN_LABELS[id]}
                onClick={() => handleSelectDomainTopic(id)}
                className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs sm:text-[13px] font-semibold border transition-colors ${
                  activeDomain === id
                    ? 'bg-tealMuted text-white border-tealMuted'
                    : 'bg-white text-charcoal border-indigoDeep-100 hover:bg-indigoDeep-50'
                }`}
              >
                <DomainIcon domainId={id} className="h-3.5 w-3.5 shrink-0" />
                <span>{FRIENDLY_DOMAIN_LABELS[id] || DOMAIN_LABELS[id]}</span>
              </button>
            ))}
          </div>
        </div>
      </section>

      {/* Active View Orientation & In-Page Question Jump Index */}
      {!loading && visibleProvisions.length > 0 && (
        <section className="rounded-xl border border-indigoDeep-100 bg-surfaceWarm p-4 sm:p-5 space-y-3">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div className="text-sm font-bold text-indigoDeep">
              Showing {visibleProvisions.length} {visibleProvisions.length === 1 ? 'guide' : 'guides'}
              {activeDomain
                ? ` for "${FRIENDLY_DOMAIN_LABELS[activeDomain] || DOMAIN_LABELS[activeDomain]}"`
                : derivedConcernGroup
                  ? ` in "${derivedConcernGroup.title.replace(/^\d+\.\s*/, '')}"`
                  : ''}
              {submittedQuery ? ` matching “${submittedQuery}”` : ''}
            </div>
            {hasActiveFilterOrSearch && (
              <button
                type="button"
                onClick={handleClearAll}
                className="text-xs font-bold text-tealMuted-700 hover:underline"
              >
                Clear filter & view all guides
              </button>
            )}
          </div>

          {visibleProvisions.length > 1 && (
            <div className="space-y-1.5 pt-1 border-t border-indigoDeep-100/70">
              <div className="text-xs font-semibold text-charcoal-muted">
                Questions explained on this page (click any question to jump straight to it):
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-1.5 pt-1">
                {visibleProvisions.map((item, idx) => {
                  const guide = getLaypersonPresentation(item);
                  const questionTitle = guide ? guide.everydayQuestionHeading : item.heading;
                  return (
                    <a
                      key={item.provision_id}
                      href={`#guide-${item.provision_id}`}
                      className="group flex items-start gap-2 rounded-lg px-2.5 py-1.5 text-xs sm:text-[13px] font-semibold text-indigoDeep hover:bg-canvasWarm transition-colors"
                    >
                      <span className="font-extrabold text-tealMuted-700 shrink-0">{idx + 1}.</span>
                      <span className="group-hover:underline leading-snug">{questionTitle}</span>
                    </a>
                  );
                })}
              </div>
            </div>
          )}
        </section>
      )}

      {/* 5. Main Rights Guides List — Structured in 6 Progressive Layperson Sections */}
      {loading ? (
        <div className="saksham-card py-12 px-6 text-center text-sm font-semibold text-charcoal-muted">
          Loading clear, plain-language legal rights guides...
        </div>
      ) : visibleProvisions.length === 0 ? (
        <div className="saksham-card p-8 text-center space-y-3">
          <p className="text-base font-bold text-indigoDeep">No guides matched your current filter or search words.</p>
          <p className="text-sm text-charcoal-muted max-w-lg mx-auto leading-relaxed">
            Try using everyday words (such as “father’s property”, “Will”, “gold jewellery”, “maintenance”, or “free
            lawyer”) or view all rights topics.
          </p>
          <div className="pt-1 flex flex-wrap justify-center gap-2.5">
            {activeDomain && submittedQuery && (
              <button
                type="button"
                onClick={async () => {
                  setSearchParams({});
                  await executeQuery(submittedQuery, '');
                }}
                className="saksham-btn-teal text-xs sm:text-sm"
              >
                Search across all topics instead
              </button>
            )}
            <button type="button" onClick={handleClearAll} className="saksham-btn-secondary text-xs sm:text-sm">
              Show All Rights Guides
            </button>
          </div>
        </div>
      ) : (
        <div className="space-y-7">
          {visibleProvisions.map((item, guideIndex) => {
            const guide = getLaypersonPresentation(item);
            const isSecularOrAllWomen =
              /all religions|all women|all faiths|secular|across india/i.test(item.personal_law_applicability || '') &&
              !/hindus, buddhists|christians, parsis|muslims/i.test(item.personal_law_applicability || '');
            const explainedTerms = (guide?.explainedTermIds || [])
              .map((tid) => PLAIN_LEGAL_TERMS[tid])
              .filter(Boolean);
            const showExactLaw = Boolean(openTechnicalLawIds[item.provision_id]);

            return (
              <article
                id={`guide-${item.provision_id}`}
                key={item.provision_id}
                className="saksham-card overflow-hidden scroll-mt-20"
              >
                {/* Card Header: Everyday Question First, Official Heading Preserved Underneath */}
                <div className="border-b border-indigoDeep-100/80 bg-canvasWarm/70 px-5 py-5 sm:px-7 sm:py-6 space-y-2.5">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="inline-flex items-center gap-1.5 rounded-md bg-tealMuted-50 border border-tealMuted-100 px-2.5 py-1 text-xs font-bold text-tealMuted-700">
                        <DomainIcon domainId={item.domain_category} className="h-3.5 w-3.5 shrink-0" />
                        <span>
                          {FRIENDLY_DOMAIN_LABELS[item.domain_category] ||
                            DOMAIN_LABELS[item.domain_category] ||
                            item.domain_category}
                        </span>
                      </span>
                      <span
                        className={`rounded-md px-2.5 py-1 text-xs font-semibold border ${
                          isSecularOrAllWomen
                            ? 'bg-indigoDeep-50 border-indigoDeep-100 text-indigoDeep'
                            : 'bg-goldWarm-50 border-goldWarm-100 text-indigoDeep'
                        }`}
                      >
                        {isSecularOrAllWomen
                          ? 'Applies Across All Religions'
                          : 'Depends on Personal Law — Check Scope Below'}
                      </span>
                    </div>

                    {visibleProvisions.length > 2 && guideIndex > 0 && (
                      <a
                        href="#rights-top"
                        className="inline-flex items-center gap-1 text-xs font-semibold text-charcoal-muted hover:text-indigoDeep"
                      >
                        <ArrowUp className="h-3.5 w-3.5" />
                        <span>Top of page</span>
                      </a>
                    )}
                  </div>

                  <h2 className="text-xl sm:text-[22px] font-extrabold text-indigoDeep leading-snug max-w-3xl">
                    {guide ? guide.everydayQuestionHeading : item.heading}
                  </h2>

                  {guide && (
                    <p className="text-xs sm:text-[13px] text-charcoal-muted">
                      <span className="font-semibold text-indigoDeep/85">Legal topic covered: </span>
                      {item.heading}
                    </p>
                  )}
                </div>

                <div className="p-5 sm:p-7 space-y-6">
                  {/* SECTION 1: What does this mean? */}
                  <section aria-label="What does this mean" className="space-y-3.5">
                    <h3 className="text-sm sm:text-[15px] font-extrabold text-indigoDeep flex items-center gap-2">
                      <span className="flex h-6 w-6 items-center justify-center rounded-full bg-indigoDeep text-white text-xs font-bold shrink-0">
                        1
                      </span>
                      <span>What does this mean in everyday life?</span>
                    </h3>

                    {guide?.quickPlainSummary && (
                      <div className="rounded-xl bg-tealMuted-50/70 border border-tealMuted-100 px-4 py-3.5 text-sm sm:text-[15px] text-charcoal leading-7 max-w-3xl">
                        <strong className="text-tealMuted-700">Short answer: </strong>
                        {guide.quickPlainSummary}
                      </div>
                    )}

                    <p className="text-[15px] sm:text-base text-charcoal leading-7 max-w-3xl">
                      {item.plain_language_explanation}
                    </p>

                    {/* Contextual Plain-English Definitions of Technical Terms Used in This Guide */}
                    {explainedTerms.length > 0 && (
                      <div className="rounded-xl bg-canvasWarm border border-indigoDeep-100/75 p-4 space-y-2.5 max-w-3xl">
                        <div className="text-xs font-extrabold uppercase tracking-wide text-indigoDeep flex items-center gap-1.5">
                          <Info className="h-3.5 w-3.5 text-tealMuted shrink-0" />
                          <span>Legal words in this section, explained simply</span>
                        </div>
                        <div className="grid grid-cols-1 sm:grid-cols-2 gap-2.5">
                          {explainedTerms.map((t) => (
                            <div
                              key={t.id}
                              className="rounded-lg bg-surfaceWarm border border-indigoDeep-100/70 p-3 text-xs sm:text-[13px] leading-relaxed"
                            >
                              <div className="font-bold text-indigoDeep">{t.term}</div>
                              <div className="text-charcoal-muted mt-0.5">{t.simpleMeaning}</div>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}
                  </section>

                  {/* SECTION 2: What does the law say? */}
                  <section aria-label="What does the law say" className="space-y-3 border-t border-indigoDeep-100/70 pt-5">
                    <h3 className="text-sm sm:text-[15px] font-extrabold text-indigoDeep flex items-center gap-2">
                      <span className="flex h-6 w-6 items-center justify-center rounded-full bg-indigoDeep text-white text-xs font-bold shrink-0">
                        2
                      </span>
                      <span>What does the law say?</span>
                    </h3>

                    <div className="rounded-xl bg-indigoDeep-50/45 border border-indigoDeep-100/80 p-4 sm:p-5 space-y-3 max-w-3xl">
                      <p className="text-sm sm:text-[15px] text-charcoal leading-7">
                        {guide ? guide.whatTheLawSaysPlain : item.legal_text_or_principle}
                      </p>

                      <div className="rounded-lg bg-surfaceWarm border border-indigoDeep-100/70 px-3.5 py-2.5 text-xs sm:text-[13px] text-charcoal leading-relaxed">
                        <strong className="text-indigoDeep">Who this rule applies to: </strong>
                        {item.personal_law_applicability}
                      </div>

                      {guide && item.legal_text_or_principle && (
                        <div>
                          <button
                            type="button"
                            aria-expanded={showExactLaw}
                            onClick={() => toggleTechnicalLaw(item.provision_id)}
                            className="inline-flex items-center gap-1.5 text-xs font-bold text-tealMuted-700 hover:underline pt-0.5"
                          >
                            <BookOpen className="h-3.5 w-3.5" />
                            <span>
                              {showExactLaw
                                ? 'Hide technical statutory & judgment wording'
                                : 'View exact statutory section & court principle'}
                            </span>
                            {showExactLaw ? (
                              <ChevronUp className="h-3.5 w-3.5" />
                            ) : (
                              <ChevronDown className="h-3.5 w-3.5" />
                            )}
                          </button>

                          {showExactLaw && (
                            <div className="mt-2.5 rounded-lg bg-surfaceWarm border border-indigoDeep-100 p-3.5 text-xs sm:text-[13px] text-charcoal-muted leading-relaxed">
                              <div className="font-bold text-indigoDeep mb-1">
                                Statutory Provision & Judicial Principle:
                              </div>
                              {item.legal_text_or_principle}
                            </div>
                          )}
                        </div>
                      )}
                    </div>
                  </section>

                  {/* SECTION 3: When might this apply to me? (Everyday Situation Example) */}
                  {guide?.everydayExample && (
                    <section
                      aria-label="When might this apply to me"
                      className="space-y-3 border-t border-indigoDeep-100/70 pt-5"
                    >
                      <h3 className="text-sm sm:text-[15px] font-extrabold text-indigoDeep flex items-center gap-2">
                        <span className="flex h-6 w-6 items-center justify-center rounded-full bg-indigoDeep text-white text-xs font-bold shrink-0">
                          3
                        </span>
                        <span>When might this apply to me? (Everyday example)</span>
                      </h3>

                      <div className="rounded-xl bg-lavenderSoft-100/75 border border-lavenderSoft-300/85 p-4 sm:p-5 space-y-2 max-w-3xl">
                        <div className="text-xs font-extrabold uppercase tracking-wide text-indigoDeep flex items-center gap-1.5">
                          <Lightbulb className="h-4 w-4 text-tealMuted shrink-0" />
                          <span>Illustrative Family Situation</span>
                        </div>
                        <p className="text-sm sm:text-[15px] text-charcoal leading-7">{guide.everydayExample}</p>
                        <p className="text-xs text-charcoal-muted italic">
                          Note: Every family’s legal outcome depends on its own dates, personal law, and verified
                          documents.
                        </p>
                      </div>
                    </section>
                  )}

                  {/* SECTION 4: What should I know? (Important Conditions, Exceptions & Karnataka Context) */}
                  <section aria-label="What should I know" className="space-y-3 border-t border-indigoDeep-100/70 pt-5">
                    <h3 className="text-sm sm:text-[15px] font-extrabold text-indigoDeep flex items-center gap-2">
                      <span className="flex h-6 w-6 items-center justify-center rounded-full bg-indigoDeep text-white text-xs font-bold shrink-0">
                        {guide?.everydayExample ? '4' : '3'}
                      </span>
                      <span>What should I know? (Conditions, exceptions & Karnataka rules)</span>
                    </h3>

                    <div
                      className={`grid grid-cols-1 ${
                        item.karnataka_implementation_note ? 'md:grid-cols-2' : ''
                      } gap-4`}
                    >
                      <div className="rounded-xl bg-goldWarm-50/85 border border-goldWarm-100 p-4 space-y-2">
                        <div className="text-xs font-extrabold uppercase tracking-wide text-indigoDeep flex items-center gap-1.5">
                          <AlertTriangle className="h-4 w-4 text-goldWarm-600 shrink-0" />
                          <span>Important Conditions & Exceptions</span>
                        </div>
                        <p className="text-sm text-charcoal leading-relaxed">{item.caution_note}</p>
                        {guide?.additionalScopeCaution && (
                          <p className="text-xs sm:text-[13px] text-charcoal-muted border-t border-goldWarm-100 pt-2 leading-relaxed">
                            <strong className="text-indigoDeep">Personal-law exception check: </strong>
                            {guide.additionalScopeCaution}
                          </p>
                        )}
                      </div>

                      {item.karnataka_implementation_note && (
                        <div className="rounded-xl bg-tealMuted-50/55 border border-tealMuted-100 p-4 space-y-2">
                          <div className="text-xs font-extrabold uppercase tracking-wide text-tealMuted-700 flex items-center gap-1.5">
                            <MapPin className="h-4 w-4 text-tealMuted shrink-0" />
                            <span>If You Are in Karnataka</span>
                          </div>
                          <p className="text-sm text-charcoal leading-relaxed">{item.karnataka_implementation_note}</p>
                        </div>
                      )}
                    </div>
                  </section>

                  {/* SECTION 5: What can I do next? (Practical Steps, Common FAQs & App Assistance) */}
                  <section aria-label="What can I do next" className="space-y-4 border-t border-indigoDeep-100/70 pt-5">
                    <h3 className="text-sm sm:text-[15px] font-extrabold text-indigoDeep flex items-center gap-2">
                      <span className="flex h-6 w-6 items-center justify-center rounded-full bg-indigoDeep text-white text-xs font-bold shrink-0">
                        {guide?.everydayExample ? '5' : '4'}
                      </span>
                      <span>What can I do next?</span>
                    </h3>

                    {item.practical_next_steps?.length > 0 && (
                      <ol className="space-y-2.5 max-w-3xl">
                        {item.practical_next_steps.map((step: string, idx: number) => (
                          <li
                            key={idx}
                            className="flex items-start gap-3 rounded-xl bg-canvasWarm border border-indigoDeep-100/70 px-4 py-3 text-sm sm:text-[15px] text-charcoal leading-relaxed"
                          >
                            <span className="mt-0.5 flex h-5 w-5 items-center justify-center rounded-full bg-tealMuted-100 text-xs font-extrabold text-tealMuted-700 shrink-0">
                              {idx + 1}
                            </span>
                            <span>{step}</span>
                          </li>
                        ))}
                      </ol>
                    )}

                    {/* Frequently Asked Questions inside this topic */}
                    {item.faqs?.length > 0 && (
                      <div className="space-y-2.5 pt-1 max-w-3xl">
                        <div className="text-xs font-extrabold uppercase tracking-wider text-charcoal-muted flex items-center gap-1.5">
                          <HelpCircle className="h-3.5 w-3.5 text-tealMuted" />
                          <span>Common questions women ask on this topic</span>
                        </div>
                        <div className="space-y-2.5">
                          {item.faqs.map((faq: any, idx: number) => (
                            <div
                              key={idx}
                              className="rounded-xl border border-indigoDeep-100/80 bg-surfaceWarm p-4 space-y-1.5"
                            >
                              <div className="text-sm sm:text-[15px] font-bold text-indigoDeep leading-snug">
                                Q: {faq.q}
                              </div>
                              <p className="text-sm text-charcoal leading-relaxed">
                                <strong className="text-tealMuted-700">Answer: </strong>
                                {faq.a}
                              </p>
                            </div>
                          ))}
                        </div>
                      </div>
                    )}

                    {/* Contextual Bridges to Existing SAKSHAM Features */}
                    <div className="rounded-xl bg-indigoDeep-50/45 border border-indigoDeep-100/80 p-4 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                      <div className="text-xs sm:text-[13px] text-charcoal leading-relaxed">
                        <strong className="text-indigoDeep">Need help applying this to your situation? </strong>
                        Answer simple one-at-a-time questions or reach verified legal support.
                      </div>
                      <div className="flex flex-wrap items-center gap-2 shrink-0">
                        <Link to="/get-help" className="saksham-btn-teal text-xs py-2 px-3.5">
                          <MessageSquareHeart className="h-3.5 w-3.5" />
                          <span>Get Step-by-Step Help</span>
                        </Link>
                        <Link to="/legal-aid" className="saksham-btn-secondary text-xs py-2 px-3">
                          <HelpingHand className="h-3.5 w-3.5 text-tealMuted" />
                          <span>Free Legal Aid (15100)</span>
                        </Link>
                        {user?.role === 'CLIENT' ? (
                          <Link to="/client/documents" className="saksham-btn-secondary text-xs py-2 px-3">
                            <FileText className="h-3.5 w-3.5 text-indigoDeep" />
                            <span>My Documents</span>
                          </Link>
                        ) : (
                          <Link to="/find-lawyer" className="saksham-btn-secondary text-xs py-2 px-3">
                            <UserCheck className="h-3.5 w-3.5 text-indigoDeep" />
                            <span>Find a Lawyer</span>
                          </Link>
                        )}
                      </div>
                    </div>
                  </section>

                  {/* SECTION 6: Which law covers this? (Source Reference Footer) */}
                  <section
                    aria-label="Which law covers this"
                    className="rounded-xl bg-canvasWarm border border-indigoDeep-100/85 p-4 space-y-2"
                  >
                    <div className="flex flex-wrap items-start justify-between gap-3">
                      <div className="space-y-1">
                        <div className="text-xs font-extrabold uppercase tracking-wider text-charcoal-muted flex items-center gap-1.5">
                          <span className="flex h-5 w-5 items-center justify-center rounded-full bg-indigoDeep-100 text-[11px] font-bold text-indigoDeep">
                            {guide?.everydayExample ? '6' : '5'}
                          </span>
                          <span>Which law covers this?</span>
                        </div>
                        <div className="text-sm font-extrabold text-indigoDeep">{item.section_or_citation}</div>
                      </div>

                      {item.source?.official_reference_url && (
                        <a
                          href={item.source.official_reference_url}
                          target="_blank"
                          rel="noreferrer"
                          className="inline-flex items-center gap-1.5 rounded-lg border border-indigoDeep-100 bg-surfaceWarm px-3 py-1.5 text-xs font-bold text-tealMuted-700 hover:bg-tealMuted-50 transition-colors shrink-0"
                        >
                          <span>Official Source ({item.source.source_type?.replace(/_/g, ' ')})</span>
                          <ExternalLink className="h-3.5 w-3.5" />
                        </a>
                      )}
                    </div>

                    <div className="text-xs text-charcoal-muted leading-relaxed space-y-0.5 pt-0.5">
                      {item.source?.title && (
                        <div>
                          <strong className="text-indigoDeep">Primary Source: </strong>
                          {item.source.title}
                          {item.source.version_or_amendment_note ? ` — ${item.source.version_or_amendment_note}` : ''}
                        </div>
                      )}
                      {item.source?.jurisdiction && (
                        <div>
                          <strong className="text-indigoDeep">Jurisdiction: </strong>
                          {item.source.jurisdiction}
                        </div>
                      )}
                    </div>
                  </section>
                </div>
              </article>
            );
          })}
        </div>
      )}

      {/* Supportive Next-Step Guidance Card */}
      <section className="saksham-card p-5 sm:p-6 bg-lavenderSoft-100/65 border-indigoDeep-100 flex flex-col md:flex-row md:items-center justify-between gap-4">
        <div className="space-y-1 max-w-2xl">
          <h2 className="text-base sm:text-lg font-extrabold text-indigoDeep">
            Still unsure which law applies to your family’s situation?
          </h2>
          <p className="text-xs sm:text-sm text-charcoal leading-relaxed">
            You do not have to figure it out alone. Answer simple step-by-step questions in{' '}
            <strong>Get Legal Help</strong> to organise your facts, or check free government legal representation under
            Section 12(c) (National Helpline <strong>15100</strong>).
          </p>
        </div>
        <div className="flex flex-wrap gap-2.5 shrink-0">
          <Link to="/get-help" className="saksham-btn-primary text-xs sm:text-sm">
            <span>Start Guided Legal Help</span>
            <ArrowRight className="h-4 w-4" />
          </Link>
          <Link to="/legal-aid" className="saksham-btn-secondary text-xs sm:text-sm">
            <CheckCircle2 className="h-4 w-4 text-tealMuted" />
            <span>Free Legal Aid Directory</span>
          </Link>
        </div>
      </section>

      {/* Corpus Provenance & Legal Safety Disclaimers */}
      <div className="space-y-3">
        {corpusNotice && (
          <div className="rounded-xl border border-tealMuted-100 bg-tealMuted-50/75 px-4 py-3 text-xs sm:text-[13px] text-tealMuted-700 font-medium flex items-start gap-2.5 leading-relaxed">
            <ShieldCheck className="h-4 w-4 shrink-0 mt-0.5" />
            <span>{corpusNotice}</span>
          </div>
        )}

        <LegalSafetyBanner isDemoAi={systemHealth?.ai_is_demo_mode ?? true} />
      </div>
    </div>
  );
};
