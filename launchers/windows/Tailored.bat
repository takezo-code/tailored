@echo off
chcp 65001 >nul
cd /d "%~dp0..\.."
title Tailored

where uv >nul 2>nul
if errorlevel 1 (
    echo Instalando o uv, que traz o Python do Tailored...
    powershell -ExecutionPolicy ByPass -NoProfile -Command "irm https://astral.sh/uv/install.ps1 | iex"
    set "PATH=%USERPROFILE%\.local\bin;%PATH%"
)

echo Abrindo o Tailored. Na primeira vez, a instalação pode levar alguns minutos.
uv run --no-dev tailored-app
pause
