import json

def carregar_json(caminho_arquivo):
    """
    Carrega um arquivo JSON e retorna o conteúdo como um dicionário.

    :param caminho_arquivo: Caminho para o arquivo JSON.
    :return: Conteúdo do arquivo JSON como um dicionário.
    """
    assert isinstance(caminho_arquivo, str), "O caminho do arquivo deve ser uma string."
    try:
        with open(caminho_arquivo, 'r', encoding='utf-8') as arquivo:
                return json.load(arquivo)
    except FileNotFoundError:
        print(f"Erro: Arquivo '{caminho_arquivo}' não encontrado.")
        return {}