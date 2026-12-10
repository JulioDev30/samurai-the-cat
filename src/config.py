GAME_TITLE = "Samurai the Cat"#provisorio

MAX_FPS = 60  # Limite de frames por segundo

DT_MAX = {
    120: 1/120,  # Aproximadamente 8 ms por frame
    60: 1/60,   # Aproximadamente 16 ms por frame
    30: 1/30,   # Aproximadamente 33 ms por frame
    20: 1/20,   # Aproximadamente 50 ms por frame
}


# --- Configurações Gerais ---
LARGURA_TELA = 1200
ALTURA_TELA = 22*24
FPS = 60

TILE_SIZE = 32 
SALA_LARGURA_TILES = 42
SALA_ALTURA_TILES = 20

import pygame

# Cada controle é representado por (tipo, codigo):
# ("teclado", pygame.K_...) ou ("mouse", numero_botao)
CONTROLES = {
    "esquerda": ("teclado", pygame.K_a),
    "direita": ("teclado", pygame.K_d),
    "pular": ("teclado", pygame.K_SPACE),
    "subir": ("teclado", pygame.K_w),
    "descer": ("teclado", pygame.K_s),
    "ataque": ("mouse", 1),
    "dash": ("teclado", pygame.K_LSHIFT),
    "interagir": ("teclado", pygame.K_e),
    "comprar": ("teclado", pygame.K_c),
    "curar": ("teclado", pygame.K_q),
}

NOMES_ACOES = [
    ("esquerda", "Mover para Esquerda"),
    ("direita", "Mover para Direita"),
    ("pular", "Pular / Pulo Duplo"),
    ("subir", "Subir Escada"),
    ("descer", "Descer Escada"),
    ("ataque", "Atacar"),
    ("dash", "Dash"),
    ("interagir", "Interagir / Entrar na Porta"),
    ("comprar", "Comprar Item"),
    ("curar", "Usar Nigiri (Cura)"),
]

NOMES_BOTOES_MOUSE = {
    1: "MOUSE ESQ",
    2: "MOUSE MEIO",
    3: "MOUSE DIR",
    4: "SCROLL CIMA",
    5: "SCROLL BAIXO",
    6: "MOUSE EXTRA 1",
    7: "MOUSE EXTRA 2",
}


def nome_controle(binding) -> str:
    """Converte ('teclado', code) ou ('mouse', btn) em texto legível."""
    # Compatibilidade caso ainda exista algum int antigo salvo
    if isinstance(binding, int):
        return pygame.key.name(binding).upper()

    tipo, codigo = binding
    if tipo == "mouse":
        return NOMES_BOTOES_MOUSE.get(codigo, f"MOUSE BTN {codigo}")
    return pygame.key.name(codigo).upper()


def controle_pressionando(binding, teclas_estado, botoes_mouse_estado) -> bool:
    """Verifica se a tecla ou botão do mouse configurado está segurado neste frame."""
    if isinstance(binding, int):
        return bool(teclas_estado[binding])

    tipo, codigo = binding
    if tipo == "mouse":
        # pygame.mouse.get_pressed(num_buttons=5) é indexado a partir de 0 (botão 1 -> índice 0)
        idx = codigo - 1
        return 0 <= idx < len(botoes_mouse_estado) and bool(botoes_mouse_estado[idx])
    return bool(teclas_estado[codigo])


def controle_pressionado(binding, keydown, mouse_down: int) -> bool:
    """Verifica se o evento pontual (keydown ou clique) corresponde ao controle configurado."""
    if isinstance(binding, int):
        return keydown == binding

    tipo, codigo = binding
    if tipo == "mouse":
        return mouse_down == codigo
    return keydown == codigo

def nome_tecla(keycode: int) -> str:
    """Converte o código do Pygame (ex: pygame.K_SPACE) em texto (ex: 'SPACE')."""
    return pygame.key.name(keycode).upper()

# Cores
COR_FUNDO = (80, 144, 200)
COR_PAREDE = (45, 48, 62)
COR_PLATAFORMA = (110, 120, 150)
COR_ESCADA = (210, 160, 60)
COR_INIMIGO = (235, 65, 85)
COR_VIDA = (155, 17, 30)
COR_BAU = (255, 215, 0)
COR_JOGADOR = (70, 230, 255)

