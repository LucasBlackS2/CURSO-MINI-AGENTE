"""
Exemplo 1 — resposta em streaming (aparece aos poucos) com o Groq.
Adaptado do exemplo oficial do Groq para usar a biblioteca openai e o .env do curso.

Rode (com o .venv ativado, dentro da pasta Curso):
    python exemplo_groq.py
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
MODELO = os.getenv("MODELO", "openai/gpt-oss-120b")
cliente = OpenAI()

pergunta = "Explique o que é um agente de IA em 3 frases."
print(f"Pergunta: {pergunta}\n")
print("Resposta: ", end="")

resposta = cliente.chat.completions.create(
    model=MODELO,
    messages=[{"role": "user", "content": pergunta}],
    temperature=1,
    max_completion_tokens=2048,
    top_p=1,
    reasoning_effort="medium",
    stream=True,  # recebe a resposta em pedaços
)

for pedaco in resposta:
    if pedaco.choices:
        print(pedaco.choices[0].delta.content or "", end="", flush=True)
print()
