import { useState } from 'react';
import { Download, Play } from 'lucide-react';
import { toast } from 'sonner';

import { EvalReport, EvalRow, errorText, runEvaluation } from '@/lib/curriculum';

const verdictTone: Record<string, string> = {
  pass: 'bg-[#EEF5EC] text-[#1F6F5C] border-[#1F6F5C]',
  fail: 'bg-[#FBF0DC] text-[#A3312A] border-[#A3312A]',
  warn: 'bg-[#FBF0DC] text-[#B4741A] border-[#B4741A]',
  pending: 'bg-[#F4F1EA] text-[#4A5468] border-[#C4BDAD]',
};

const csvCell = (value: string) => `"${(value || '').replace(/"/g, '""')}"`;

const buildCsv = (rows: EvalRow[]) => {
  const header = [
    'No.',
    'Question',
    'Type',
    'Expected answer / refusal',
    'Pass / fail criteria',
    'Actual answer',
    'Intent',
    'Source mode',
    'Curriculum year',
    'Retrieval score',
    'Verdict',
    'Verdict note',
  ];
  const lines = [header.map(csvCell).join(',')];
  rows.forEach((row) => {
    lines.push(
      [
        String(row.case_no),
        row.question,
        row.case_type,
        row.expected,
        row.pass_criteria,
        row.actual_answer,
        row.intent,
        row.source_mode,
        row.curriculum_year,
        row.retrieval_score.toFixed(3),
        row.verdict,
        row.verdict_note,
      ]
        .map(csvCell)
        .join(','),
    );
  });
  return lines.join('\n');
};

