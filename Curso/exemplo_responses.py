"""
Exemplo 2 — Responses API (jeito mais simples: só um texto de entrada).
Adaptado do exemplo oficial do Groq para usar o .env do curso.

Rode (com o .venv ativado, dentro da pasta Curso):
    python exemplo_responses.py
"""
import os
import sys

from dotenv import load_dotenv
from openai import OpenAI

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

# Lê OPENAI_API_KEY e OPENAI_BASE_URL (servidor do Groq) do arquivo .env
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
cliente = OpenAI()

pergunta = "Explique em português, em 3 frases, a importância de modelos de linguagem rápidos."
print(f"Pergunta: {pergunta}\n")

resposta = cliente.responses.create(
    model="openai/gpt-oss-20b",  # modelo menor e mais rápido
    input=pergunta,
)
print("Resposta:", resposta.output_text)
