"""
verificar_ambiente.py — Passo 6 do PRIMEIROS_PASSOS.

Confere, um item por vez, se o computador está pronto para o curso:
  1. versão do Python (3.10+)
  2. se o ambiente virtual (.venv) está ativado
  3. se cada biblioteca do requirements.txt está instalada
  4. se o arquivo .env existe e tem uma chave preenchida
  5. (opcional) se a chave funciona de verdade na OpenAI

Rode de dentro da pasta do curso:
    python scripts/verificar_ambiente.py            (Linux)
    python scripts\\verificar_ambiente.py           (Windows)

Use --sem-api para pular o teste online da chave.
"""

import importlib
import os
import sys
from pathlib import Path

# No Windows o terminal às vezes não mostra ✓ e ✗; isso força UTF-8.
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# Pasta raiz do curso = pasta acima de /scripts (funciona de qualquer lugar)
RAIZ = Path(__file__).resolve().parent.parent

OK = "✓"
ERRO = "✗"
problemas = 0  # conta quantos itens falharam


def ok(msg):
    print(f"  {OK} {msg}")


def falha(msg, dica):
    """Mostra o erro e o que fazer para resolver."""
    global problemas
    problemas += 1
    print(f"  {ERRO} {msg}")
    print(f"      -> {dica}")


# ------------------------------------------------------------
# 1. Versão do Python
# ------------------------------------------------------------
print("\n[1] Python")
v = sys.version_info
if v >= (3, 10):
    ok(f"Python {v.major}.{v.minor}.{v.micro}")
else:
    falha(f"Python {v.major}.{v.minor} é antigo demais",
          "Instale o Python 3.10 ou mais novo em python.org")

# ------------------------------------------------------------
# 2. Ambiente virtual ativado?
#    Dentro de um venv, sys.prefix aponta para a .venv e é
#    diferente de sys.base_prefix (o Python "de fábrica").
# ------------------------------------------------------------
print("\n[2] Ambiente virtual")
if sys.prefix != sys.base_prefix:
    ok(f"ativado ({sys.prefix})")
else:
    falha("o ambiente virtual NÃO está ativado",
          "Linux: source .venv/bin/activate | Windows: .venv\\Scripts\\Activate.ps1")

# ------------------------------------------------------------
# 3. Bibliotecas
#    Nome no pip  ->  nome usado no "import" (nem sempre é igual)
# ------------------------------------------------------------
print("\n[3] Bibliotecas")
BIBLIOTECAS = {
    "openai": "openai",
    "python-dotenv": "dotenv",
    "tiktoken": "tiktoken",
    "torch": "torch",
    "sentence-transformers": "sentence_transformers",
    "chromadb": "chromadb",
    "pandas": "pandas",
    "sqlalchemy": "sqlalchemy",
    "pypdf": "pypdf",
}
faltando = []
for nome_pip, nome_import in BIBLIOTECAS.items():
    try:
        modulo = importlib.import_module(nome_import)
        versao = getattr(modulo, "__version__", "?")
        ok(f"{nome_pip} {versao}")
    except Exception:  # ImportError ou erro interno da biblioteca
        faltando.append(nome_pip)
        falha(f"{nome_pip} não encontrado", "veja a dica no final")

if faltando:
    print("\n      Para instalar o que falta (com o .venv ativado):")
    if "torch" in faltando:
        print("        pip install torch --index-url https://download.pytorch.org/whl/cpu")
    print("        pip install -r requirements.txt")

# ------------------------------------------------------------
# 4. Arquivo .env e chave
# ------------------------------------------------------------
print("\n[4] Arquivo .env")
arquivo_env = RAIZ / ".env"
chave = None
if not arquivo_env.exists():
    falha(".env não existe",
          "Linux: cp .env.example .env | Windows: copy .env.example .env")
else:
    ok(".env encontrado")
    try:
        from dotenv import load_dotenv
        load_dotenv(arquivo_env)
    except ImportError:
        pass  # já avisado no item 3
    chave = (os.getenv("OPENAI_API_KEY") or "").strip()
    if not chave or chave == "sua-chave-aqui":
        falha("OPENAI_API_KEY não foi preenchida",
              "Abra o .env e troque 'sua-chave-aqui' pela chave do professor")
        chave = None
    elif not chave.startswith("sk-"):
        falha("a chave não parece válida (deveria começar com 'sk-')",
              "Confira se copiou a chave inteira, sem aspas nem espaços")
        chave = None
    else:
        ok(f"OPENAI_API_KEY preenchida ({chave[:6]}...{chave[-4:]})")

# ------------------------------------------------------------
# 5. Teste real da chave (lista os modelos: não gasta créditos)
# ------------------------------------------------------------
print("\n[5] Conexão com a OpenAI")
if "--sem-api" in sys.argv:
    print("  - pulado (--sem-api)")
elif chave is None or "openai" in faltando:
    print("  - pulado (corrija os itens acima primeiro)")
else:
    try:
        from openai import OpenAI
        OpenAI(api_key=chave).models.list()
        ok("a chave funciona")
    except Exception as e:
        nome = type(e).__name__
        if "Authentication" in nome:
            falha("a OpenAI recusou a chave (AuthenticationError)",
                  "A chave no .env está errada ou tem espaços sobrando")
        else:
            falha(f"não foi possível conectar ({nome})",
                  "Verifique a internet do laboratório e tente de novo")

# ------------------------------------------------------------
# Resultado final
# ------------------------------------------------------------
print("\n" + "=" * 50)
if problemas == 0:
    print("Ambiente OK — pronto para começar!")
else:
    print(f"{problemas} problema(s) encontrado(s). Corrija os itens com {ERRO} e rode de novo.")
print("=" * 50)

sys.exit(0 if problemas == 0 else 1)
