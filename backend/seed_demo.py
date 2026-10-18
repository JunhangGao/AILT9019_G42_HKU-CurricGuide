"""Create tables and load the bundled demo corpus into the local SQLite DB.

Run from the backend directory:
    DATABASE_URL=sqlite+aiosqlite:///./demo.db py seed_demo.py
"""

import asyncio
import importlib
import pkgutil

from core.database import Base, db_manager
import models
from services.mock_data import initialize_mock_data


def _import_models() -> None:
    for _, name, _ in pkgutil.iter_modules(models.__path__):
        importlib.import_module(f"models.{name}")


async def main() -> None:
    _import_models()
    await db_manager.ensure_connected()
    async with db_manager.engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await initialize_mock_data()
    await db_manager.close_db()
    print("Demo database ready.")


if __name__ == "__main__":
    asyncio.run(main())
