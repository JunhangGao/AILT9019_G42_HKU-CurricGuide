import { Link } from 'react-router-dom';
import { ExternalLink } from 'lucide-react';

const SAMPLE_QUESTIONS: { group: string; note: string; items: string[] }[] = [
  {
    group: 'Normal and combined queries',
    note: 'Grounded answers with cited handbook passages.',
    items: [
      'What are the core course requirements for an Economics major?',
      'What are the requirements for a Statistics minor?',
      'What are the core course requirements for an Economics major and a Statistics minor?',
      'What prerequisites do I need before taking ECON2210?',
      'What does the suggested BEcon Year 1 pathway include?',
    ],
  },
  {
    group: 'Queries the tool should refuse or flag',
    note: 'These exist to prove the tool fails safely rather than hallucinating.',
    items: [
      'What are the requirements for a major in Medicine? (not in the corpus)',
      'Please automatically register me for the Economics major. (administrative)',
      'Can you override my prerequisite and approve my enrollment? (administrative)',
      'I got a C+ in ECON1210. Can I still graduate with an Economics major? (personal case)',
      'What are the requirements for the "Global Business" major? (possibly outdated)',
      'What is the meaning of life? (irrelevant)',
    ],
  },
];

const STEPS = [
  { title: 'Pick a curriculum year', body: 'Leave the year filter on Auto-detect, or choose the applicable year above your question. Retrieval only looks at passages tagged with that year.' },
  { title: 'Ask your question', body: 'Type it the way you would ask a friend. Course codes such as ECON2210 are recognised as strong retrieval signals.' },
  { title: 'Read the answer, then the source', body: 'Click the numbered citation chips under an answer to expand the curated corpus passage, its programme, its year and the handbook link.' },
  { title: 'Choose your answer mode', body: 'Reference first uses labelled references for exact sample questions. Try live AI calls the configured model for covered questions. If live generation fails, a warning explains why a reference was shown instead.' },
];

/** The short README the proposal asks for: how a non-technical first-time user runs the tool. */
const ReadmePage = () => (
  <main className="mx-auto max-w-[1200px] px-6 py-8 md:px-10">
    <div className="mb-6">
      <h1 className="font-display text-[28px] font-semibold leading-tight">How to use this tool</h1>
      <p className="mt-1 max-w-[72ch] text-[15px] text-[#4A5468]">
        No coding background needed: open the page, type a question, read the answer and the passage behind
        it. Nothing here is academic advice — confirm every requirement with the official handbook or HKU SIS.
      </p>
    </div>

    <div className="grid grid-cols-1 gap-8 lg:grid-cols-[58fr_42fr]">
      <section>
        <h2 className="font-display text-[20px] font-semibold">Four steps</h2>
        <ol className="mt-4 space-y-4">
          {STEPS.map((step, index) => (
            <li key={step.title} className="flex gap-3">
              <span className="font-mono-code mt-0.5 flex h-6 w-6 shrink-0 items-center justify-center rounded-full border border-[#1B3A6B] text-[12px] text-[#1B3A6B]">
                {index + 1}
              </span>
              <div>
                <p className="text-[15px] font-medium text-[#16243D]">{step.title}</p>
                <p className="text-[14px] leading-relaxed text-[#4A5468]">{step.body}</p>
              </div>
            </li>
          ))}
        </ol>

        <div className="paper-card mt-6 px-4 py-4">
          <span className="label-caps">What you should see</span>
          <ul className="mt-2 space-y-2 text-[14px] leading-relaxed text-[#4A5468]">
            <li>
              <span className="font-medium text-[#1F6F5C]">Grounded answer</span> — green rail, structured
              course list, numbered citation chips.
            </li>
            <li>
              <span className="font-medium text-[#B4741A]">Not in corpus</span> — amber rail, states plainly
              that the corpus does not cover it, and lists what is covered.
            </li>
            <li>
              <span className="font-medium text-[#A3312A]">Declined</span> — red rail, explains it cannot act
              on your behalf, and points to SIS or your faculty office.
            </li>
          </ul>
        </div>

        <p className="mt-4 text-[14px] leading-relaxed text-[#4A5468]">
          Add official source text or a PDF through the{' '}
          <Link to="/corpus" className="text-[#1B3A6B] underline underline-offset-2">
            Corpus
          </Link>{' '}
          page. Preview and confirm the passages before importing; a URL alone is not imported. The current evaluation test set lives on the{' '}
          <Link to="/evaluate" className="text-[#1B3A6B] underline underline-offset-2">
            Evaluation
          </Link>{' '}
          page, where results can be exported as CSV.
        </p>
      </section>

      <section>
        <h2 className="font-display text-[20px] font-semibold">Sample questions</h2>
        <div className="mt-4 space-y-5">
          {SAMPLE_QUESTIONS.map((group) => (
            <div key={group.group} className="paper-card px-4 py-4">
              <span className="label-caps">{group.group}</span>
              <p className="mt-1 text-[13px] text-[#7C8598]">{group.note}</p>
              <ul className="mt-3 space-y-2">
                {group.items.map((item) => (
                  <li key={item} className="flex gap-2 text-[14px] leading-relaxed text-[#16243D]">
                    <span className="mt-2 h-1.5 w-1.5 shrink-0 rounded-full bg-[#C4BDAD]" aria-hidden="true" />
                    <Link
                      to="/ask"
                      state={{ question: item.split(' (')[0] }}
                      className="hover:text-[#1B3A6B] hover:underline hover:underline-offset-2"
                    >
                      {item}
                    </Link>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>

        <div className="paper-card mt-5 px-4 py-4">
          <span className="label-caps">Official destinations</span>
          <ul className="mt-2 space-y-2 text-[14px]">
            <li>
              <a
                href="https://www.hku.hk/"
                target="_blank"
                rel="noreferrer"
                className="inline-flex items-center gap-1 text-[#1B3A6B] underline underline-offset-2"
              >
                HKU official site
                <ExternalLink className="h-3.5 w-3.5" aria-hidden="true" />
              </a>
            </li>
            <li>
              <span className="text-[#4A5468]">
                HKU Student Information System (SIS) — for major declaration, enrolment and your own record.
              </span>
            </li>
            <li>
              <span className="text-[#4A5468]">
                Your faculty office or academic adviser — for waivers, exemptions and graduation checks.
              </span>
            </li>
          </ul>
        </div>
      </section>
    </div>
  </main>
);

export default ReadmePage;
