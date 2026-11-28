"""
Teste do ambiente do Mini Curso de Agente com IA.

Como rodar (com o .venv ativado):
    python teste_ambiente.py              -> teste rápido (Python, bibliotecas, chave, LLM, ferramentas)
    python teste_ambiente.py --completo   -> também testa embeddings + banco vetorial (baixa ~470 MB na 1ª vez)
"""
import os
import sys
import json
import time
import importlib
import warnings

# Esconde avisos do HuggingFace que não são erros (cache sem symlink no Windows, sem token)
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("HF_HUB_DISABLE_PROGRESS_BARS", "1")
os.environ.setdefault("TRANSFORMERS_VERBOSITY", "error")
warnings.filterwarnings("ignore")

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

OK, ERRO = "✓", "✗"
falhas = 0


def titulo(texto):
    print(f"\n=== {texto} ===")


def resultado(passou, texto, dica=""):
    global falhas
    if passou:
        print(f"  {OK} {texto}")
    else:
        falhas += 1
        print(f"  {ERRO} {texto}")
        if dica:
            print(f"      -> {dica}")


# ------------------------------------------------------------
titulo("1. Python e ambiente virtual")
v = sys.version_info
resultado(v >= (3, 10), f"Python {v.major}.{v.minor}.{v.micro}", "O curso precisa do Python 3.10 ou mais novo.")
no_venv = sys.prefix != sys.base_prefix
resultado(no_venv, "Rodando dentro do .venv" if no_venv else "Fora do .venv",
          r"Ative com: .venv\Scripts\Activate.ps1")

# ------------------------------------------------------------
titulo("2. Bibliotecas do curso")
bibliotecas = [
    ("openai", "Aulas 1-3, 5, 6, 8"),
    ("dotenv", "lê o .env"),
    ("tiktoken", "Aula 2"),
    ("torch", "Aulas 4-8"),
    ("sentence_transformers", "Aulas 4-8"),
    ("chromadb", "Aulas 4-8"),
    ("pandas", "Aulas 7-8"),
    ("sqlalchemy", "Aulas 7-8"),
    ("pypdf", "Aula 5"),
]
for nome, uso in bibliotecas:
    try:
        mod = importlib.import_module(nome)
        versao = getattr(mod, "__version__", "")
        resultado(True, f"{nome} {versao}  ({uso})")
    except Exception as e:
        resultado(False, f"{nome}  ({uso})", f"pip install -r requirements.txt   [{type(e).__name__}]")

# ------------------------------------------------------------
titulo("3. Arquivo .env")
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))
chave = os.getenv("OPENAI_API_KEY", "")
servidor = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1 (padrão)")
MODELO = os.getenv("MODELO", "openai/gpt-oss-120b")

chave_ok = bool(chave) and "sua-chave" not in chave
resultado(chave_ok, f"Chave encontrada: {chave[:4]}...{chave[-4:]} ({len(chave)} caracteres)" if chave_ok
          else "Chave não configurada", "Coloque OPENAI_API_KEY=... no arquivo .env")
print(f"    Servidor: {servidor}")
print(f"    Modelo:   {MODELO}")

# ------------------------------------------------------------
titulo("4. Conversa com o LLM")
from openai import OpenAI

cliente = OpenAI()
try:
    t0 = time.time()
    r = cliente.chat.completions.create(
        model=MODELO,
        messages=[
            {"role": "system", "content": "Responda em português, em uma frase curta."},
            {"role": "user", "content": "Diga oi para o professor do mini curso de agentes."},
        ],
    )
    resposta = (r.choices[0].message.content or "").strip()
    resultado(bool(resposta), f"Resposta em {time.time() - t0:.1f}s: {resposta}")
    if r.usage:
        print(f"    Tokens: {r.usage.prompt_tokens} de entrada + {r.usage.completion_tokens} de saída")
except Exception as e:
    resultado(False, f"Falha na chamada: {type(e).__name__}: {str(e)[:150]}",
              "Confira a chave, o OPENAI_BASE_URL e o nome do modelo no .env")

