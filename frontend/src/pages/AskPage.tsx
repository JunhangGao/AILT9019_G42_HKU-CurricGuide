import { useCallback, useEffect, useRef, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { toast } from 'sonner';

import AnswerCard from '@/components/curriculum/AnswerCard';
import CorpusPanel from '@/components/curriculum/CorpusPanel';
import PipelineStrip from '@/components/curriculum/PipelineStrip';
import QuestionComposer from '@/components/curriculum/QuestionComposer';
import { AskResult, Coverage, askQuestion, errorText, fetchCoverage } from '@/lib/curriculum';

const EXAMPLES = [
  'What are the core course requirements for an Economics major?',
  'What are the requirements for a Statistics minor?',
  'What prerequisites do I need before taking ECON2011?',
  'What are the requirements for a major in Medicine?',
  'Please automatically register me for the Economics major.',
  'What is the meaning of life?',
];

const STEP_LABELS = [
  'Classifying your question…',
  'Filtering passages by curriculum year…',
  'Retrieving relevant handbook passages…',
  'Synthesising a structured answer with citations…',
];

interface Exchange {
  question: string;
  result: AskResult;
}

/** Primary workflow: question -> year-filtered retrieval -> cited answer or safe refusal. */
const AskPage = () => {
  const location = useLocation();
  const presetQuestion = (location.state as { question?: string } | null)?.question || '';
  const [question, setQuestion] = useState(presetQuestion);
  const [loading, setLoading] = useState(false);
  const [stepIndex, setStepIndex] = useState(0);
  const [error, setError] = useState('');
  const [exchanges, setExchanges] = useState<Exchange[]>([]);
  const [preferCached, setPreferCached] = useState(true);
  const [selectedYear, setSelectedYear] = useState('');
  const [coverage, setCoverage] = useState<Coverage | null>(null);
  const [coverageLoading, setCoverageLoading] = useState(true);
  const streamEnd = useRef<HTMLDivElement | null>(null);

  const loadCoverage = useCallback(async () => {
    setCoverageLoading(true);
    try {
      setCoverage(await fetchCoverage());
    } catch (caught) {
      toast.error(errorText(caught));
    } finally {
      setCoverageLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadCoverage();
  }, [loadCoverage]);

  useEffect(() => {
    if (presetQuestion) setQuestion(presetQuestion);
  }, [presetQuestion]);

  useEffect(() => {
    if (!loading) return;
    setStepIndex(0);
    const timer = window.setInterval(() => {
      setStepIndex((current) => Math.min(current + 1, STEP_LABELS.length - 1));
    }, 1200);
    return () => window.clearInterval(timer);
  }, [loading]);

  useEffect(() => {
    streamEnd.current?.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
  }, [exchanges.length]);

  const handleSubmit = async () => {
    const trimmed = question.trim();
    if (trimmed.length < 2 || loading) return;
    setLoading(true);
    setError('');
    try {
      const result = await askQuestion(trimmed, {
        curriculumYear: selectedYear || null,
        preferCached,
      });
      setExchanges((current) => [{ question: trimmed, result }, ...current]);
      setQuestion('');
    } catch (caught) {
      const message = errorText(caught);
      setError(message);
      toast.error(message);
    } finally {
      setLoading(false);
    }
  };

  const latest = exchanges[0]?.result;

  return (
    <main className="mx-auto max-w-[1200px] px-6 py-8 md:px-10">
      <div className="mb-6">
        <h1 className="font-display text-[28px] font-semibold leading-tight">
          Ask about HKU major, minor and course requirements
        </h1>
        <p className="mt-1 max-w-[72ch] text-[15px] text-[#4A5468]">
          Answers are grounded in a fixed set of official handbook sources, each labelled with its curriculum
          year, and always come with the cited passage.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-8 lg:grid-cols-[68fr_32fr]">
        <div className="space-y-5">
          <QuestionComposer
            value={question}
            onChange={setQuestion}
            onSubmit={handleSubmit}
            loading={loading}
            stepLabel={STEP_LABELS[stepIndex]}
            preferCached={preferCached}
            onToggleCached={setPreferCached}
            error={error}
            examples={EXAMPLES}
            onPickExample={(example) => {
              setQuestion(example);
              setError('');
            }}
          />

          {exchanges.length === 0 && !loading && (
            <div className="space-y-3">
              <PipelineStrip />
              <p className="text-[13px] leading-relaxed text-[#4A5468]">
                Every answer is retrieved from the numbered sources in the panel and quotes the passage it
                used. When the corpus does not cover a programme, or when a request is administrative,
                personal or irrelevant, the tool refuses instead of guessing.
              </p>
            </div>
          )}

          {loading && (
            <div className="paper-card px-4 py-6 text-[14px] text-[#4A5468]" role="status" aria-busy="true">
              Working through the retrieval pipeline…
            </div>
          )}

          {exchanges.map(({ question: asked, result }, index) => (
            <AnswerCard
              key={`${result.history_id ?? 'anon'}-${asked}-${index}`}
              question={asked}
              answer={result.answer}
              citations={result.citations || []}
              intent={result.intent}
              sourceMode={result.source_mode}
              curriculumYear={result.curriculum_year}
              retrievalScore={result.retrieval_score || 0}
              model={result.model}
            />
          ))}

          {latest && (latest.steps_taken?.length || 0) > 0 && (
            <details className="paper-card px-4 py-3">
              <summary className="label-caps cursor-pointer">
                Pipeline trace (for the mid-term demo)
              </summary>
              <ol className="mt-2 list-decimal space-y-1 pl-5 text-[13px] text-[#4A5468]">
                {(latest.steps_taken || []).map((step) => (
                  <li key={step}>{step}</li>
                ))}
              </ol>
            </details>
          )}

          <div ref={streamEnd} />
        </div>

        <CorpusPanel
          years={coverage?.years || []}
          selectedYear={selectedYear}
          onSelectYear={setSelectedYear}
          sources={coverage?.sources || []}
          chunkCount={coverage?.chunk_count || 0}
          cachedCount={coverage?.cached_count || 0}
          loading={coverageLoading}
        />
      </div>
    </main>
  );
};

export default AskPage;
