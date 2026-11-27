@echo off
REM ============================================================
REM setup.bat — versao Windows do setup.sh (passos 2 a 5)
REM Uso (no Prompt de Comando, dentro da pasta do curso):  setup.bat
REM ============================================================

echo ==^> Passo 2: criando o ambiente virtual (.venv)...
if not exist .venv (
    python -m venv .venv || goto erro
) else (
    echo     .venv ja existe, pulando.
)

echo ==^> Passo 3: ativando o ambiente...
call .venv\Scripts\activate.bat || goto erro

echo ==^> Passo 4: instalando as bibliotecas...
python -m pip install --upgrade pip || goto erro
pip install torch --index-url https://download.pytorch.org/whl/cpu || goto erro
pip install -r requirements.txt || goto erro

if not exist .env (
    copy .env.example .env >nul
    echo ==^> .env criado. Abra e troque sua-chave-aqui pela sua chave.
)

echo.
echo Pronto! Agora rode:  python scripts\verificar_ambiente.py
goto fim

:erro
echo.
echo Algo deu errado. Leia a mensagem acima e rode setup.bat de novo.

:fim
