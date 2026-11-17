#!/usr/bin/env bash
#
# Curriculum Compass - local start for macOS and Linux.
# Windows users: double-click start.bat instead.
#
# Usage:
#   ./start.sh
#   BACKEND_PORT=8002 FRONTEND_PORT=3001 ./start.sh
#
# Press Ctrl-C to stop both services.

set -euo pipefail
set -m  # give each background service its own process group, so cleanup kills its children

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT_DIR"

BACKEND_PORT="${BACKEND_PORT:-8001}"
FRONTEND_PORT="${FRONTEND_PORT:-3000}"
DATABASE_URL="${DATABASE_URL:-sqlite+aiosqlite:///./curriculum.db}"
LOG_DIR="$ROOT_DIR/logs"

BACKEND_PID=""
FRONTEND_PID=""

info() { printf '\033[1;34m[INFO]\033[0m %s\n' "$*"; }
ok()   { printf '\033[1;32m[ OK ]\033[0m %s\n' "$*"; }
warn() { printf '\033[1;33m[WARN]\033[0m %s\n' "$*"; }
fail() { printf '\033[1;31m[FAIL]\033[0m %s\n' "$*" >&2; exit 1; }

# --- helpers ---------------------------------------------------------------

find_python() {
  local candidate
  if [ -n "${PYTHON:-}" ]; then
    candidate="$PYTHON"
    if ! command -v "$candidate" >/dev/null 2>&1; then
      fail "PYTHON=$candidate was not found. Install Python 3.10+ or unset PYTHON."
    fi
    command -v "$candidate" >/dev/null 2>&1 && "$candidate" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' \
      || fail "PYTHON=$candidate is not Python 3.10 or newer."
    command -v "$candidate"
    return 0
  fi

  # Prefer versions with the widest wheel support; fall back to any 3.10+ python3.
  for candidate in python3.12 python3.11 python3.13 python3.10 python3; do
    command -v "$candidate" >/dev/null 2>&1 || continue
    if "$candidate" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then
      command -v "$candidate"
      return 0
    fi
  done
  return 1
}

# Succeeds (exit 0) when 127.0.0.1:$1 is already taken.
port_is_in_use() {
  "$PYTHON_BIN" - "$1" <<'PY'
import socket
import sys

port = int(sys.argv[1])
sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
try:
    sock.bind(("127.0.0.1", port))
except OSError:
    sys.exit(0)  # in use
finally:
    sock.close()
sys.exit(1)
PY
}

# Succeeds once something accepts connections on 127.0.0.1:$1.
port_is_listening() {
  "$PYTHON_BIN" - "$1" <<'PY'
import socket
import sys

sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
sock.settimeout(0.3)
try:
    sock.connect(("127.0.0.1", int(sys.argv[1])))
except OSError:
    sys.exit(1)
finally:
    sock.close()
sys.exit(0)
PY
}

wait_for_port() {
  local port="$1" name="$2" pid="$3" limit="$4" i
  for ((i = 0; i < limit; i++)); do
    if port_is_listening "$port"; then
      return 0
    fi
    if ! kill -0 "$pid" 2>/dev/null; then
      warn "$name stopped before it was ready. Last lines from logs/$name.log:"
      tail -n 20 "$LOG_DIR/$name.log" 2>/dev/null >&2 || true
      return 1
    fi
    sleep 1
  done
  warn "$name did not become ready within ${limit}s. See logs/$name.log."
  return 1
}

open_browser() {
  local url="http://localhost:$FRONTEND_PORT"
  case "$(uname -s)" in
    Darwin)
      open "$url" >/dev/null 2>&1 || true
      ;;
    Linux)
      if command -v xdg-open >/dev/null 2>&1; then
        xdg-open "$url" >/dev/null 2>&1 || true
      fi
      ;;
  esac
}

cleanup() {
  trap - INT TERM EXIT
  printf '\n'
  info "Stopping services..."
  local pid
  for pid in "$FRONTEND_PID" "$BACKEND_PID"; do
    [ -n "$pid" ] || continue
    kill -TERM -- "-$pid" 2>/dev/null || kill -TERM "$pid" 2>/dev/null || true
  done
  wait 2>/dev/null || true
  ok "Stopped."
}

trap cleanup INT TERM EXIT

# --- checks ----------------------------------------------------------------

printf '\n=== Curriculum Compass - local start ===\n\n'

info "Checking Python (3.10 or newer)..."
PYTHON_BIN="$(find_python)" || fail "Python 3.10+ not found.
  macOS: install Python 3.12 from https://www.python.org/downloads/ or run: brew install python@3.12
  Linux: install python3 with your package manager (e.g. sudo apt install python3 python3-venv)"
ok "Python: $PYTHON_BIN ($("$PYTHON_BIN" --version 2>&1))"

info "Checking Node.js..."
command -v node >/dev/null 2>&1 || fail "Node.js not found. Install the LTS version from https://nodejs.org and re-run."
ok "Node: $(node --version)"

