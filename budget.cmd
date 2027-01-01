@echo off
setlocal
pushd "%~dp0" || exit /b 1
set "PYTHONUTF8=1"
set "exe=python"
if exist "%USERPROFILE%\AppData\Local\Python\pythoncore-3.15-64\python.exe" set "exe=%USERPROFILE%\AppData\Local\Python\pythoncore-3.15-64\python.exe"
"%exe%" -m budget_app %*
set "result=%errorlevel%"
popd
exit /b %result%