COR_INICIO = (60, 200, 120)
COR_SAIDA = (220, 70, 80)
COR_TESOURO = (240, 200, 50)
COR_LOJA = (80, 160, 240)
COR_COMBATE = (130, 80, 160)
COR_COMBATE_FINAL = (180, 40, 80)
COR_TEXTO = (230, 230, 230)
COR_PORTAL = (190, 90, 255)


def criar_config_tiles(categorias: dict[str, set[int]]) -> dict[str, set[int]]:
    # Garante que todas as chaves padrão existam (evita KeyError se um mapa não tiver escada, por exemplo)
    config = {
        "meio_solidos": set(),
        "meio_solidos_inverso": set(),
        "escada": set(),
        "espinho": set(),
        "espinho_invertido": set(),
        "lava": set(),
        "decoracao": set(),  # tiles passáveis que não geram rect nenhum
    }
    config.update(categorias)
    
    # Gera automaticamente "todos" unindo todos os sets das categorias
    config["todos"] = set().union(*config.values())
    return config



TILE_VAZIO = 0
TILE_PORTAL = -1
TILE_CONEXAO = -2
TILE_ESCADA = 116
TILE_ESCADA_2 = 124
TILE_ESCADA_3 = 52
TILE_ESCADA_4 = 60
TILE_ESCADA_5 = 188
TILE_ESCADA_6 = 180
TILE_ESPINHO = 29
TILE_ESPINHO_2 = 30
TILE_ESPINHO_3 = 93
TILE_ESPINHO_4 = 94
TILE_ESPINHO_5 = 157
TILE_ESPINHO_6 = 158
TILE_ESPINHO_FASE2_1 = 40
TILE_ESPINHO_FASE2_2 = 104
TILE_ESPINHO_CIMA = 31
TILE_ESPINHO_CIMA_2 = 32
TILE_ESPINHO_CIMA_3 = 95
TILE_ESPINHO_CIMA_4 = 96
TILE_ESPINHO_CIMA_5 = 87
TILE_ESPINHO_CIMA_6 = 88
TILE_ESPINHO_CIMA_7 = 23
TILE_ESPINHO_CIMA_8 = 24
TILE_ESPINHO_CIMA_9 = 159
TILE_ESPINHO_CIMA_10 = 160
TILE_LAVA_1 = 25
TILE_LAVA_2 = 26
TILE_ESCADA_FASE_3 = 41
TILE_ESCADA_FASE_3_2 = 49
TILE_ESPINHO_FASE_3_1 = 27
TILE_ESPINHO_FASE_3_2 = 28
TILE_SAIDA = -4

TILES_MEIO_SOLIDOS= (17, 18, 19)  # IDs de tiles que são meio sólidos
TILES_MEIO_SOLIDOS_INVERSO = (TILE_ESPINHO, )  # IDs de tiles que são meio sólidos

TILES_ESPECIAIS = (TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_ESCADA, TILE_ESCADA_2, TILE_SAIDA, TILE_ESPINHO, TILE_ESPINHO_2, TILE_ESPINHO_CIMA, TILE_ESPINHO_CIMA_2)# IDs de tiles que não são sólidos


TILES_ESPECIAIS_PADRAO = criar_config_tiles({
    "execoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA}
})

# TILES_ESPECIAIS_COMBATE_FASE_1 = frozenset((
#     TILE_VAZIO,
#     TILE_PORTAL,
#     TILE_CONEXAO,
#     TILE_SAIDA,
#     TILE_ESPINHO,
#     TILE_ESPINHO_2,
#     TILE_ESPINHO_CIMA,
#     TILE_ESPINHO_CIMA_2,
#     TILE_ESCADA,
#     TILE_ESCADA_2,
# ))
# TILES_ESPECIAIS_COMBATE_FASE_1_2 = frozenset((
#     TILE_VAZIO,
#     TILE_PORTAL,
#     TILE_CONEXAO,
#     TILE_SAIDA,
#     TILE_ESPINHO,
#     TILE_ESPINHO_2,
#     TILE_ESPINHO_CIMA,
#     TILE_ESPINHO_CIMA_2,
#     TILE_ESCADA_3,
#     TILE_ESCADA_4,
# ))

# TILES_ESPECIAIS_COMBATE_FASE_1_3 = frozenset((
#     TILE_VAZIO,
#     TILE_PORTAL,
#     TILE_CONEXAO,
#     TILE_SAIDA,
#     TILE_ESPINHO,
#     TILE_ESPINHO_2,
#     TILE_ESPINHO_CIMA,
#     TILE_ESPINHO_CIMA_2,
#     TILE_ESCADA_5,
#     TILE_ESCADA_6,
# ))

