import json


def carregar_json(caminho: str):
    try:
        with open(caminho, "r", encoding="utf-8-sig") as f:
            conteudo = f.read()
    except OSError as e:
        print(f"[ERRO IO] Não foi possível abrir '{caminho}': {e}")
        raise

    if not conteudo.strip():
        print(f"[AVISO] Arquivo vazio em '{caminho}', retornando dicionário vazio.")
        return {}

    try:
        return json.loads(conteudo)
    except json.JSONDecodeError as e:
        print(f"[ERRO JSON] Falha ao ler '{caminho}': {e}")
        raise