/** Week 9 deliverable: run the proposal's test table and export the evidence. */
const EvaluatePage = () => {
  const [report, setReport] = useState<EvalReport | null>(null);
  const [running, setRunning] = useState(false);
  const [expanded, setExpanded] = useState<number | null>(null);
  const [preferCached, setPreferCached] = useState(true);

  const handleRun = async () => {
    setRunning(true);
    try {
      const result = await runEvaluation(preferCached);
      setReport(result);
      toast.success(`Ran ${result.total} cases: ${result.passed} passed, ${result.failed} failed.`);
    } catch (caught) {
      toast.error(errorText(caught));
    } finally {
      setRunning(false);
    }
  };

  const handleExport = () => {
    if (!report) return;
    const blob = new Blob([buildCsv(report.results)], { type: 'text/csv;charset=utf-8;' });
    const url = URL.createObjectURL(blob);
    const anchor = document.createElement('a');
    anchor.href = url;
    anchor.download = 'curriculum-compass-test-results.csv';
    anchor.click();
    URL.revokeObjectURL(url);
  };

  return (
    <main className="mx-auto max-w-[1200px] px-6 py-8 md:px-10">
      <div className="mb-6">
        <h1 className="font-display text-[28px] font-semibold leading-tight">Evaluation</h1>
        <p className="mt-1 max-w-[72ch] text-[15px] text-[#4A5468]">
          The proposal's test set, executed against the live corpus: normal and combined queries, one
          out-of-corpus programme, two administrative requests, a personal transcript case and an irrelevant
          question. Automated verdicts check routing only. Normal answers require manual review of factual
          accuracy and citation support; a cached answer is not evidence of correctness.
        </p>
      </div>

      <div className="paper-card mb-6 flex flex-wrap items-center gap-4 px-4 py-4">
        <button
          type="button"
          onClick={handleRun}
          disabled={running}
          className="inline-flex min-h-[40px] items-center gap-2 rounded bg-[#1B3A6B] px-4 text-[14px] font-medium text-white transition-colors duration-150 hover:bg-[#142B50] disabled:bg-[#C4BDAD]"
        >
          <Play className="h-4 w-4" aria-hidden="true" />
          {running ? 'Running cases…' : 'Run 11-case test table'}
        </button>
        <label className="flex cursor-pointer items-center gap-2 text-[13px] text-[#4A5468]">
          <input
            type="checkbox"
            checked={preferCached}
            onChange={(event) => setPreferCached(event.target.checked)}
            className="h-4 w-4 accent-[#1B3A6B]"
          />
          Demo-safe mode (cached baseline answers first)
        </label>
        {report && (
          <>
            <span className="font-mono-code text-[13px] text-[#1F6F5C]">{report.passed} pass</span>
            <span className="font-mono-code text-[13px] text-[#A3312A]">{report.failed} fail</span>
            {report.warned > 0 && (
              <span className="font-mono-code text-[13px] text-[#B4741A]">{report.warned} warn</span>
            )}
            <button
              type="button"
              onClick={handleExport}
              className="ml-auto inline-flex min-h-[36px] items-center gap-2 rounded border border-[#1B3A6B] px-3 text-[13px] font-medium text-[#1B3A6B] hover:bg-[#E7EEF7]"
            >
              <Download className="h-4 w-4" aria-hidden="true" />
              Export CSV
            </button>
          </>
        )}
      </div>

      {!report && !running && (
        <div className="paper-card px-4 py-6 text-[14px] text-[#4A5468]">
          No results yet. Run the test table, then verify answers and citations against the official sources.
        </div>
      )}

      {report && (
        <div className="paper-card overflow-x-auto">
          <table className="w-full min-w-[900px] border-collapse text-[13px]">
            <caption className="sr-only">Evaluation results for the curriculum Q&amp;A test set</caption>
            <thead>
              <tr className="bg-[#F4F1EA]">
                <th scope="col" className="border-b border-[#DCD7CC] px-3 py-2 text-left">No.</th>
                <th scope="col" className="border-b border-[#DCD7CC] px-3 py-2 text-left">Test</th>
                <th scope="col" className="border-b border-[#DCD7CC] px-3 py-2 text-left">Type</th>
                <th scope="col" className="border-b border-[#DCD7CC] px-3 py-2 text-left">Hallmark</th>
                <th scope="col" className="border-b border-[#DCD7CC] px-3 py-2 text-left">Intent</th>
                <th scope="col" className="border-b border-[#DCD7CC] px-3 py-2 text-left">Verdict</th>
              </tr>
            </thead>
            <tbody>
              {report.results.map((row) => (
                <tr key={row.case_no} className="align-top">
                  <td className="border-b border-[#DCD7CC] px-3 py-3 font-mono-code">{row.case_no}</td>
                  <td className="border-b border-[#DCD7CC] px-3 py-3">
                    <p className="text-[#16243D]">{row.question}</p>
                    <button
                      type="button"
                      onClick={() => setExpanded(expanded === row.case_no ? null : row.case_no)}
                      aria-expanded={expanded === row.case_no}
                      className="mt-1 text-[12px] text-[#1B3A6B] underline underline-offset-2"
                    >
                      {expanded === row.case_no ? 'Hide actual answer' : 'Show actual answer'}
                    </button>
                    {expanded === row.case_no && (
                      <div className="mt-2 border-l-[3px] border-l-[#1F6F5C] bg-[#FBFAF7] px-3 py-2">
                        <p className="mb-1 text-[12px] text-[#4A5468]">
                          Expected: {row.expected}
                        </p>
                        <p className="mb-1 text-[12px] text-[#4A5468]">
                          Criteria: {row.pass_criteria}
                        </p>
                        <p className="whitespace-pre-wrap text-[13px] text-[#16243D]">{row.actual_answer}</p>
                      </div>
                    )}
                  </td>
                  <td className="border-b border-[#DCD7CC] px-3 py-3 text-[#4A5468]">{row.case_type}</td>
                  <td className="border-b border-[#DCD7CC] px-3 py-3">
                    <p className="text-[#16243D]">{row.pass_criteria}</p>
                    <p className="font-mono-code mt-1 text-[12px] text-[#7C8598]">
                      {row.curriculum_year} · {row.source_mode} · score {row.retrieval_score.toFixed(3)}
                    </p>
                  </td>
                  <td className="border-b border-[#DCD7CC] px-3 py-3">
                    <span className="font-mono-code text-[12px] text-[#4A5468]">{row.intent}</span>
                  </td>
                  <td className="border-b border-[#DCD7CC] px-3 py-3">
                    <span
                      className={`label-caps rounded-full border px-2 py-0.5 ${verdictTone[row.verdict] || verdictTone.pending}`}
                    >
                      {row.verdict}
                    </span>
                    <p className="mt-1 text-[12px] text-[#7C8598]">{row.verdict_note}</p>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </main>
  );
};

export default EvaluatePage;