# TILES_ESPECIAIS_LOJA_FASE_1 = frozenset((
#     TILE_VAZIO,
#     TILE_PORTAL,
#     TILE_CONEXAO,
#     TILE_SAIDA,
#     180,
#     188,
# ))

TILES_ESPECIAIS_COMBATE_FASE_1 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "meio_solidos_inverso": {999},#placeholder
    "escada": {TILE_ESCADA, TILE_ESCADA_2},
    "espinho": {TILE_ESPINHO, TILE_ESPINHO_2},
    "espinho_invertido": {TILE_ESPINHO_CIMA, TILE_ESPINHO_CIMA_2},
})

TILES_ESPECIAIS_COMBATE_FASE_1_2 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "escada": {TILE_ESCADA_3, TILE_ESCADA_4},
    "espinho": {TILE_ESPINHO_3, TILE_ESPINHO_4},
    "espinho_invertido": {TILE_ESPINHO_CIMA_3, TILE_ESPINHO_CIMA_4},
})

TILES_ESPECIAIS_COMBATE_FASE_1_3 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "escada": {TILE_ESCADA_5, TILE_ESCADA_6},
    "espinho": {TILE_ESPINHO, TILE_ESPINHO_FASE2_2, TILE_ESPINHO_FASE_3_1, TILE_ESPINHO_FASE_3_2},
    "espinho_invertido": {TILE_ESPINHO_CIMA, TILE_ESPINHO_CIMA_2},
})

TILES_ESPECIAIS_LOJA_FASE_1 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "escada": {TILE_ESCADA, TILE_ESCADA_2},
    "espinho": {TILE_ESPINHO, TILE_ESPINHO_2},
    "espinho_invertido": {TILE_ESPINHO_CIMA, TILE_ESPINHO_CIMA_2},
})

TILES_ESPECIAIS_LOJA_FASE_1_2 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "escada": {TILE_ESCADA_3, TILE_ESCADA_4},
    "espinho": {TILE_ESPINHO_3, TILE_ESPINHO_4},
    "espinho_invertido": {TILE_ESPINHO_CIMA_3, TILE_ESPINHO_CIMA_4},
})

TILES_ESPECIAIS_LOJA_FASE_1_3 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "escada": {TILE_ESCADA_5, TILE_ESCADA_6},
    "espinho": {TILE_ESPINHO_FASE2_1},
    "espinho_invertido": {TILE_ESPINHO_CIMA_3, TILE_ESPINHO_CIMA_4},
})

TILES_ESPECIAIS_TESOURO_FASE_1 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "escada": {TILE_ESCADA_5, TILE_ESCADA_6},
    "espinho": {TILE_ESPINHO_FASE2_2, TILE_ESPINHO, TILE_ESPINHO_2},
    "espinho_invertido": {TILE_ESPINHO_CIMA, TILE_ESPINHO_CIMA_2},
})

TILES_ESPECIAIS_TESOURO_FASE_1_2 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "escada": {TILE_ESCADA_5, TILE_ESCADA_6},
    "espinho": {TILE_ESPINHO_FASE2_1, TILE_ESPINHO, TILE_ESPINHO_2},
    "espinho_invertido": {TILE_ESPINHO_CIMA, TILE_ESPINHO_CIMA_2},
})

TILES_ESPECIAIS_COMBATE_FASE_2 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "meio_solidos_inverso": {999},#placeholder
    "escada": {TILE_ESCADA, TILE_ESCADA_2},
    "espinho": {TILE_ESPINHO_FASE2_1},
    "espinho_invertido": {TILE_ESPINHO_CIMA_7, TILE_ESPINHO_CIMA_8},
})

TILES_ESPECIAIS_COMBATE_FASE_2_2 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "meio_solidos_inverso": {999},#placeholder
    "escada": {TILE_ESCADA_3, TILE_ESCADA_4},
    "espinho": {TILE_ESPINHO_FASE2_2},
    "espinho_invertido": {TILE_ESPINHO_CIMA_5, TILE_ESPINHO_CIMA_6},
})

TILES_ESPECIAIS_COMBATE_FASE_2_3 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "meio_solidos_inverso": {999},#placeholder
    "escada": {TILE_ESCADA_5, TILE_ESCADA_6},
    "espinho": {TILE_ESPINHO_FASE2_2},
    "espinho_invertido": {TILE_ESPINHO_CIMA, TILE_ESPINHO_CIMA_2},
})

