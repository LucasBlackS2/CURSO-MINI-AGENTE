"""
Aula 1 — 01_primeira_chamada.py
Primeira conversa com um LLM (modelo de linguagem) pela API da OpenAI.

O que acontece aqui:
  1. lemos a chave secreta do arquivo .env
  2. criamos um "cliente" que sabe falar com a OpenAI
  3. mandamos uma lista de mensagens (system + user)
  4. imprimimos a resposta e quantos tokens foram gastos

Rode de dentro da pasta do curso:
    python aulas/aula_01_conversando_com_llm/01_primeira_chamada.py
"""

import os
import sys
from pathlib import Path

from dotenv import load_dotenv   # lê o arquivo .env
from openai import OpenAI        # biblioteca oficial da OpenAI

# Garante acentos certos no terminal do Windows
try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# ------------------------------------------------------------
# 1. Carrega o .env da raiz do curso (2 pastas acima deste arquivo).
#    Depois disso, os valores ficam disponíveis em os.getenv(...).
# ------------------------------------------------------------
RAIZ = Path(__file__).resolve().parents[2]
load_dotenv(RAIZ / ".env")

chave = os.getenv("OPENAI_API_KEY")
modelo = os.getenv("OPENAI_MODEL", "gpt-4o-mini")  # valor padrão se não houver no .env

if not chave or chave == "sua-chave-aqui":
    print("Chave não encontrada. Crie o .env (passo 5) e coloque sua OPENAI_API_KEY.")
    sys.exit(1)

# ------------------------------------------------------------
# 2. Cria o cliente. Ele guarda a chave e faz as requisições HTTP.
# ------------------------------------------------------------
cliente = OpenAI(api_key=chave)

# ------------------------------------------------------------
# 3. Monta a conversa. Cada mensagem tem um papel (role):
#    - "system": instruções de comportamento (a "personalidade")
#    - "user":   o que o usuário pergunta
#    - "assistant": respostas anteriores do modelo (usaremos depois)
# ------------------------------------------------------------
mensagens = [
    {"role": "system", "content": "Você é um professor de programação simpático. "
                                  "Responda em português, em no máximo 3 frases."},
    {"role": "user", "content": "O que é um LLM, explicado para um iniciante?"},
]

print(f"Enviando pergunta para o modelo {modelo}...\n")

try:
    resposta = cliente.chat.completions.create(
        model=modelo,
        messages=mensagens,
        temperature=0.7,  # 0 = respostas mais previsíveis | 1+ = mais criativas
    )
except Exception as e:
    print(f"Erro ao chamar a API: {type(e).__name__}: {e}")
    print("Dica: rode  python scripts/verificar_ambiente.py  para achar o problema.")
    sys.exit(1)

# ------------------------------------------------------------
# 4. A resposta vem num objeto. O texto fica em choices[0].message.content
# ------------------------------------------------------------
texto = resposta.choices[0].message.content
print("Resposta do modelo:")
print("-" * 50)
print(texto)
print("-" * 50)

# Tokens = pedacinhos de texto. A OpenAI cobra por eles (veremos na Aula 2).
uso = resposta.usage
print(f"Tokens: pergunta={uso.prompt_tokens}  resposta={uso.completion_tokens}  "
      f"total={uso.total_tokens}")
