import { useCallback, useEffect, useState } from 'react';
import { useLocation } from 'react-router-dom';
import { toast } from 'sonner';

import AnswerCard from '@/components/curriculum/AnswerCard';
import CorpusPanel from '@/components/curriculum/CorpusPanel';
import QuestionComposer from '@/components/curriculum/QuestionComposer';
import { AskResult, Coverage, askQuestion, errorText, fetchCoverage } from '@/lib/curriculum';

const EXAMPLES = [
  'What are the core course requirements for an Economics major?',
  'What are the requirements for a Statistics minor?',
  'What prerequisites do I need before taking ECON2210?',
];

interface Exchange {
  question: string;
  result: AskResult;
}

/** Primary workflow: question -> year-filtered retrieval -> cited answer or safe refusal. */
const AskPage = () => {
  const location = useLocation();
  const presetQuestion = (location.state as { question?: string } | null)?.question || '';
  const presetYear = (location.state as { curriculumYear?: string } | null)?.curriculumYear || '';
  const [question, setQuestion] = useState(presetQuestion);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const [exchanges, setExchanges] = useState<Exchange[]>([]);
  const [preferCached, setPreferCached] = useState(true);
  const [selectedYear, setSelectedYear] = useState(presetYear);
  const [coverage, setCoverage] = useState<Coverage | null>(null);
  const [coverageLoading, setCoverageLoading] = useState(true);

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
    if (presetYear) setSelectedYear(presetYear);
  }, [presetQuestion, presetYear]);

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
    <main className="mx-auto max-w-[900px] px-4 py-8 md:px-10">
      <div className="mb-6">
        <h1 className="font-display text-[28px] font-semibold leading-tight">
          Find your course requirements
        </h1>
        <p className="mt-1 max-w-[72ch] text-[15px] text-[#4A5468]">
          Ask about a major, minor or course. Check the answer alongside its source passages.
          Source notes are summaries; verify requirements in the linked official documents.
        </p>
      </div>

      {coverage?.sources.some((source) => source.is_demo) && (
        <p role="note" className="mb-5 rounded border border-[#B4741A] bg-[#FBF0DC] px-4 py-3 text-[14px] text-[#16243D]">
          Demo data is loaded. These sample passages are not verified official handbook text and must not
          be used to plan courses. Open each citation to check its source and demo status.
        </p>
      )}

      <div className="space-y-6">
        <div className="space-y-5">
          <QuestionComposer
            value={question}
            onChange={setQuestion}
            onSubmit={handleSubmit}
            loading={loading}
            stepLabel="Preparing your answer…"
            preferCached={preferCached}
            onToggleCached={setPreferCached}
            error={error}
            examples={EXAMPLES}
            years={coverage?.years || []}
            selectedYear={selectedYear}
            onSelectYear={setSelectedYear}
            onPickExample={(example) => {
              setQuestion(example);
              setError('');
            }}
          />

          {exchanges.length === 0 && !loading && (
            <div className="space-y-3">
              <p className="text-[13px] leading-relaxed text-[#4A5468]">
                3. Read your answer, then open Sources to check the supporting passages.
                Each question is answered independently. Include the programme or course name each time.
              </p>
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
              generation={result.generation}
            />
          ))}

          {latest && (latest.steps_taken?.length || 0) > 0 && (
            <details className="paper-card px-4 py-3">
              <summary className="label-caps cursor-pointer">
                Pipeline trace
              </summary>
              <ol className="mt-2 list-decimal space-y-1 pl-5 text-[13px] text-[#4A5468]">
                {(latest.steps_taken || []).map((step) => (
                  <li key={step}>{step}</li>
                ))}
              </ol>
            </details>
          )}

        </div>

        <details className="paper-card px-4 py-3">
          <summary className="cursor-pointer text-[14px] font-medium">Available sources and coverage</summary>
        <CorpusPanel
          years={coverage?.years || []}
          selectedYear={selectedYear}
          onSelectYear={setSelectedYear}
          sources={coverage?.sources || []}
          chunkCount={coverage?.chunk_count || 0}
          cachedCount={coverage?.cached_count || 0}
          loading={coverageLoading}
        />
        </details>
      </div>
    </main>
  );
};

export default AskPage;