TILES_ESPECIAIS_TESOURO_FASE_2 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "meio_solidos_inverso": {999},#placeholder
    "escada": {TILE_ESCADA_5, TILE_ESCADA_6},
    "espinho": {TILE_ESPINHO_FASE2_1, TILE_ESPINHO_3, TILE_ESPINHO_4},
    "espinho_invertido": {TILE_ESPINHO_CIMA_3, TILE_ESPINHO_CIMA_4},
})

TILES_ESPECIAIS_TESOURO_FASE_2_2 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "meio_solidos_inverso": {999},#placeholder
    "escada": {TILE_ESCADA, TILE_ESCADA_2},
    "espinho": {TILE_ESPINHO_FASE2_1, TILE_ESPINHO_5, TILE_ESPINHO_6},
    "espinho_invertido": {TILE_ESPINHO_CIMA_5, TILE_ESPINHO_CIMA_6},
})

TILES_ESPECIAIS_TESOURO_FASE_2_3 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "meio_solidos_inverso": {999},#placeholder
    "escada": {TILE_ESCADA_5, TILE_ESCADA_6},
    "espinho": {TILE_ESPINHO_FASE2_2},
    "espinho_invertido": {TILE_ESPINHO_CIMA_7, TILE_ESPINHO_CIMA_8},
})

TILES_ESPECIAIS_TESOURO_FASE_2_4 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "meio_solidos_inverso": {999},#placeholder
    "escada": {TILE_ESCADA_5, TILE_ESCADA_6},
    "espinho": {TILE_ESPINHO_FASE2_1},
    "espinho_invertido": {TILE_ESPINHO_CIMA_7, TILE_ESPINHO_CIMA_8},
})

TILES_ESPECIAIS_LOJA_FASE_2 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "meio_solidos_inverso": {999},#placeholder
    "escada": {TILE_ESCADA_5, TILE_ESCADA_6},
    "espinho": {TILE_ESPINHO_FASE2_2, TILE_ESPINHO, TILE_ESPINHO_2},
    "espinho_invertido": {TILE_ESPINHO_CIMA, TILE_ESPINHO_CIMA_2},
})
TILES_ESPECIAIS_LOJA_FASE_2_2 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "meio_solidos_inverso": {999},#placeholder
    "escada": {TILE_ESCADA_5, TILE_ESCADA_6},
    "espinho": {TILE_ESPINHO_FASE2_2, TILE_ESPINHO, TILE_ESPINHO_2},
    "espinho_invertido": {TILE_ESPINHO_CIMA_9, TILE_ESPINHO_CIMA_10},
})

TILES_ESPECIAIS_COMBATE_FASE_3 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "meio_solidos_inverso": {999},  # placeholder
    "escada": {TILE_ESCADA_FASE_3, TILE_ESCADA_FASE_3_2},
    "espinho": {TILE_ESPINHO_FASE_3_1, TILE_ESPINHO_FASE_3_2},
    "lava": {TILE_LAVA_1, TILE_LAVA_2},
})

TILES_ESPECIAIS_COMBATE_FASE_4 = criar_config_tiles({
    "excecoes": {TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_SAIDA},
    "espinho": {TILE_ESPINHO_3, TILE_ESPINHO_4},
})


