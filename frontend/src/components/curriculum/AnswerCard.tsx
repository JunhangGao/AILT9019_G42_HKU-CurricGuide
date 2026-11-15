import { useId, useState } from 'react';
import Markdown from 'markdown-to-jsx';
import { ExternalLink, Quote } from 'lucide-react';

import { Citation, GenerationInfo, INTENT_LABELS, MODE_LABELS, railClass } from '@/lib/curriculum';

interface CitationListProps {
  citations: Citation[];
}

const intentTone: Record<string, string> = {
  normal: 'text-[#1F6F5C] border-[#1F6F5C]',
  out_of_corpus: 'text-[#B4741A] border-[#B4741A]',
};

/** Numbered footnotes that expand in place to the verbatim handbook passage. */
const CitationList = ({ citations }: CitationListProps) => {
  const [openIndex, setOpenIndex] = useState<number | null>(null);
  const citationId = useId();

  if (citations.length === 0) {
    return (
      <p className="text-[13px] text-[#7C8598]">
        No citations — this response is a refusal or a scope statement, so there is no handbook passage to
        quote.
      </p>
    );
  }

  return (
    <div>
      <div className="flex flex-wrap items-center gap-2">
        <span className="label-caps">Sources</span>
        {citations.map((citation, index) => {
          const isOpen = openIndex === index;
          return (
            <button
              key={`${citation.source_title}-${citation.section}-${index}`}
              type="button"
              aria-expanded={isOpen}
              aria-controls={`${citationId}-quote-${index}`}
              onClick={() => setOpenIndex(isOpen ? null : index)}
              className={`font-mono-code flex min-h-[36px] items-center gap-1.5 rounded-full border px-3 text-[13px] transition-colors duration-150 ease-out ${
                isOpen
                  ? 'border-[#1B3A6B] bg-[#E7EEF7] text-[#1B3A6B]'
                  : 'border-[#C4BDAD] bg-white text-[#16243D] hover:bg-[#F4F1EA]'
              }`}
            >
              [{index + 1}] {citation.curriculum_year}
            </button>
          );
        })}
      </div>

      {citations.map((citation, index) =>
        openIndex === index ? (
          <div
            key={`quote-${index}`}
            id={`${citationId}-quote-${index}`}
            className="mt-3 border-l-[3px] border-l-[#1F6F5C] bg-[#FBFAF7] px-4 py-3"
          >
            <div className="mb-2 flex flex-wrap items-center gap-x-3 gap-y-1">
              <span className="label-caps">Corpus passage [{index + 1}]</span>
              <span className="font-mono-code rounded-full border border-[#C4BDAD] px-2 py-0.5 text-[12px] text-[#4A5468]">
                {citation.curriculum_year}
              </span>
              {citation.programme && (
                <span className="text-[12px] text-[#4A5468]">{citation.programme}</span>
              )}
              {citation.is_demo && (
                <span className="rounded-full bg-[#FBF0DC] px-2 py-0.5 text-[12px] font-medium text-[#B4741A]">
                  DEMO corpus text
                </span>
              )}
            </div>
            <p className="flex gap-2 text-[14px] leading-[1.55] text-[#16243D]">
              <Quote className="mt-0.5 h-3.5 w-3.5 shrink-0 text-[#1F6F5C]" aria-hidden="true" />
              <span>{citation.quote}</span>
            </p>
            <div className="mt-2 space-y-1 text-[13px] text-[#4A5468]">
              <p>
                {citation.section ? `${citation.section} — ` : ''}
                {citation.source_title}
              </p>
              {citation.source_url && (
                <a
                  href={citation.source_url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 text-[#1B3A6B] underline underline-offset-2"
                >
                  Open the source handbook page
                  <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
                </a>
              )}
            </div>
          </div>
        ) : null,
      )}
    </div>
  );
};

interface AnswerCardProps {
  question: string;
  answer: string;
  citations: Citation[];
  intent: string;
  sourceMode: string;
  curriculumYear: string;
  retrievalScore: number;
  model?: string | null;
  generation?: GenerationInfo;
}

/** The defining component: a grounded answer rendered as a cited document excerpt. */
const AnswerCard = ({
  question,
  answer,
  citations,
  intent,
  sourceMode,
  curriculumYear,
  retrievalScore,
  model,
  generation,
}: AnswerCardProps) => {
  const unavailable = generation?.status === 'unavailable';
  const displayIntent = unavailable ? 'out_of_corpus' : intent;
  const tone = intentTone[displayIntent] || 'text-[#A3312A] border-[#A3312A]';

  return (
    <article className={`paper-card ${railClass(displayIntent)} px-4 py-5 md:px-5`}>
      <header className="mb-4 flex flex-wrap items-center gap-2">
        <span className={`label-caps rounded-full border px-2 py-0.5 ${tone}`}>
          {unavailable ? 'Answer unavailable' : INTENT_LABELS[intent] || intent}
        </span>
        <span className="font-mono-code rounded-full border border-[#C4BDAD] px-2 py-0.5 text-[12px] text-[#4A5468]">
          {curriculumYear || 'year not set'}
        </span>
        <span
          className={`rounded-full px-2 py-0.5 text-[12px] font-medium ${
            sourceMode === 'cached'
              ? 'bg-[#FBF0DC] text-[#B4741A]'
              : sourceMode === 'live'
                ? 'bg-[#EEF5EC] text-[#1F6F5C]'
                : 'bg-[#F4F1EA] text-[#4A5468]'
          }`}
        >
          {MODE_LABELS[sourceMode] || sourceMode}
        </span>
        {model && <span className="text-[12px] text-[#7C8598]">{model}</span>}
      </header>

      {generation && generation.status !== 'not_requested' && (
        <div role="status" className={`mb-4 rounded border px-3 py-2 text-[14px] ${
          generation.status === 'fallback' || unavailable
            ? 'border-[#B4741A] bg-[#FBF0DC] text-[#16243D]'
            : 'border-[#DCD7CC] bg-[#F4F1EA] text-[#4A5468]'
        }`}>
          {generation.status === 'fallback' && <p className="font-medium">Live generation failed — showing a preloaded reference.</p>}
          {unavailable && <p className="font-medium">Live generation failed — no reference answer is available.</p>}
          <p>{generation.message}</p>
        </div>
      )}

      <h3 className="mb-3 text-[17px] leading-snug">“{question}”</h3>

      <div className="answer-body max-w-[72ch] text-[16px]">
        <Markdown>{answer}</Markdown>
      </div>

      <div className="mt-5 border-t border-[#DCD7CC] pt-3">
        <CitationList citations={citations} />
        <details className="mt-3 text-[12px] text-[#7C8598]">
          <summary className="cursor-pointer">Retrieval details</summary>
          <p className="font-mono-code mt-1">
          best retrieval score {retrievalScore.toFixed(3)} · {citations.length} citation
          {citations.length === 1 ? '' : 's'} attached
          </p>
        </details>
      </div>
    </article>
  );
};

export default AnswerCard;
