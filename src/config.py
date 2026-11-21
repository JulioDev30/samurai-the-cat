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



TILE_VAZIO = 0
TILE_PORTAL = -1
TILE_CONEXAO = -2
TILE_ESCADA = -3
TILE_SAIDA = -4

TILES_MEIO_SOLIDOS= (17, 18, 19)  # IDs de tiles que são meio sólidos

TILES_ESPECIAIS = (TILE_VAZIO, TILE_PORTAL, TILE_CONEXAO, TILE_ESCADA, TILE_SAIDA)# IDs de tiles que não são sólidos