TILES_ESPECIAIS_POR_MAPA = {    
    "sala_inicio_fase1_1.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_1.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_2.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_3.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_4.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_5.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_6.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_7.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_8.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_9.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_10.tmx": TILES_ESPECIAIS_COMBATE_FASE_1_2,
    "sala_combate_fase1_11.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_12.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_13.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_14.tmx": TILES_ESPECIAIS_COMBATE_FASE_1_2,
    "sala_combate_fase1_15.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_16.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_17.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_18.tmx": TILES_ESPECIAIS_COMBATE_FASE_1_2,
    "sala_combate_fase1_19.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_20.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_21.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase1_22.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_final_fase1.tmx": TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_final_fase1_2.tmx": TILES_ESPECIAIS_COMBATE_FASE_1_2,
    "sala_loja_fase1_1.tmx" : TILES_ESPECIAIS_LOJA_FASE_1_3,
    "sala_loja_fase1_2.tmx" : TILES_ESPECIAIS_LOJA_FASE_1,
    "sala_loja_fase1_3.tmx" : TILES_ESPECIAIS_LOJA_FASE_1,
    "sala_loja_fase1_4.tmx" : TILES_ESPECIAIS_LOJA_FASE_1,
    "sala_loja_fase1_5.tmx" : TILES_ESPECIAIS_TESOURO_FASE_2,
    "sala_loja_fase1_6.tmx" : TILES_ESPECIAIS_LOJA_FASE_1,
    "sala_loja_fase1_7.tmx" : TILES_ESPECIAIS_LOJA_FASE_1,
    "sala_loja_fase1_8.tmx" : TILES_ESPECIAIS_LOJA_FASE_1_2,
    "sala_loja_fase1_9.tmx" : TILES_ESPECIAIS_COMBATE_FASE_2_3,
    "sala_loja_fase1_10.tmx" : TILES_ESPECIAIS_LOJA_FASE_1_3,
    "sala_loja_fase1_11.tmx" : TILES_ESPECIAIS_LOJA_FASE_1_2,
    "sala_loja_fase1_12.tmx" : TILES_ESPECIAIS_LOJA_FASE_1_2,
    "sala_tesouro_fase1_1.tmx" : TILES_ESPECIAIS_TESOURO_FASE_1,
    "sala_tesouro_fase1_2.tmx" : TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_tesouro_fase1_3.tmx" : TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_tesouro_fase1_4.tmx" : TILES_ESPECIAIS_TESOURO_FASE_1,
    "sala_tesouro_fase1_5.tmx" : TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_tesouro_fase1_6.tmx" : TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_tesouro_fase1_7.tmx" : TILES_ESPECIAIS_COMBATE_FASE_1_2,
    "sala_tesouro_fase1_8.tmx" : TILES_ESPECIAIS_LOJA_FASE_1_3,
    "sala_tesouro_fase1_9.tmx" : TILES_ESPECIAIS_COMBATE_FASE_1_3,
    "sala_tesouro_fase1_10.tmx" : TILES_ESPECIAIS_TESOURO_FASE_1_2,
    "sala_tesouro_fase1_11.tmx" : TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_tesouro_fase1_12.tmx" : TILES_ESPECIAIS_COMBATE_FASE_1_2,
    "sala_saida_fase1.tmx" : TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_combate_fase2_1.tmx": TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_combate_fase2_2.tmx": TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_combate_fase2_3.tmx": TILES_ESPECIAIS_COMBATE_FASE_2_2,
    "sala_combate_fase2_4.tmx": TILES_ESPECIAIS_COMBATE_FASE_2_2,
    "sala_combate_fase2_5.tmx": TILES_ESPECIAIS_COMBATE_FASE_2_2,
    "sala_combate_fase2_6.tmx": TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_combate_fase2_7.tmx": TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_combate_fase2_8.tmx": TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_combate_fase2_9.tmx": TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_combate_fase2_10.tmx": TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_combate_fase2_11.tmx": TILES_ESPECIAIS_COMBATE_FASE_2_2,
    "sala_combate_fase2_12.tmx": TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_combate_fase2_13.tmx": TILES_ESPECIAIS_COMBATE_FASE_2_2,
    "sala_combate_fase2_14.tmx": TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_combate_fase2_15.tmx": TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_combate_fase2_16.tmx": TILES_ESPECIAIS_COMBATE_FASE_2_2,
    "sala_combate_fase2_17.tmx": TILES_ESPECIAIS_COMBATE_FASE_2_2,
    "sala_combate_fase2_18.tmx": TILES_ESPECIAIS_COMBATE_FASE_2_2,
    "sala_combate_fase2_19.tmx": TILES_ESPECIAIS_COMBATE_FASE_2_2,
    "sala_combate_final_fase2_1.tmx": TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_combate_final_fase2_2.tmx": TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_combate_final_fase2_3.tmx": TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_loja_fase2_1.tmx" : TILES_ESPECIAIS_LOJA_FASE_2_2,
    "sala_loja_fase2_2.tmx" : TILES_ESPECIAIS_COMBATE_FASE_2_3,
    "sala_loja_fase2_3.tmx" : TILES_ESPECIAIS_COMBATE_FASE_2_2,
    "sala_loja_fase2_4.tmx" : TILES_ESPECIAIS_LOJA_FASE_2,
    "sala_loja_fase2_5.tmx" : TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_loja_fase2_6.tmx" : TILES_ESPECIAIS_COMBATE_FASE_2_2,
    "sala_loja_fase2_7.tmx" : TILES_ESPECIAIS_COMBATE_FASE_2_2,
    "sala_loja_fase2_8.tmx" : TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_tesouro_fase2_1.tmx" : TILES_ESPECIAIS_TESOURO_FASE_2,
    "sala_tesouro_fase2_2.tmx" : TILES_ESPECIAIS_TESOURO_FASE_2_2,
    "sala_tesouro_fase2_3.tmx" : TILES_ESPECIAIS_TESOURO_FASE_2_4,
    "sala_tesouro_fase2_4.tmx" : TILES_ESPECIAIS_TESOURO_FASE_2,
    "sala_tesouro_fase2_5.tmx" : TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_tesouro_fase2_6.tmx" : TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_tesouro_fase2_7.tmx" : TILES_ESPECIAIS_COMBATE_FASE_2_2,
    "sala_tesouro_fase2_8.tmx" : TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_tesouro_fase2_9.tmx" : TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_tesouro_fase2_10.tmx" : TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_tesouro_fase2_11.tmx" : TILES_ESPECIAIS_COMBATE_FASE_2,
    "sala_tesouro_fase2_12.tmx" : TILES_ESPECIAIS_COMBATE_FASE_2_2,
    "sala_saida_fase2.tmx" : TILES_ESPECIAIS_COMBATE_FASE_1,
    "sala_inicio_fase3_1.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_1.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_2.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_3.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_4.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_5.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_6.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_7.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_8.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_9.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_10.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_11.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_12.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_13.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_14.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_15.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_16.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_17.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_18.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_19.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_20.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_21.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_22.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_23.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_24.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_25.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_26.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_27.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_28.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_29.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_30.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_31.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_32.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_32.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase3_33.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_final_fase3_1.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_final_fase3_2.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_final_fase3_3.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_1.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_2.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_3.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_4.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_5.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_6.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_7.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_8.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_9.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_10.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_11.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_12.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_13.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_14.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_15.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_16.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_17.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_tesouro_fase3_18.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_saida_fase3.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_loja_fase3_1.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_loja_fase3_2.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_loja_fase3_3.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_loja_fase3_4.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_loja_fase3_5.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_loja_fase3_6.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_loja_fase3_7.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_loja_fase3_8.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_loja_fase3_9.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_loja_fase3_10.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_loja_fase3_11.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_loja_fase3_12.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_loja_fase3_13.tmx": TILES_ESPECIAIS_COMBATE_FASE_3,
    "sala_combate_fase4.tmx": TILES_ESPECIAIS_COMBATE_FASE_4,
}

