# 🍎 macOS verification record (Apple Silicon)

**Date:** 17 November 2026
**Repository branch:** `develop`
**Purpose:** check whether the Windows-developed v2.0 project runs on macOS, and record any portability fix.

## Machine and toolchain

| Item | Value |
|---|---|
| Hardware | Apple Silicon (`arm64`) |
| macOS | 26.6.2 (build 25G83) |
| Shell used by the launcher | `/bin/bash` 3.2.57 (the macOS stock bash) |
| Python | 3.12.15 (Homebrew `python3.12`), venv at `backend/.venv` |
| Node.js | v26.8.2 (Homebrew) |
| pnpm | 12.14.0 |
| Database | SQLite via `aiosqlite` (`backend/curriculum.db`) |

The default `python3` on this machine is 3.9.13, which is older than 3.10. `start.sh` correctly skips it and selects `python3.12`.

## Result summary

**The application runs on macOS without changes to the application code.** No Windows-only API, path separator, encoding or shell construct was found in `backend/` or `frontend/`; the only platform-specific code path is the `uvloop` marker in `backend/requirements.lock.txt`, which already excludes Windows.

Two changes were made for macOS, neither of which touches `start.bat` or any Windows code path:

1. `start.sh` now installs the reviewed pinned snapshot `backend/requirements.lock.txt` (the same file `start.bat` uses) and falls back to `requirements.txt` if the snapshot cannot be installed. Before this, macOS resolved unpinned packages while Windows used the pinned set.
2. The README no longer states that macOS is untested; it links to this record.

## Checks performed

| # | Check | Command / request | Result |
|---|---|---|---|
| 1 | Bash syntax | `bash -n start.sh` | OK |
| 2 | One-click launcher | `bash start.sh` | Python, Node and pnpm detected; venv reused; corpus seeded; backend and frontend reported ready; URL printed |
| 2b | First run with no backend venv | moved `backend/.venv` aside, then `bash start.sh` | created the venv, installed the pinned set, seeded the corpus, reported both services ready; 74 tests pass on that venv |
| 3 | Backend HTTP | `curl -o /dev/null -w '%{http_code}' http://localhost:8001/docs` | `200` |
| 4 | Frontend HTTP | `curl -o /dev/null -w '%{http_code}' http://localhost:3000/` | `200` |
| 5 | Dev proxy | `curl http://localhost:3000/api/v1/curriculum/coverage` | `200` through the Vite proxy |
| 6 | Coverage data | `GET /api/v1/curriculum/coverage` | 6 sources, 23 passages, years `2024-25` and `2025-26` |
| 7 | Cached answer path | `POST /api/v1/curriculum/ask` with `What are the requirements for a Statistics minor?` | `cached answer`, 48 credits, citations returned |
| 8 | No-key fallback | Same endpoint with `Statistics minor requirements` | Graceful `live model unavailable` status, no traceback |
| 9 | PDF extraction | `POST /api/v1/curriculum/corpus/preview` (base64 PDF, PyMuPDF on arm64) | Passages extracted, `file_sha256` and `page_count` returned |
| 10 | Corpus import | `POST /api/v1/curriculum/corpus/import` | `source_id 7`, 1 passage written to SQLite |
| 11 | Corpus delete | `DELETE /api/v1/curriculum/corpus/sources/7?expected_revision=…` | Deleted; detail then `404` |
| 12 | In-app test runner | `POST /api/v1/curriculum/run-tests` (cases 1–2) | `total 2`, both `warn cached` |
| 13 | Backend test suite | `./backend/.venv/bin/python -m pytest -q -o asyncio_default_fixture_loop_scope=function tests` | **74 passed** |
| 14 | Pinned dependency set | Fresh venv from `requirements.lock.txt`, then the same test command | Installed on arm64 and **74 passed** |
| 15 | Frontend typecheck | `pnpm exec tsc --noEmit -p tsconfig.app.json` | No errors |
| 16 | Frontend lint | `pnpm run lint` | No errors |
| 17 | Frontend build | `pnpm run build` | Built, 2 pages prerendered |
| 18 | Shutdown | `Ctrl-C` (`SIGINT`) on `start.sh` | Both services stopped, ports 3000/8001 released, no orphan processes |

The temporary source imported in checks 10–11 was deleted afterwards; the SQLite database was left with the 6 bundled sources only.

## Platform wheels verified on arm64

`pip install --dry-run` and a real install of `requirements.lock.txt` resolved macOS arm64/universal2 wheels for every native pin, including:

- `uvloop 0.23.0` — `cp312-macosx_10_13_universal2`
- `watchfiles 1.3.0` — `cp310-abi3-macosx_11_0_arm64`
- `websockets 17.4` — `cp312-macosx_11_0_arm64`
- `onnxruntime 1.32.0`, `pymupdf 2.1`, `pymupdf4llm 2.1`, `asyncpg 0.32.0`, `cryptography 50.0.2`

## Harmless warnings seen

| Warning | Meaning |
|---|---|
| `[W:onnxruntime:Default, telemetry_1ds.cc] Failed to persist telemetry device ID` | PyMuPDF's layout model could not write a telemetry ID; PDF extraction still works |
| `The directory '…/Library/Caches/pip' … is not writable` | pip cache disabled on this machine; installation still succeeds |
| `fitz` deprecation warning and `swigvarlink` deprecation notes | Upstream PyMuPDF library notices; not project errors |

## Not verified

- Intel Macs (`x86_64`) — the wheel set is expected to install but was not run on Intel hardware.
- Live Bailian API answers — no course key was configured during this check; only the cached/fallback paths were exercised.
- Scanned or encrypted PDFs (OCR is out of scope for the project).
- Automated browser end-to-end clicking — no Playwright browser binaries were installed; the UI was verified through the dev server, build and API calls.

## Note on `start_app_v2.sh`

`start_app_v2.sh` is an older, unreferenced helper script. It uses GNU-only `grep -oP`, which macOS's BSD `grep` does not provide. It is not used by `start.sh`, `start.bat` or the README workflow; use `start.sh` on macOS.

## 中文摘要

- 在 Apple Silicon Mac（macOS 26.6.2、Python 3.12.15、Node 26、pnpm 12、系统 bash 3.2）上，**应用代码无需修改即可运行**。
- 已验证：`start.sh` 一键启动、前后端与代理、缓存问答、PDF 预览、语料导入/删除、站内测试运行器、74 个后端测试、前端类型检查/lint/构建、Ctrl-C 正常退出且无残留进程。
- 为 macOS 做的适配：`start.sh` 改用与 Windows 相同的固定依赖快照 `requirements.lock.txt`（安装失败时回退到 `requirements.txt`）；README 去掉“macOS 未经实机测试”的表述并链接到本文件。`start.bat` 与 Windows 相关代码未改动。
- 尚未验证：Intel Mac、真实 API Key 的 live 回答、扫描版/加密 PDF、浏览器自动化点击。
