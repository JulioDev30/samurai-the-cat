from enum import Enum
import pytmx
import os

class TipoSala(Enum):
    INICIO = 1
    COMBATE = 2
    TESOURO = 3
    LOJA = 4
    SAIDA = 5

fase = 0

def obter_mapas_fase(fase_atual):
    return {
        TipoSala.INICIO: f"./assets/maps/sala_inicio_fase{fase_atual}_1.tmx",
        TipoSala.COMBATE: f"./assets/maps/sala_combate_fase{fase_atual}.tmx",
        TipoSala.TESOURO: f"./assets/maps/sala_tesouro_fase{fase_atual}.tmx",
        TipoSala.LOJA: f"./assets/maps/sala_loja_fase{fase_atual}.tmx",
        TipoSala.SAIDA: f"./assets/maps/sala_saida_fase{fase_atual}.tmx"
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
        "salas_principais": (6,9),
        "ramificacoes": 5,
        "layout_estilo": "comum",
    },
    2: {
        "lateral_y": (3, 5),
        "vertical_x": (23, 25),
        "salas_principais": (10,15),
        "ramificacoes": 10,
        "layout_estilo": "comum",
    },
    3: {
        "lateral_y": (7, 9),
        "vertical_x": (30, 32),
        "salas_principais": (15,20),
        "ramificacoes": 10,
        "layout_estilo": "comum",
    },
}

FASE_ATIVA = CONFIG_FASES.get(fase, CONFIG_FASES[1])
CACHE_TMX_INDIVIDUAIS = {}

def carregar_tmx_individual(tipo_sala, fase_alvo=None):
    fase_usar = fase_alvo if fase_alvo is not None else fase
    chave_cache = (fase_usar, tipo_sala)
    if chave_cache in CACHE_TMX_INDIVIDUAIS:
        return CACHE_TMX_INDIVIDUAIS[chave_cache]

    mapas_da_fase = obter_mapas_fase(fase_usar)
    arquivo_tmx = mapas_da_fase.get(tipo_sala, "sala_combate.tmx")
    
    if os.path.exists(arquivo_tmx):
        try:
            mapa_data = pytmx.load_pygame(arquivo_tmx, load_images=True)
            CACHE_TMX_INDIVIDUAIS[chave_cache] = mapa_data
            return mapa_data
        except Exception as e:
            print(f"[ERRO] Falha ao carregar '{arquivo_tmx}': {e}")
    return None