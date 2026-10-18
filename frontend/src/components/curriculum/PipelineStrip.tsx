/** The one decorative graphic: the proposal's request -> method -> result pipeline. */

const STAGES = [
  {
    label: 'Input',
    detail: 'Student question: course combinations, prerequisites, curriculum structure',
  },
  {
    label: 'Processing',
    detail: 'Year filter, retrieve passages, synthesise with citations',
  },
  {
    label: 'Output',
    detail: 'Structured answer plus the cited passage and handbook link',
  },
];

const BOX_WIDTH = 268;
const BOX_GAP = 48;
const LINE_HEIGHT = 16;

/** Wrap stage text into at most `maxLines` lines of `maxChars`, so nothing is clipped. */
const wrapText = (text: string, maxChars: number, maxLines: number): string[] => {
  const words = text.split(' ');
  const lines: string[] = [];
  let current = '';
  words.forEach((word) => {
    const candidate = current ? `${current} ${word}` : word;
    if (candidate.length <= maxChars || !current) {
      current = candidate;
    } else {
      lines.push(current);
      current = word;
    }
  });
  if (current) lines.push(current);

  if (lines.length > maxLines) {
    const kept = lines.slice(0, maxLines);
    const last = kept[maxLines - 1];
    kept[maxLines - 1] = `${last.slice(0, Math.max(maxChars - 1, 1)).trimEnd()}…`;
    return kept;
  }
  return lines;
};

const PipelineStrip = () => {
  const boxHeight = 26 + STAGES.length * LINE_HEIGHT + 18;

  return (
    <svg
      viewBox={`0 0 900 ${boxHeight + 70}`}
      role="img"
      aria-label="Pipeline: a student question goes through year-filtered retrieval and synthesis, producing a structured answer with citations"
      className="h-auto w-full"
    >
      {STAGES.map((stage, index) => {
        const x = index * (BOX_WIDTH + BOX_GAP);
        const lines = wrapText(stage.detail, 34, 2);
        return (
          <g key={stage.label}>
            <rect
              x={x}
              y="16"
              width={BOX_WIDTH}
              height={boxHeight}
              rx="6"
              fill="#FFFFFF"
              stroke="#C4BDAD"
              strokeWidth="1"
            />
            <text x={x + 14} y={38} fill="#4A5468" fontSize="11" letterSpacing="1.1">
              {stage.label.toUpperCase()}
            </text>
            {lines.map((line, lineIndex) => (
              <text
                key={line}
                x={x + 14}
                y={38 + LINE_HEIGHT * (lineIndex + 1)}
                fill="#16243D"
                fontSize="12.5"
              >
                {line}
              </text>
            ))}
            {index < STAGES.length - 1 && (
              <path
                d={`M ${x + BOX_WIDTH + 8} ${16 + boxHeight / 2} L ${x + BOX_WIDTH + BOX_GAP - 10} ${
                  16 + boxHeight / 2
                }`}
                stroke="#1B3A6B"
                strokeWidth="1.5"
                markerEnd="url(#compass-arrow)"
              />
            )}
          </g>
        );
      })}

      <defs>
        <marker id="compass-arrow" markerWidth="8" markerHeight="8" refX="6" refY="4" orient="auto">
          <path d="M0,0 L8,4 L0,8 z" fill="#1B3A6B" />
        </marker>
      </defs>

      <line
        x1="0"
        y1={boxHeight + 26}
        x2="900"
        y2={boxHeight + 26}
        stroke="#DCD7CC"
        strokeWidth="1"
      />
      <text x="0" y={boxHeight + 46} fill="#1F6F5C" fontSize="12">
        Build: small browser Q&amp;A over a curated HKU curriculum corpus
      </text>
      <text x="0" y={boxHeight + 64} fill="#A3312A" fontSize="12">
        Not: academic advising · transcript evaluation · enrolment approval · replacing official advisers
      </text>
    </svg>
  );
};

export default PipelineStrip;
