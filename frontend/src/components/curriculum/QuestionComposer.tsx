import { KeyboardEvent } from 'react';
import { Loader2, Send } from 'lucide-react';

interface QuestionComposerProps {
  value: string;
  onChange: (value: string) => void;
  onSubmit: () => void;
  loading: boolean;
  stepLabel: string;
  preferCached: boolean;
  onToggleCached: (value: boolean) => void;
  error: string;
  examples: string[];
  onPickExample: (question: string) => void;
}

const QuestionComposer = ({
  value,
  onChange,
  onSubmit,
  loading,
  stepLabel,
  preferCached,
  onToggleCached,
  error,
  examples,
  onPickExample,
}: QuestionComposerProps) => {
  const disabled = loading || value.trim().length < 2;

  const handleKeyDown = (event: KeyboardEvent<HTMLTextAreaElement>) => {
    if (event.key === 'Enter' && !event.shiftKey) {
      event.preventDefault();
      if (!disabled) onSubmit();
    }
  };

  return (
    <section className="paper-card px-4 py-4 md:px-5">
      <div className="mb-3 flex flex-wrap items-center justify-between gap-3">
        <span className="label-caps">Ask about a major, minor, course or curriculum year</span>
        <label className="flex cursor-pointer items-center gap-2 text-[13px] text-[#4A5468]">
          <input
            type="checkbox"
            checked={preferCached}
            onChange={(event) => onToggleCached(event.target.checked)}
            className="h-4 w-4 accent-[#1B3A6B]"
          />
          Demo-safe mode: serve pre-loaded baseline answers first
        </label>
      </div>

      <textarea
        value={value}
        onChange={(event) => onChange(event.target.value)}
        onKeyDown={handleKeyDown}
        rows={3}
        placeholder="e.g. What are the core course requirements for an Economics major and a Statistics minor?"
        aria-label="Your curriculum question"
        className="w-full resize-y rounded border border-[#C4BDAD] bg-white px-3 py-2 text-[15px] leading-relaxed text-[#16243D] outline-none placeholder:text-[#7C8598] focus:border-[#1B3A6B]"
      />

      <div className="mt-3 flex flex-wrap items-center gap-3">
        <button
          type="button"
          onClick={onSubmit}
          disabled={disabled}
          className="inline-flex min-h-[40px] items-center gap-2 rounded bg-[#1B3A6B] px-4 text-[14px] font-medium text-white transition-colors duration-150 hover:bg-[#142B50] disabled:cursor-not-allowed disabled:bg-[#C4BDAD]"
        >
          {loading ? (
            <Loader2 className="h-4 w-4 animate-spin" aria-hidden="true" />
          ) : (
            <Send className="h-4 w-4" aria-hidden="true" />
          )}
          {loading ? 'Working' : 'Ask'}
        </button>
        <span className="text-[13px] text-[#7C8598]">Enter to ask · Shift+Enter for a new line</span>
      </div>

      {loading && (
        <p role="status" aria-busy="true" className="mt-3 flex items-center gap-2 text-[13px] text-[#4A5468]">
          <span className="flex gap-1" aria-hidden="true">
            <span className="compass-dot h-1.5 w-1.5 rounded-full bg-[#1B3A6B]" />
            <span className="compass-dot h-1.5 w-1.5 rounded-full bg-[#1B3A6B] [animation-delay:150ms]" />
            <span className="compass-dot h-1.5 w-1.5 rounded-full bg-[#1B3A6B] [animation-delay:300ms]" />
          </span>
          {stepLabel}
        </p>
      )}

      {error && (
        <p className="mt-3 border-l-[3px] border-l-[#A3312A] bg-[#FBF0DC] px-3 py-2 text-[13px] text-[#A3312A]">
          {error}
        </p>
      )}

      <div className="mt-4 border-t border-[#DCD7CC] pt-3">
        <span className="label-caps">Sample questions for a first walkthrough</span>
        <div className="mt-2 flex flex-wrap gap-2">
          {examples.map((example) => (
            <button
              key={example}
              type="button"
              onClick={() => onPickExample(example)}
              className="min-h-[32px] rounded-full border border-[#C4BDAD] bg-[#FBFAF7] px-3 text-[13px] text-[#16243D] transition-colors duration-150 hover:border-[#1B3A6B] hover:bg-[#E7EEF7]"
            >
              {example}
            </button>
          ))}
        </div>
      </div>
    </section>
  );
};

export default QuestionComposer;
