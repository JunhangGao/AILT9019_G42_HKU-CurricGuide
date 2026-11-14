"""Create/import the managed factual corpus, keeping the old demo DB separate."""
import asyncio
import argparse
from pathlib import Path

from core.database import Base, db_manager
from seed_demo import _import_models
from services.corpus_import import CorpusBundle, import_bundle


async def main(path):
    bundle = CorpusBundle.model_validate_json(path.read_text(encoding='utf-8'))
    _import_models()
    await db_manager.ensure_connected()
    try:
        async with db_manager.engine.begin() as connection:
            await connection.run_sync(Base.metadata.create_all)
        async with db_manager.async_session_maker() as db:
            async with db.begin():
                result = await import_bundle(db, bundle)
        print('Official-source factual corpus ready:', result)
    finally:
        await db_manager.close_db()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--bundle', type=Path, default=Path(__file__).parent / 'corpus/hku_focused.json')
    asyncio.run(main(parser.parse_args().bundle))