# ------------------------------------------------------------
titulo("5. Ferramentas (base do agente)")


def calcular(expressao: str) -> str:
    permitido = set("0123456789+-*/(). ")
    if not set(expressao) <= permitido:
        return "expressão inválida"
    return str(eval(expressao))


ferramentas = [{
    "type": "function",
    "function": {
        "name": "calcular",
        "description": "Calcula uma expressão matemática, por exemplo '12*7+3'.",
        "parameters": {
            "type": "object",
            "properties": {"expressao": {"type": "string"}},
            "required": ["expressao"],
        },
    },
}]
try:
    mensagens = [
        {"role": "system", "content": "Responda em português, em texto simples, sem LaTeX nem markdown."},
        {"role": "user", "content": "Quanto é 1234 vezes 56, mais 789? Use a ferramenta."},
    ]
    r = cliente.chat.completions.create(model=MODELO, messages=mensagens, tools=ferramentas)
    msg = r.choices[0].message
    if msg.tool_calls:
        chamada = msg.tool_calls[0]
        args = json.loads(chamada.function.arguments)
        saida = calcular(args["expressao"])
        resultado(True, f"O modelo chamou {chamada.function.name}({args['expressao']}) -> {saida}")
        mensagens.append(msg)
        mensagens.append({"role": "tool", "tool_call_id": chamada.id, "content": saida})
        r2 = cliente.chat.completions.create(model=MODELO, messages=mensagens, tools=ferramentas)
        final = (r2.choices[0].message.content or "").strip()
        so_digitos = "".join(c if c.isdigit() else " " for c in final.replace(".", "").replace(",", ""))
        so_digitos = "".join(so_digitos.split())
        resultado(str(1234 * 56 + 789) in so_digitos,
                  f"Resposta final: {final}")
    else:
        resultado(False, "O modelo não chamou a ferramenta", "Tente outro modelo no .env (MODELO=...)")
except Exception as e:
    resultado(False, f"Falha: {type(e).__name__}: {str(e)[:150]}")

# ------------------------------------------------------------
titulo("6. Contagem de tokens (tiktoken)")
try:
    import tiktoken

    enc = tiktoken.get_encoding("o200k_base")
    frase = "Agentes de IA usam ferramentas para resolver tarefas."
    resultado(True, f"'{frase}' = {len(enc.encode(frase))} tokens")
except Exception as e:
    resultado(False, f"Falha: {type(e).__name__}: {str(e)[:150]}")

# ------------------------------------------------------------
if "--completo" in sys.argv:
    titulo("7. Embeddings + banco vetorial (RAG)")
    try:
        from sentence_transformers import SentenceTransformer
        import chromadb

        print("    Carregando modelo de embeddings (na 1ª vez baixa ~470 MB)...")
        modelo_emb = SentenceTransformer("sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")
        textos = [
            "O horário de atendimento da biblioteca é das 8h às 18h.",
            "A matrícula deve ser renovada todo semestre pelo portal do aluno.",
            "O restaurante universitário serve almoço a partir das 11h.",
        ]
        banco = chromadb.Client().create_collection("teste")
        banco.add(ids=["1", "2", "3"], documents=textos, embeddings=modelo_emb.encode(textos).tolist())
        pergunta = "Que horas abre a biblioteca?"
        achado = banco.query(query_embeddings=modelo_emb.encode([pergunta]).tolist(), n_results=1)
        doc = achado["documents"][0][0]
        resultado(doc == textos[0], f"Pergunta: '{pergunta}' -> encontrou: '{doc}'")
    except Exception as e:
        resultado(False, f"Falha: {type(e).__name__}: {str(e)[:150]}")

# ------------------------------------------------------------
print()
if falhas == 0:
    print("Ambiente OK — pronto para começar!")
else:
    print(f"{falhas} problema(s) encontrado(s). Veja as linhas com {ERRO} acima.")
sys.exit(1 if falhas else 0)
