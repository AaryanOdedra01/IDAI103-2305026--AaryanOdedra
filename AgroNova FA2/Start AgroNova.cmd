@echo off
setlocal
cd /d "%~dp0"
set "RUN=.venv\Scripts\python.exe"
if exist "%RUN%" goto dependencies
echo Creating the AgroNova Python environment...
if exist "%LocalAppData%\Programs\Python\Python311\python.exe" (
  "%LocalAppData%\Programs\Python\Python311\python.exe" -m venv .venv
) else if exist "%LocalAppData%\Programs\Python\Python312\python.exe" (
  "%LocalAppData%\Programs\Python\Python312\python.exe" -m venv .venv
) else (
  py -3 -m venv .venv
  if errorlevel 1 python -m venv .venv
)
if not exist "%RUN%" goto failed
:dependencies
"%RUN%" -c "import streamlit;assert streamlit.__version__=='1.68.0'" >nul 2>&1
if not errorlevel 1 goto launch
echo Installing Streamlit. First run needs internet access.
"%RUN%" -m pip install -r requirements.txt
if errorlevel 1 goto failed
:launch
if /i "%~1"=="--check" (
  "%RUN%" -m unittest discover -s tests -q
  exit /b
)
echo Open http://127.0.0.1:8532 in your browser. Keep this window open.
"%RUN%" -m streamlit run app.py --server.port 8532 --server.address 127.0.0.1 --global.developmentMode false
if errorlevel 1 goto failed
exit /b 0
:failed
echo Check that the app is not already running on port 8532.
echo Check Python 3.11 or 3.12 and your internet connection. See DEPLOY.md.
if /i not "%~1"=="--check" pause
exit /b 1
