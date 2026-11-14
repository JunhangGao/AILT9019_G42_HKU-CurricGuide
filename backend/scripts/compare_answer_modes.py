"""Record cached-first versus live-first runs; do not infer factual accuracy.

From backend, with DATABASE_URL set:
    python scripts/compare_answer_modes.py --output-dir ../evaluation
    python scripts/compare_answer_modes.py --cached-only --output-dir ../evaluation
"""
import argparse
import asyncio
import csv
import json
import os
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

from dotenv import load_dotenv

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
load_dotenv()

from core.database import db_manager
from core.config import settings
from models.test_cases import Test_cases
from services.curriculum_qa import ANSWER_MODEL, answer_question, judge_case
from sqlalchemy import select


async def record(args):
    if not args.cached_only and not all(os.getenv(key) for key in ('APP_AI_BASE_URL', 'APP_AI_KEY')):
        raise SystemExit('Live comparison requires APP_AI_BASE_URL and APP_AI_KEY. Set these server-side, or use --cached-only. No live evidence was recorded.')
    if not args.cached_only and 'maas.aliyuncs.com' in settings.app_ai_base_url and not settings.curriculum_answer_model.strip():
        raise SystemExit('Set CURRICULUM_ANSWER_MODEL to the allowed model name from Ed before running Bailian comparisons.')
    if not os.getenv('DATABASE_URL'):
        raise SystemExit('Set DATABASE_URL to the seeded curriculum database first.')
    rows = []
    await db_manager.ensure_connected()
    try:
        async with db_manager.async_session_maker() as db:
            cases = list((await db.scalars(select(Test_cases).order_by(Test_cases.case_no))).all())
            if not cases:
                raise SystemExit('No test cases loaded. Seed the database first.')
            for case in cases:
                for mode in (['cached_first'] if args.cached_only else ['cached_first', 'live_first']):
                    started = time.perf_counter()
                    outcome = await answer_question(db, case.question, prefer_cached=mode == 'cached_first')
                    verdict, note = judge_case(outcome['intent'], outcome['source_mode'], outcome['coverage'], case.case_type)
                    rows.append({
                        'case_no': case.case_no, 'question': case.question, 'case_type': case.case_type,
                        'expected': case.expected, 'pass_criteria': case.pass_criteria,
                        'requested_mode': mode, 'actual_source_mode': outcome['source_mode'],
                        'latency_ms': round((time.perf_counter() - started) * 1000),
                        'routing_verdict': verdict, 'routing_note': note, 'outcome': outcome,
                        'manual_factual_accuracy': '', 'manual_citation_support': '',
                        'reviewer': '', 'review_notes': '',
                    })
                    print(f"Case {case.case_no}: {mode} -> {outcome['source_mode']} ({verdict})")
    finally:
        await db_manager.close_db()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')
    report = {'recorded_at_utc': stamp, 'configured_model': ANSWER_MODEL,
              'live_requested': not args.cached_only,
              'note': 'Routing checks are not factual accuracy. Review answers and citations manually. Live-first may fall back to cached; inspect actual_source_mode.',
              'rows': rows}
    target = args.output_dir / f'answer-modes-{stamp}'
    target.with_suffix('.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    with target.with_suffix('.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({**row, 'outcome': json.dumps(row['outcome'], ensure_ascii=False)})
    print(f'Recorded evidence: {target}.json and .csv')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--cached-only', action='store_true', help='Record baseline only; does not claim to test live generation.')
    parser.add_argument('--output-dir', type=Path, default=Path('../evaluation'))
    asyncio.run(record(parser.parse_args()))
