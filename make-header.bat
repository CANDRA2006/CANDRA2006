@echo off
rem Klik dua kali: ubah Mikasa.gif (folder ini) jadi assets/header.gif untuk README.
rem Opsi tambahan boleh ditulis di terminal, mis.:  make-header.bat --preview   atau   make-header.bat --focus-y 0.3
setlocal
cd /d "%~dp0"
set PY=python
where py >nul 2>nul && set PY=py
%PY% -c "import PIL" >nul 2>nul || %PY% -m pip install pillow
%PY% scripts\make_header.py %*
echo.
pause
