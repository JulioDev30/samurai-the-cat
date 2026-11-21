from enum import Enum
import glob
import os
import pytmx

class TipoSala(Enum):
    INICIO = 1
    COMBATE = 2
    TESOURO = 3
    LOJA = 4
    SAIDA = 5
    COMBATE_FINAL = 6

fase = 0

def _descobrir_arquivos_tipo(tipo_sala, fase_atual):
    base_dir = "./assets/maps"
    prefixos = {
        TipoSala.INICIO: f"sala_inicio_fase{fase_atual}",
        TipoSala.COMBATE: f"sala_combate_fase{fase_atual}",
        TipoSala.TESOURO: f"sala_tesouro_fase{fase_atual}",
        TipoSala.LOJA: f"sala_loja_fase{fase_atual}",
        TipoSala.SAIDA: f"sala_saida_fase{fase_atual}",
        TipoSala.COMBATE_FINAL: f"sala_combate_final_fase{fase_atual}",
    }
    prefixo = prefixos.get(tipo_sala)
    if not prefixo:
        return []

    padrao_numerado = os.path.join(base_dir, f"{prefixo}_*.tmx")
    padrao_simples = os.path.join(base_dir, f"{prefixo}.tmx")

    encontrados = sorted(glob.glob(padrao_numerado))
    if os.path.exists(padrao_simples) and padrao_simples not in encontrados:
        encontrados.append(padrao_simples)

    return encontrados

def obter_mapas_fase(fase_atual):
    return {
        tipo: _descobrir_arquivos_tipo(tipo, fase_atual)
        for tipo in TipoSala
    }

CONFIG_FASES = {
    0: {
        "lateral_y": (0, 19),
        "vertical_x": (0, 41),
        "salas_principais": 2,
        "ramificacoes": 0,
        "layout_estilo": "inicio_saida",
    },
    1: {
        "lateral_y": (3, 5),
        "vertical_x": (23, 25),
        "salas_principais": (8, 12),
        "ramificacoes": 10,
        "layout_estilo": "comum",
    },
    2: {
        "lateral_y": (3, 5),
        "vertical_x": (23, 25),
        "salas_principais": (10, 15),
        "ramificacoes": 10,
        "layout_estilo": "comum",
    },
    3: {
        "lateral_y": (7, 9),
        "vertical_x": (30, 32),
        "salas_principais": (15, 20),
        "ramificacoes": 10,
        "layout_estilo": "comum",
    },
}

FASE_ATIVA = CONFIG_FASES.get(fase, CONFIG_FASES[1])
CACHE_TMX_INDIVIDUAIS = {}

def _carregar_arquivo_tmx(arquivo_tmx, fase_usar, tipo_sala):
    chave_cache = (fase_usar, tipo_sala, arquivo_tmx)
    if chave_cache in CACHE_TMX_INDIVIDUAIS:
        return CACHE_TMX_INDIVIDUAIS[chave_cache]

    if os.path.exists(arquivo_tmx):
        try:
            mapa_data = pytmx.load_pygame(arquivo_tmx, load_images=True)
            CACHE_TMX_INDIVIDUAIS[chave_cache] = mapa_data
            return mapa_data
        except Exception as e:
            print(f"[ERRO] Falha ao carregar '{arquivo_tmx}': {e}")
    return None

def carregar_tmx_candidatos(tipo_sala, fase_alvo=None):
    """Retorna uma lista de (caminho_arquivo, mapa_tmx) para todas as variantes da fase."""
    fase_usar = fase_alvo if fase_alvo is not None else fase
    arquivos = _descobrir_arquivos_tipo(tipo_sala, fase_usar)
    candidatos = []
    for arq in arquivos:
        dados = _carregar_arquivo_tmx(arq, fase_usar, tipo_sala)
        if dados is not None:
            candidatos.append((arq, dados))
    return candidatos

def carregar_tmx_individual(tipo_sala, fase_alvo=None):
    """Mantido por compatibilidade: retorna o primeiro TMX encontrado."""
    candidatos = carregar_tmx_candidatos(tipo_sala, fase_alvo)
    return candidatos[0][1] if candidatos else None