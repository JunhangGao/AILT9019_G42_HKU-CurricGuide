# HKUCurricGuide / Curriculum Compass · AILT9019 Group 42

A small HKU curriculum lookup app: choose a year, ask a question, inspect the answer
and supporting source notes. React/Vite frontend, FastAPI/SQLite backend, TF-IDF
retrieval and optional Qwen generation through the course Bailian API.

**Information only.** This app does not enrol students, approve declarations,
evaluate transcripts or decide graduation eligibility. Check official sources/SIS.

## What is loaded

The default collection contains **6 official-source entries and 23 curated factual
passages**: Economics major/minor for non-FBE students (2024-25 and 2025-26 intakes),
Statistics minor (indexed for the 2025 intake), ECON2210 teaching-year prerequisites,
and BEcon degree structure/suggested progression.

These are **AI-assisted factual notes, not verbatim handbook text**. Every source has
its URL, page/section, retrieval date, document checksum and scope. Team human review
is still required. The original PDFs are linked, not republished in the repository.
Intake/cohort rules and teaching-year course outlines are distinguished in the source notes.
A source marked “subject to approval” must be checked with the faculty.

The old synthetic fixtures remain in `backend/mock_data/` solely for regression tests.
They are not loaded into the new `curriculum.db`. Do not copy an old `demo.db` into it.
The curated collection and its initial reference answers are not live-model evidence.

## Start on Windows

1. Install Python (3.12 recommended/tested), Node.js LTS and Git. Ensure `py` and
   `node` work in a newly opened terminal.
2. Clone the repository. Double-click `start.bat` in its root.
3. Wait for installation, corpus import and two service windows. Keep them open.
4. Open http://localhost:3000/ask. No API key is required for exact preloaded examples.

macOS/Linux: `chmod +x start.sh && ./start.sh`. Ctrl-C stops both services.
The launchers default to backend 8001, frontend 3000. Change both matching port
settings if occupied. Windows launcher is provided but has not been executed on Windows
by the cloud validation run.

## Configure live Qwen (optional)

In `backend`, use your installed Python environment:

```bash
python scripts/configure_bailian.py
```

The helper asks for the key with hidden input and writes only `backend/.env`, ignored
by Git. Default model: `qwen3.8-flash`, explicitly listed in the course announcement.
Alternatively copy `.env.example` to `.env` and fill `APP_AI_KEY` manually.
Never put secrets in `frontend/`, screenshots or reports. Restart the backend after changes.

Open **Answer options** on Ask, turn off the preloaded preference and submit a question.
A successful request is labelled `live model`. `cached answer` means a reference was
used (including fallback); `rule` means refusal or service status. Source mode is not
an accuracy score. Service calls time out after 60 seconds without automatic retry;
Q&A generation is serialised within one backend process. Do not run concurrent batches
or multiple public workers against the shared course key.

The first course key batch expires on **19 November 2026**; the exact time is unspecified.
Finish live evidence before expiry. Cached examples remain usable after expiry.

## Manual setup

From the repository root (Windows Git Bash shown):

```bash
cd backend
py -3.12 -m venv .venv
source .venv/Scripts/activate
python -m pip install -r requirements.lock.txt
# If you have not configured .env:
export DATABASE_URL='sqlite+aiosqlite:///./curriculum.db'
python seed_curriculum.py
PORT=8001 python main.py
```

macOS/Linux: replace `py -3.12` with `python3.12` and activate `.venv/bin/activate`.
In another terminal:

```bash
cd frontend
pnpm install --frozen-lockfile
BACKEND_PORT=8001 pnpm run dev
```

The full backend dependency snapshot was generated on Python 3.12/Linux; Windows
platform-specific packages are excluded with markers, but Windows reproduction still
needs a team run. `requirements.txt` retains the direct dependency list.

## Tests and evidence

With the backend Python environment active, from the repository root:

```bash
python -m pytest -q -o asyncio_default_fixture_loop_scope=function tests
```

Tests use memory SQLite and mocked model calls; they do not spend API credits.
Frontend checks (in `frontend`):

```bash
pnpm exec tsc --noEmit -p tsconfig.app.json
pnpm run lint
pnpm run build
```

Record actual cached-first versus live-first comparisons, from `backend`:

```bash
python scripts/compare_answer_modes.py --output-dir ../evaluation
# Offline baseline only; explicitly not live evidence:
python scripts/compare_answer_modes.py --cached-only --output-dir ../evaluation
```

The loaded evaluation set has 18 cases. JSON/CSV retain answers, citations, year,
actual source mode, routing verdict and latency; fill the human-review fields separately.
Normal responses are `warn` pending fact/citation review. A routing pass does not prove
factual accuracy. Real run records and their limitations are described in
[the implementation notes](docs/OFFICIAL_CORPUS_AND_API.zh-CN.md).

## Updating the corpus

Edit/extend `backend/corpus/hku_focused.json`, keeping scope, official URL, year,
retrieval date and source checksum. Validate and import with `python seed_curriculum.py`.
The focused bundle is managed transactionally, uses real generated source IDs and
invalidates references/tests when updated. Re-importing the same bundle is a no-op.
It refuses to mix DEMO or unmanaged curator sources; use a separate database instead.

The current importer generates references/tests for the focused collection; adding
new programmes also needs corresponding reference and test definitions in
`services/corpus_import.py`. Registering a URL in the Corpus page alone does not import
its PDF text. The app does not automatically crawl the university.

## Limits and submission status

- The corpus is narrow; 2024-25 Statistics minor is not covered. Unknown ECON2011 is
  not silently converted to ECON2210. No automatic STAT/SDST equivalence is assumed.
- Combined-query retrieval reserves a passage per named loaded programme; completeness
  still requires manual review. Selected year conflicts and multi-year comparisons ask
  for clarification rather than merging years.
- Chinese programme aliases and a few refusal patterns are implemented, not a claim of
  full multilingual coverage. Very long conversations have no shared conversational memory.
- Before a public dynamic deployment, protect curator/write endpoints, rate-limit usage
  and configure production API hosting. The dev proxy is not production hosting.
- A public project webpage and separate presentation/demo links still need team publication.
  `docs/submission_links.txt` is a template, not a completed submission.
- The final report has not been written. Keep verified results and actual human contributions
  for the supplied course template. Pi Agent is optional in the Course Overview.

See [the rubric/readiness analysis](docs/FINAL_READINESS_REVIEW.zh-CN.md) for submission
requirements (its original demo audit describes the previous version, not the new collection).
