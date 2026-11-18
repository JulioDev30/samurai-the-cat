from enum import Enum
import pytmx
import os
class TipoSala(Enum):
    INICIO = 1
    COMBATE = 2
    TESOURO = 3
    LOJA = 4
    SAIDA = 5

# Dicionário que mapeia cada TipoSala para o seu arquivo TMX individual correspondente
MAPA_ARQUIVOS_TMX = {
    TipoSala.INICIO: "./assets/maps/sala_inicio_fase3_1.tmx",
    TipoSala.COMBATE: "./assets/maps/sala_combate.tmx",
    TipoSala.TESOURO: "./assets/maps/sala_tesouro.tmx",
    TipoSala.LOJA: "./assets/maps/sala_loja.tmx",
    TipoSala.SAIDA: "./assets/maps/sala_saida.tmx"
}

CACHE_TMX_INDIVIDUAIS = {}


def carregar_tmx_individual(tipo_sala):
    """Carrega o arquivo TMX específico para o tipo de sala informado."""
    if tipo_sala in CACHE_TMX_INDIVIDUAIS:
        return CACHE_TMX_INDIVIDUAIS[tipo_sala]

    arquivo_tmx = MAPA_ARQUIVOS_TMX.get(tipo_sala, "sala_combate.tmx")
    
    if os.path.exists(arquivo_tmx):
        try:
            mapa_data = pytmx.load_pygame(arquivo_tmx, load_images=True)
            print(f"[INFO] Template individual '{arquivo_tmx}' carregado para a sala {tipo_sala.name}.")
            CACHE_TMX_INDIVIDUAIS[tipo_sala] = mapa_data
            return mapa_data
        except Exception as e:
            print(f"[ERRO] Falha ao carregar '{arquivo_tmx}': {e}")
    else:
        caminho_absoluto = os.path.abspath(arquivo_tmx)
        print(f"Arquivos na pasta {os.path.dirname(caminho_absoluto)}:")
        print(f"[AVISO] Arquivo individual '{arquivo_tmx}' não encontrado para {tipo_sala.name}. Usando padrão.")
        
    
    return None

