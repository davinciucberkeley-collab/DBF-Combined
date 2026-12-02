@echo off
rem Double-click to open the concept A (quad tailsitter) Explorer (3-D model, decision, team, subsystems, simulations, status, docs).
rem It starts a small local web server for redesign\site and opens your browser. Close this window to stop it.
rem 2026-12-01: uses the first free port from 8765 (a leftover server on 8765 used to catch the browser and show 404s),
rem and opens the browser only after the server answers.
setlocal
cd /d "%~dp0redesign\site"

set PY=
where python >nul 2>nul && set PY=python
if not defined PY where py >nul 2>nul && set PY=py
if not defined PY goto nopython

set PORT=
for /f %%p in ('%PY% -c "import socket;exec('for p in range(8765,8786):\n s=socket.socket()\n try:\n  s.bind((\'127.0.0.1\',p));s.close();print(p);break\n except OSError:\n  s.close()')"') do set PORT=%%p
if not defined PORT goto noport

echo Opening the concept A (quad tailsitter) Explorer at http://localhost:%PORT%/
echo Keep this window open while you use it. Close it to stop.
start "" /b %PY% -c "import time,urllib.request,webbrowser;exec('for i in range(40):\n try:\n  urllib.request.urlopen(\'http://127.0.0.1:%PORT%/index.html\',timeout=1);break\n except Exception:\n  time.sleep(0.25)');webbrowser.open('http://localhost:%PORT%/index.html#aircraft')"
%PY% -m http.server %PORT% --bind 127.0.0.1
goto :eof

:noport
echo No free port between 8765 and 8785. Close other local web servers and run this again.
pause
goto :eof

:nopython
echo Python was not found. Install it from https://www.python.org/downloads/ and run this again.
pause
