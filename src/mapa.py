from enum import Enum
import glob
import os
import random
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
        "salas_principais": 10,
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
        "lateral_y": (14, 21),
        "vertical_x": (30, 32),
        "salas_principais": (13, 15),
        "ramificacoes": 15,
        "layout_estilo": "comum",
    },

    4: {
        "lateral_y": (14, 16),  
        "vertical_x": (23, 25),
        "salas_principais": 4,
        "ramificacoes": 0,
        "layout_estilo": "linha_reta_4",
    },
}

FASE_ATIVA = CONFIG_FASES.get(fase, CONFIG_FASES[1])
CACHE_TMX_INDIVIDUAIS = {}

ESPELHO_HORIZONTAL = {
    'O': 'L',
    'L': 'O',
    'N': 'N',
    'S': 'S',
}

FUNDO_PARALLAX_FASES = {
    0: {"imagem": "assets/sprites/cenários/cenário vila.jpg", "fator_x": 0.05, "fator_y": 0, "cor_fallback": (18, 22, 36)},
    1: {"imagem": "assets/sprites/cenários/cenário fase 1 floresta.jpg", "fator_x": 0.05, "fator_y": 0, "cor_fallback": (22, 16, 28)},
    2: {"imagem": "assets/sprites/cenários/cenario fase 2.jpg", "fator_x": 0.05, "fator_y": 0, "cor_fallback": (14, 24, 32)},
    3: {"imagem": "assets/sprites/cenários/fase 3 16 bit.jpg", "fator_x": 0.05, "fator_y": 0, "cor_fallback": (32, 14, 18)},
    4: {"imagem": "assets/sprites/cenários/cenario boss.jpg", "fator_x": 0.05, "fator_y": 0, "cor_fallback": (28, 12, 20)},
}

FASE_ALTERNATIVA = -1

CONFIG_FASES[FASE_ALTERNATIVA] = {
    "lateral_y": (0, 0),
    "vertical_x": (0, 0),
    "salas_principais": 1,
    "ramificacoes": 0,
    "layout_estilo": "unica",
}

FUNDO_PARALLAX_FASES[FASE_ALTERNATIVA] = {
    "imagem": "assets/sprites/cenários/fase_alternativa.png",
    "fator_x": 0.05,
    "fator_y": 0,
    "cor_fallback": (24, 14, 36),
}


def gerar_mapa_sala_unica():
    """Gera um dicionário de salas contendo apenas a sala de início da fase -1 em (0, 0)."""
    from sala import Sala

    arquivo_tmx, tmx_data = carregar_tmx_individual_com_caminho(
        TipoSala.INICIO, FASE_ALTERNATIVA
    )

    sala_inicio_alt = Sala(0, 0, tipo=TipoSala.INICIO, tmx_data=tmx_data)
    if arquivo_tmx is not None:
        sala_inicio_alt.arquivo_tmx = arquivo_tmx
    sala_inicio_alt.conexoes = set()
    sala_inicio_alt.descoberta = True
    sala_inicio_alt.tem_portal = False
    sala_inicio_alt.pos_portal = None
    return {(0, 0): sala_inicio_alt}



def obter_fundo_parallax(fase_atual):
    if fase_atual in FUNDO_PARALLAX_FASES:
        return FUNDO_PARALLAX_FASES[fase_atual]
    fases_ordenadas = sorted(FUNDO_PARALLAX_FASES.keys())
    return FUNDO_PARALLAX_FASES[fases_ordenadas[-1]] if fases_ordenadas else {
        "imagem": None,
        "fator_x": 0.15,
        "fator_y": 0.08,
        "cor_fallback": (20, 20, 32),
    }

def _espelhar_direcoes(direcoes):
    return {ESPELHO_HORIZONTAL.get(d, d) for d in (direcoes or ())}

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

def carregar_tmx_individual_com_caminho(tipo_sala, fase_alvo=None):
    candidatos = carregar_tmx_candidatos(tipo_sala, fase_alvo)
    return candidatos[0] if candidatos else (None, None)

def encontrar_tmx_correspondente(tipo_sala, direcoes_in, direcoes_out, extrair_in_out_fn, fase_alvo=None):
    """
    Busca um TMX compatível com o tipo_sala e com os conjuntos direcoes_in e direcoes_out.
    Prioriza correspondência exata de 'in' e 'out'; se houver múltiplas opções, escolhe aleatoriamente.
    Nas fases 2 e 3, salas de TESOURO ou LOJA com entrada única 'O' ou 'L' não usam espelhamento.
    """
    fase_usar = fase_alvo if fase_alvo is not None else fase
    candidatos = carregar_tmx_candidatos(tipo_sala, fase_usar)
    if not candidatos:
        return None

    exatos = []
    compativeis_parciais = []

    req_in = set(direcoes_in or ())
    req_out = set(direcoes_out or ())

    bloquear_espelho = (
        fase_usar in (2, 3)
        and tipo_sala in (TipoSala.TESOURO, TipoSala.LOJA)
        and req_in in ({'O'}, {'L'})
    )

    for arquivo_tmx, tmx_data in candidatos:
        tmx_in, tmx_out = extrair_in_out_fn(tmx_data)

        match_exato_direto = (tmx_in == req_in and tmx_out == req_out)
        match_parcial_direto = (req_in.issubset(tmx_in) and req_out.issubset(tmx_out))

        match_exato_espelho = False
        match_parcial_espelho = False

        if not bloquear_espelho:
            esp_in = _espelhar_direcoes(tmx_in)
            esp_out = _espelhar_direcoes(tmx_out)
            match_exato_espelho = (esp_in == req_in and esp_out == req_out)
            match_parcial_espelho = (req_in.issubset(esp_in) and req_out.issubset(esp_out))

        if match_exato_direto or match_exato_espelho:
            exatos.append((arquivo_tmx, tmx_data))
        elif match_parcial_direto or match_parcial_espelho:
            compativeis_parciais.append((arquivo_tmx, tmx_data))

    if exatos:
        return random.choice(exatos)
    if compativeis_parciais:
        return random.choice(compativeis_parciais)
    return None