#!/usr/bin/env bash
# ============================================================
# setup.sh — faz os passos 2 a 4 do PRIMEIROS_PASSOS de uma vez (Linux)
# Uso (de dentro da pasta do curso):   bash setup.sh
# ============================================================
set -e   # para o script no primeiro erro

echo "==> Passo 2: criando o ambiente virtual (.venv)..."
if [ ! -d ".venv" ]; then
    python3 -m venv .venv
else
    echo "    .venv já existe, pulando."
fi

echo "==> Passo 3: ativando o ambiente..."
# shellcheck disable=SC1091
source .venv/bin/activate

echo "==> Passo 4: instalando as bibliotecas..."
python -m pip install --upgrade pip
pip install torch --index-url https://download.pytorch.org/whl/cpu   # PyTorch só CPU (bem menor)
pip install -r requirements.txt

# Passo 5 de brinde: cria o .env se ainda não existir
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "==> .env criado. Abra e troque 'sua-chave-aqui' pela sua chave."
fi

echo
echo "Pronto! Agora rode:"
echo "  source .venv/bin/activate"
echo "  python scripts/verificar_ambiente.py"
