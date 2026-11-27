@echo off
cd /d "%~dp0"
echo Instalando... (pode demorar alguns minutos)
call setup.bat > instalacao_log.txt 2>&1
echo ===== VERIFICACAO ===== >> instalacao_log.txt
.venv\Scripts\python.exe scripts\verificar_ambiente.py --sem-api >> instalacao_log.txt 2>&1
echo FIM >> instalacao_log.txt
type instalacao_log.txt
pause
