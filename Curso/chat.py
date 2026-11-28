"""
Chat com a IA no terminal.

Como usar (com o .venv ativado):
    python chat.py

Digite sua pergunta e aperte Enter.
Comandos: 'sair' para fechar, 'limpar' para começar uma conversa nova.
"""
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stdin.reconfigure(encoding="utf-8")
except Exception:
    pass

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
MODELO = os.getenv("MODELO", "openai/gpt-oss-120b")
cliente = OpenAI()

INSTRUCAO = {"role": "system", "content": "Você é um assistente prestativo. Responda em português, de forma clara."}
historico = [INSTRUCAO]

print(f"Chat com a IA ({MODELO}). Digite 'sair' para fechar ou 'limpar' para recomeçar.\n")

while True:
    try:
        pergunta = input("Você: ").strip()
    except (EOFError, KeyboardInterrupt):
        print()
        break

    if not pergunta:
        continue
    if pergunta.lower() in ("sair", "exit", "quit"):
        break
    if pergunta.lower() == "limpar":
        historico = [INSTRUCAO]
        print("(conversa apagada)\n")
        continue

    historico.append({"role": "user", "content": pergunta})
    try:
        resposta = cliente.chat.completions.create(model=MODELO, messages=historico)
        texto = (resposta.choices[0].message.content or "").strip()
    except Exception as e:
        historico.pop()
        print(f"[erro] {type(e).__name__}: {str(e)[:200]}\n")
        continue

    historico.append({"role": "assistant", "content": texto})
    print(f"\nIA: {texto}\n")

print("Até mais!")