def obter_tiles_especiais(arquivo_tmx):
    import os
    nome_arquivo = os.path.basename(arquivo_tmx) if arquivo_tmx else None
    return TILES_ESPECIAIS_POR_MAPA.get(
        nome_arquivo,#type:ignore
        TILES_ESPECIAIS_PADRAO,
    ) # type: ignore


from cutscene import Cutscene, PassoCutscene

def obter_cutscene_fase(fase: int) -> Cutscene | None:
    if fase == 1:
        return Cutscene(
            "intro_floresta",
            [
                PassoCutscene(tipo="esperar", duracao=1.5),
                PassoCutscene(tipo="fala", arquivo_fala="cutscene_fase1.json"),
            ]
        )
    if fase == 2:
        return Cutscene(
            "intro_fase2",
            [
                PassoCutscene(tipo="esperar", duracao=1.0),
                PassoCutscene(tipo="fala", arquivo_fala="cutscene_fase2.json"),
            ]
        )
    if fase == 3:
            return Cutscene(
                "intro_fase3",
                [
                    PassoCutscene(tipo="esperar", duracao=1.0),
                    PassoCutscene(tipo="fala", arquivo_fala="cutscene_fase3.json"),
                ]  
            )

    return None

def _passo_fala_ou_fallback(arquivo_fala: str, fallback: tuple[str, str]) -> PassoCutscene:
    import os
    caminho = os.path.join("assets/falas_cutscene", arquivo_fala)
    if os.path.exists(caminho):
        return PassoCutscene(tipo="fala", arquivo_fala=arquivo_fala)
    return PassoCutscene(tipo="fala", fala=fallback)


