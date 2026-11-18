from enum import Enum
import pytmx
import os

class TipoSala(Enum):
    INICIO = 1
    COMBATE = 2
    TESOURO = 3
    LOJA = 4
    SAIDA = 5

fase = 1  

def obter_mapas_fase(fase_atual):
    return {
        TipoSala.INICIO: f"./assets/maps/sala_inicio_fase{fase_atual}_1.tmx",
        TipoSala.COMBATE: f"./assets/maps/sala_combate_fase{fase_atual}.tmx",
        TipoSala.TESOURO: f"./assets/maps/sala_tesouro_fase{fase_atual}.tmx",
        TipoSala.LOJA: f"./assets/maps/sala_loja_fase{fase_atual}.tmx",
        TipoSala.SAIDA: f"./assets/maps/sala_saida_fase{fase_atual}.tmx"
    }

# No seu mapa.py
CONFIG_FASES = {
    1: {
        "lateral_y": (3, 5), 
        "vertical_x": (23, 25), 
        "salas_principais": (2, 5),   # Ex: Sorteia entre 2 e 5 salas
        "ramificacoes": 0,            # Sem ramificações na fase 1
        "layout_estilo": "escalonado"
    },
    2: {
        "lateral_y": (3, 5), 
        "vertical_x": (23, 25), 
        "salas_principais": 15,       # Fase comum
        "ramificacoes": 10,
        "layout_estilo": "comum"
    },
    3: {
        "lateral_y": (7, 9), 
        "vertical_x": (30, 32), 
        "salas_principais": 20,       # Fase maior
        "ramificacoes": 18,
        "layout_estilo": "comum"
    },
}

FASE_ATIVA = CONFIG_FASES.get(fase, CONFIG_FASES[1])
CACHE_TMX_INDIVIDUAIS = {}

def carregar_tmx_individual(tipo_sala):
    chave_cache = (fase, tipo_sala)
    if chave_cache in CACHE_TMX_INDIVIDUAIS:
        return CACHE_TMX_INDIVIDUAIS[chave_cache]

    mapas_da_fase = obter_mapas_fase(fase)
    arquivo_tmx = mapas_da_fase.get(tipo_sala, "sala_combate.tmx")
    
    if os.path.exists(arquivo_tmx):
        try:
            mapa_data = pytmx.load_pygame(arquivo_tmx, load_images=True)
            CACHE_TMX_INDIVIDUAIS[chave_cache] = mapa_data
            return mapa_data
        except Exception as e:
            print(f"[ERRO] Falha ao carregar '{arquivo_tmx}': {e}")
    return None