@echo off
setlocal EnableExtensions
cd /d "%~dp0"

echo.
echo === Curriculum Compass - local start ===
echo.

REM --- checks ---
where py >nul 2>&1
if errorlevel 1 (
  echo [ERROR] Python launcher "py" not found.
  echo Install Python 3 from https://www.python.org/downloads/
  echo and tick "Add python.exe to PATH", then re-run this file.
  pause
  exit /b 1
)

where node >nul 2>&1
if errorlevel 1 (
  echo [ERROR] Node.js not found.
  echo Install the LTS version from https://nodejs.org and re-run this file.
  pause
  exit /b 1
)

where pnpm >nul 2>&1
if errorlevel 1 (
  echo Installing pnpm...
  call npm install -g pnpm
  if errorlevel 1 (
    echo [ERROR] Failed to install pnpm.
    pause
    exit /b 1
  )
)

REM --- ports (change if these are taken) ---
set BACKEND_PORT=8001
set FRONTEND_PORT=3000
set DATABASE_URL=sqlite+aiosqlite:///./curriculum.db

echo Using backend port %BACKEND_PORT% and frontend port %FRONTEND_PORT%.
echo.

REM --- backend setup ---
echo [1/4] Setting up backend...
cd /d "%~dp0backend"
if not exist ".venv\Scripts\python.exe" (
  echo Creating virtual environment...
  py -m venv .venv
  if errorlevel 1 (
    echo [ERROR] Failed to create virtual environment.
    pause
    exit /b 1
  )
)

call .venv\Scripts\activate.bat
py -m pip install -q -r requirements.lock.txt
if errorlevel 1 (
  echo [ERROR] Failed to install backend dependencies.
  pause
  exit /b 1
)

if not exist "seed_curriculum.py" (
  echo [ERROR] seed_curriculum.py is missing from the backend folder.
  echo Copy the provided seed_curriculum.py into backend\ and re-run.
  pause
  exit /b 1
)

echo Loading official-source factual corpus...
py seed_curriculum.py
if errorlevel 1 (
  echo [ERROR] Failed to load the curriculum database.
  pause
  exit /b 1
)

REM --- frontend setup ---
echo.
echo [2/4] Setting up frontend...
cd /d "%~dp0frontend"
if not exist "node_modules" (
  echo Installing frontend dependencies. This can take a minute...
  call pnpm install
  if errorlevel 1 (
    echo [ERROR] Failed to install frontend dependencies.
    pause
    exit /b 1
  )
)

REM --- launch ---
echo.
echo [3/4] Starting backend and frontend...
cd /d "%~dp0backend"
start "Curriculum Compass Backend" cmd /k "cd /d "%~dp0backend" && call .venv\Scripts\activate.bat && set DATABASE_URL=%DATABASE_URL% && set PORT=%BACKEND_PORT% && py main.py"

cd /d "%~dp0frontend"
start "Curriculum Compass Frontend" cmd /k "cd /d "%~dp0frontend" && set BACKEND_PORT=%BACKEND_PORT% && set VITE_PORT=%FRONTEND_PORT% && pnpm run dev"

echo.
echo [4/4] Waiting for the frontend, then opening the browser...
timeout /t 8 /nobreak >nul
start "" "http://localhost:%FRONTEND_PORT%"

echo.
echo Done.
echo - Frontend: http://localhost:%FRONTEND_PORT%
echo - Backend:  http://localhost:%BACKEND_PORT%
echo.
echo Leave the two new windows open while you use the app.
echo Close them when you are finished.
echo.
pause
endlocal
