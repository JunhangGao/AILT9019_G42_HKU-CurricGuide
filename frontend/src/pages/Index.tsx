import { Link } from 'react-router-dom';
import { ArrowRight, BookOpen, CheckCircle2, ShieldAlert } from 'lucide-react';

import PipelineStrip from '@/components/curriculum/PipelineStrip';

const EXAMPLES = [
  'What are the core course requirements for an Economics major?',
  'What are the core course requirements for an Economics major and a Statistics minor?',
  'What prerequisites do I need before taking ECON2011?',
];

const BUILT_FOR = [
  'A fixed corpus of official HKU faculty and department handbook sources, each labelled with its curriculum year.',
  'Year-filtered retrieval: passages outside the selected year are excluded before scoring, so requirements are never mixed across years.',
  'Structured answers with the verbatim cited passage and the handbook link attached to every claim.',
  'A safety layer that refuses out-of-corpus, administrative, personal-case and irrelevant requests.',
];

const NEVER_DOES = [
  'Evaluate your transcript, grades or graduation eligibility.',
  'Register you for a major, declare a minor, or approve enrolment.',
  'Override or waive a prerequisite.',
  'Replace your faculty adviser or academic office in any decision.',
];

const Index = () => (
  <main>
    <section className="mx-auto max-w-[1200px] px-6 pb-10 pt-12 md:px-10">
      <p className="label-caps">HKU curriculum lookup · fixed handbook corpus</p>
      <h1 className="mt-3 max-w-[20ch] font-display text-[38px] font-bold leading-[1.1] text-[#16243D] md:text-[48px]">
        Find the courses a major or minor actually requires.
      </h1>
      <p className="mt-5 max-w-[62ch] text-[17px] leading-relaxed text-[#4A5468]">
        Ask in plain language about course combinations, prerequisites or curriculum structure, and get a
        structured answer drawn from official handbook sources — with the exact passage it came from, and the
        curriculum year it applies to. When the corpus does not cover something, the tool says so instead of
        guessing.
      </p>

      <div className="mt-7 flex flex-wrap items-center gap-3">
        <Link
          to="/ask"
          className="inline-flex min-h-[44px] items-center gap-2 rounded bg-[#1B3A6B] px-5 text-[15px] font-medium text-white transition-colors duration-150 hover:bg-[#142B50]"
        >
          Start asking
          <ArrowRight className="h-4 w-4" aria-hidden="true" />
        </Link>
        <Link
          to="/readme"
          className="inline-flex min-h-[44px] items-center gap-2 rounded border border-[#1B3A6B] px-5 text-[15px] font-medium text-[#1B3A6B] transition-colors duration-150 hover:bg-[#E7EEF7]"
        >
          See sample questions
        </Link>
        <Link
          to="/evaluate"
          className="inline-flex min-h-[44px] items-center gap-2 rounded border border-[#C4BDAD] px-5 text-[15px] font-medium text-[#4A5468] transition-colors duration-150 hover:bg-[#F4F1EA]"
        >
          Run the test table
        </Link>
      </div>

      <div className="mt-8">
        <span className="label-caps">Try one of these</span>
        <ul className="mt-3 grid grid-cols-1 gap-3 md:grid-cols-3">
          {EXAMPLES.map((example) => (
            <li key={example}>
              <Link
                to="/ask"
                state={{ question: example }}
                className="paper-card block h-full px-4 py-3 text-[14px] leading-relaxed text-[#16243D] transition-colors duration-150 hover:border-[#1B3A6B] hover:bg-[#E7EEF7]"
              >
                {example}
              </Link>
            </li>
          ))}
        </ul>
      </div>
    </section>

    <section className="border-y border-[#DCD7CC] bg-[#F4F1EA]">
      <div className="mx-auto max-w-[1200px] px-6 py-10 md:px-10">
        <h2 className="font-display text-[24px] font-semibold">How a question is answered</h2>
        <p className="mt-1 max-w-[70ch] text-[15px] text-[#4A5468]">
          Request, method, result — the same pipeline the project proposal describes.
        </p>
        <div className="mt-6">
          <PipelineStrip />
        </div>
      </div>
    </section>

    <section className="mx-auto max-w-[1200px] px-6 py-10 md:px-10">
      <div className="grid grid-cols-1 gap-8 md:grid-cols-2">
        <div>
          <h2 className="flex items-center gap-2 font-display text-[22px] font-semibold">
            <BookOpen className="h-5 w-5 text-[#1F6F5C]" aria-hidden="true" />
            What it does
          </h2>
          <ul className="mt-4 space-y-3">
            {BUILT_FOR.map((item) => (
              <li key={item} className="flex gap-2 text-[15px] leading-relaxed text-[#16243D]">
                <CheckCircle2 className="mt-1 h-4 w-4 shrink-0 text-[#1F6F5C]" aria-hidden="true" />
                <span>{item}</span>
              </li>
            ))}
          </ul>
        </div>
        <div>
          <h2 className="flex items-center gap-2 font-display text-[22px] font-semibold">
            <ShieldAlert className="h-5 w-5 text-[#A3312A]" aria-hidden="true" />
            What it never does
          </h2>
          <ul className="mt-4 space-y-3">
            {NEVER_DOES.map((item) => (
              <li
                key={item}
                className="border-l-[3px] border-l-[#A3312A] bg-white px-3 py-2 text-[15px] leading-relaxed text-[#16243D]"
              >
                {item}
              </li>
            ))}
          </ul>
          <p className="mt-4 text-[14px] leading-relaxed text-[#4A5468]">
            Administrative requests are declined and redirected to the{' '}
            <span className="font-medium text-[#16243D]">HKU Student Information System (SIS)</span> or your
            faculty office.
          </p>
        </div>
      </div>
    </section>
  </main>
);

export default Index;
