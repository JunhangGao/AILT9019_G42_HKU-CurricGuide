import { ExternalLink } from 'lucide-react';

import { CorpusSource } from '@/lib/curriculum';

interface CorpusPanelProps {
  years: string[];
  selectedYear: string;
  onSelectYear: (year: string) => void;
  sources: CorpusSource[];
  chunkCount: number;
  cachedCount: number;
  loading: boolean;
}

/** Sticky right-hand panel: which year is being searched and what the corpus contains. */
const CorpusPanel = ({
  years,
  selectedYear,
  onSelectYear,
  sources,
  chunkCount,
  cachedCount,
  loading,
}: CorpusPanelProps) => {
  const grouping = years.map((year) => ({
    year,
    items: sources.filter((source) => source.curriculum_year === year),
  }));

  return (
    <aside className="paper-card sticky top-4 px-4 py-4" aria-label="Corpus and curriculum year">
      <span className="label-caps">Corpus &amp; curriculum year</span>

      <div className="mt-3">
        <label htmlFor="year-filter" className="mb-1 block text-[13px] text-[#4A5468]">
          Search year (filtered before retrieval)
        </label>
        <select
          id="year-filter"
          value={selectedYear}
          onChange={(event) => onSelectYear(event.target.value)}
          className="min-h-[36px] w-full rounded border border-[#C4BDAD] bg-white px-2 text-[14px] text-[#16243D]"
        >
          <option value="">Auto-detect / latest loaded year</option>
          {years.map((year) => (
            <option key={year} value={year}>
              {year}
            </option>
          ))}
        </select>
        <p className="mt-2 text-[12px] text-[#7C8598]">
          Requirements from different academic years are never mixed: passages outside the selected year are
          excluded before scoring.
        </p>
      </div>

      <dl className="mt-4 grid grid-cols-2 gap-2 border-y border-[#DCD7CC] py-3 text-[13px]">
        <div>
          <dt className="label-caps">Passages</dt>
          <dd className="font-mono-code text-[16px] text-[#16243D]">{chunkCount}</dd>
        </div>
        <div>
          <dt className="label-caps">Cached answers</dt>
          <dd className="font-mono-code text-[16px] text-[#16243D]">{cachedCount}</dd>
        </div>
      </dl>

      <div className="mt-3">
        <span className="label-caps">Loaded sources</span>
        {loading && <p className="mt-2 text-[13px] text-[#7C8598]">Loading corpus…</p>}
        {!loading && sources.length === 0 && (
          <p className="mt-2 text-[13px] text-[#7C8598]">No sources loaded for this year.</p>
        )}
        <div className="mt-2 max-h-[320px] space-y-3 overflow-y-auto pr-1">
          {grouping.map(({ year, items }) =>
            items.length === 0 ? null : (
              <div key={year}>
                <p className="font-mono-code mb-1 text-[12px] text-[#4A5468]">{year}</p>
                <ul className="space-y-2">
                  {items.map((source) => (
                    <li key={source.id} className="border-l-2 border-l-[#DCD7CC] pl-2">
                      <p className="text-[13px] font-medium text-[#16243D]">{source.programme}</p>
                      <p className="text-[12px] text-[#4A5468]">
                        {source.programme_type} · {source.faculty}
                      </p>
                      <div className="mt-1 flex flex-wrap items-center gap-2">
                        {source.is_demo && (
                          <span className="rounded-full bg-[#FBF0DC] px-2 py-0.5 text-[11px] font-medium text-[#B4741A]">
                            DEMO
                          </span>
                        )}
                        {source.source_url && (
                          <a
                            href={source.source_url}
                            target="_blank"
                            rel="noreferrer"
                            className="inline-flex items-center gap-1 text-[12px] text-[#1B3A6B] underline underline-offset-2"
                          >
                            source
                            <ExternalLink className="h-3 w-3" aria-hidden="true" />
                          </a>
                        )}
                      </div>
                    </li>
                  ))}
                </ul>
              </div>
            ),
          )}
        </div>
      </div>
    </aside>
  );
};

export default CorpusPanel;