if ! command -v pnpm >/dev/null 2>&1; then
  command -v npm >/dev/null 2>&1 || fail "npm not found. Reinstall Node.js from https://nodejs.org."
  info "Installing pnpm..."
  npm install -g pnpm || fail "Failed to install pnpm."
  command -v pnpm >/dev/null 2>&1 || fail "pnpm was installed but is not on PATH. Open a new terminal and re-run."
fi
ok "pnpm: $(pnpm --version)"

for entry in "$BACKEND_PORT:backend" "$FRONTEND_PORT:frontend"; do
  port="${entry%%:*}"
  name="${entry##*:}"
  if port_is_in_use "$port"; then
    fail "Port $port ($name) is already in use.
  Stop what is using it, or choose another port:
    BACKEND_PORT=8002 FRONTEND_PORT=3001 ./start.sh"
  fi
done

info "Backend port $BACKEND_PORT, frontend port $FRONTEND_PORT."
printf '\n'

# --- backend setup ---------------------------------------------------------

info "[1/4] Setting up backend..."
VENV_PY="$ROOT_DIR/backend/.venv/bin/python"

if [ ! -x "$VENV_PY" ]; then
  info "Creating virtual environment..."
  "$PYTHON_BIN" -m venv "$ROOT_DIR/backend/.venv" || fail "Failed to create the virtual environment."
elif ! "$VENV_PY" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 10) else 1)' 2>/dev/null; then
  fail "backend/.venv was created with Python older than 3.10.
  Remove it and re-run: rm -rf backend/.venv"
fi

info "Installing backend dependencies (this can take a minute)..."
# Prefer the reviewed pinned snapshot so macOS/Linux install the same versions as
# start.bat. If the snapshot cannot be installed on this platform, fall back to the
# unpinned requirements.txt instead of stopping the launcher.
REQUIREMENTS_FILE="$ROOT_DIR/backend/requirements.lock.txt"
[ -f "$REQUIREMENTS_FILE" ] || REQUIREMENTS_FILE="$ROOT_DIR/backend/requirements.txt"
if ! "$VENV_PY" -m pip install -q --disable-pip-version-check -r "$REQUIREMENTS_FILE"; then
  if [ "$REQUIREMENTS_FILE" = "$ROOT_DIR/backend/requirements.lock.txt" ]; then
    warn "Pinned dependencies failed to install; retrying with requirements.txt."
    "$VENV_PY" -m pip install -q --disable-pip-version-check -r "$ROOT_DIR/backend/requirements.txt" \
      || fail "Failed to install backend dependencies."
  else
    fail "Failed to install backend dependencies."
  fi
fi

[ -f "$ROOT_DIR/backend/seed_curriculum.py" ] || fail "seed_curriculum.py is missing from the backend folder."

info "Loading official-source factual corpus..."
(
  cd "$ROOT_DIR/backend"
  DATABASE_URL="$DATABASE_URL" "$VENV_PY" seed_curriculum.py
) || fail "Failed to load the curriculum database."
ok "Backend ready."

# --- frontend setup --------------------------------------------------------

info "[2/4] Setting up frontend..."
if [ ! -d "$ROOT_DIR/frontend/node_modules" ]; then
  info "Installing frontend dependencies (this can take a minute)..."
  (cd "$ROOT_DIR/frontend" && pnpm install) || fail "Failed to install frontend dependencies."
fi
ok "Frontend ready."

# --- launch ----------------------------------------------------------------

mkdir -p "$LOG_DIR"

info "[3/4] Starting backend..."
(
  cd "$ROOT_DIR/backend"
  exec env DATABASE_URL="$DATABASE_URL" PORT="$BACKEND_PORT" "$VENV_PY" main.py
) >"$LOG_DIR/backend.log" 2>&1 &
BACKEND_PID=$!

info "Starting frontend..."
(
  cd "$ROOT_DIR/frontend"
  exec env BACKEND_PORT="$BACKEND_PORT" VITE_PORT="$FRONTEND_PORT" pnpm run dev
) >"$LOG_DIR/frontend.log" 2>&1 &
FRONTEND_PID=$!

info "[4/4] Waiting for the services to be ready..."
wait_for_port "$BACKEND_PORT" "backend" "$BACKEND_PID" 60 \
  || fail "Backend failed to start. See logs/backend.log."
ok "Backend is up: http://localhost:$BACKEND_PORT"

wait_for_port "$FRONTEND_PORT" "frontend" "$FRONTEND_PID" 120 \
  || fail "Frontend failed to start. See logs/frontend.log."
ok "Frontend is up: http://localhost:$FRONTEND_PORT"

open_browser

printf '\n'
ok "Done."
printf '  Frontend: http://localhost:%s\n' "$FRONTEND_PORT"
printf '  Backend:  http://localhost:%s\n' "$BACKEND_PORT"
printf '  Logs:     logs/backend.log, logs/frontend.log\n'
printf '\nPress Ctrl-C to stop both services.\n\n'

wait