def obter_cutscene_carregamento(fase: int) -> Cutscene | None:
    if fase == 1:
        return Cutscene(
            "intro_floresta",
            [
                PassoCutscene(
                    tipo="carregamento",
                    imagem="assets/sprites/cenários/cenário fase 1 floresta.jpg",
                    duracao=2.0,
                    texto_carregamento="Entrando na floresta",
                ),
            ],
        )
    if fase == 2:
        return Cutscene(
            "intro_fase2",
            [
                PassoCutscene(
                    tipo="carregamento",
                    imagem="assets/sprites/cenários/cenario fase 2.jpg",
                    duracao=2.0,
                    texto_carregamento="Entrando na caverna",
                ),
            ],
        )
    if fase == 3:
        return Cutscene(
            "intro_fase3",
            [
                PassoCutscene(
                    tipo="carregamento",
                    imagem="assets/sprites/cenários/fase 3 16 bit.jpg",
                    duracao=2.0,
                    texto_carregamento="Entrando em ???",
                ),
            ],
        )
    if fase == 4:
        return Cutscene(
            "intro_fase4",
            [
                PassoCutscene(
                    tipo="carregamento",
                    imagem="assets/sprites/cenários/cenario boss.jpg",  # ajuste o nome se necessário
                    duracao=2.0,
                    texto_carregamento="Entrando na... Praia?",
                ),
            ],
        )
    return None


import os
import random

PASTA_FALAS_CUTSCENE = "assets/falas_cutscene"


def _escolher_arquivo_cutscene_boss(prefixo: str, primeira_vez: bool) -> str:
    """
    - Na primeira vez: prioriza `<prefixo>.json` ou `<prefixo>_1.json`.
    - Nas vezes seguintes: sorteia aleatoriamente entre `<prefixo>_2.json` .. `<prefixo>_5.json`
      que existirem em `assets/falas_cutscene`, fazendo fallback para qualquer arquivo
      existente do mesmo prefixo (2..5 ou 1) caso algum ainda não exista.
    """
    candidatos_primeiro = [f"{prefixo}.json", f"{prefixo}_1.json"]
    candidatos_extras = [f"{prefixo}_{i}.json" for i in range(2, 6)]

    existentes_primeiro = [
        arq for arq in candidatos_primeiro
        if os.path.isfile(os.path.join(PASTA_FALAS_CUTSCENE, arq))
    ]
    existentes_extras = [
        arq for arq in candidatos_extras
        if os.path.isfile(os.path.join(PASTA_FALAS_CUTSCENE, arq))
    ]

    if primeira_vez:
        if existentes_primeiro:
            return existentes_primeiro[0]
        if existentes_extras:
            return random.choice(existentes_extras)
        return f"{prefixo}.json"

    if existentes_extras:
        return random.choice(existentes_extras)
    if existentes_primeiro:
        return existentes_primeiro[0]
    return f"{prefixo}.json"


def obter_cutscene_boss_inicio(primeira_vez: bool = True) -> Cutscene:
    arquivo = _escolher_arquivo_cutscene_boss("cutscene_boss_inicio", primeira_vez)
    return Cutscene(
        "Boss inicio",
        [
            PassoCutscene(tipo="esperar", duracao=1.0),
            PassoCutscene(tipo="fala", arquivo_fala=arquivo),
        ],
    )


def obter_cutscene_boss_derrota(primeira_vez: bool = True) -> Cutscene:
    arquivo = _escolher_arquivo_cutscene_boss("cutscene_boss_derrota", primeira_vez)
    return Cutscene(
        "Boss derrota",
        [
            PassoCutscene(tipo="esperar", duracao=1.0),
            PassoCutscene(tipo="fala", arquivo_fala=arquivo),
        ],
    )


def obter_cutscene_boss_vitoria(primeira_vez: bool = True) -> Cutscene:
    arquivo = _escolher_arquivo_cutscene_boss("cutscene_boss_vitoria", primeira_vez)
    return Cutscene(
        "Boss vitoria",
        [
            PassoCutscene(tipo="esperar", duracao=1.0),
            PassoCutscene(tipo="fala", arquivo_fala=arquivo),
        ],
    )


def obter_cutscene_boss_vitoria() -> Cutscene:
    return Cutscene(
            "Boss vitoria",
                        [
                        PassoCutscene(tipo="esperar", duracao=1.0),
                        PassoCutscene(tipo="fala", arquivo_fala="cutscene_boss_vitoria.json"),
                        ]  
                    )