import pygame
import random
import os
from enum import Enum
import pytmx

# --- Configurações Gerais ---
LARGURA_TELA = 1200
ALTURA_TELA = 800
FPS = 60

TILE_SIZE = 24  
SALA_LARGURA_TILES = 52  
SALA_ALTURA_TILES = 22

# Cores
COR_FUNDO = (18, 18, 24)
COR_PAREDE = (45, 48, 62)
COR_PLATAFORMA = (110, 120, 150)
COR_ESCADA = (210, 160, 60)
COR_INIMIGO = (235, 65, 85)
COR_BAU = (255, 215, 0)
COR_JOGADOR = (70, 230, 255)

COR_INICIO = (60, 200, 120)
COR_SAIDA = (220, 70, 80)
COR_TESOURO = (240, 200, 50)
COR_LOJA = (80, 160, 240)
COR_COMBATE = (130, 80, 160)
COR_TEXTO = (230, 230, 230)
COR_PORTAL = (190, 90, 255)

class TipoSala(Enum):
    INICIO = 1
    COMBATE = 2
    TESOURO = 3
    LOJA = 4
    SAIDA = 5

# Dicionário que mapeia cada TipoSala para o seu arquivo TMX individual correspondente
MAPA_ARQUIVOS_TMX = {
    TipoSala.INICIO: "./assets/maps/sala_inicio.tmx",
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
        print(f"[AVISO] Arquivo individual '{arquivo_tmx}' não encontrado para {tipo_sala.name}. Usando padrão.")
    
    return None


class Sala:
    def __init__(self, gx, gy, tipo):
        self.gx = gx
        self.gy = gy
        self.tipo = tipo
        self.conexoes = set()
        self.descoberta = (tipo == TipoSala.INICIO)
        self.tem_portal = False
        self.pos_portal = None 
        self.grid = []
        self.tmx_data = None
        self.carregar_dados_sala()

    def carregar_dados_sala(self):
        self.tmx_data = carregar_tmx_individual(self.tipo)

        if self.tmx_data is not None:
            self.grid = []
            for y in range(SALA_ALTURA_TILES):
                linha = []
                for x in range(SALA_LARGURA_TILES):
                    tile_logico = 0
                    for layer_idx, layer in enumerate(self.tmx_data.layers):
                        if not isinstance(layer, pytmx.TiledTileLayer):
                            continue
                        
                        # IGNORA COMPLETAMENTE camadas de fundo ou estéticas pelo nome
                        nome_camada = layer.name.lower()
                        if "camada de blocos 1" in nome_camada or "fundo" in nome_camada or "background" in nome_camada:
                            continue
                        
                        gid = self.tmx_data.get_tile_gid(x, y, layer_idx)
                        
                        # Se houver um tile válido nas outras camadas (paredes, plataformas), gera colisão
                        if gid and gid > 0:
                            tile_logico = 1
                            break
                    linha.append(tile_logico)
                self.grid.append(linha)
        else:
            self.grid = [[1 if (y == 0 or y == SALA_ALTURA_TILES-1 or x == 0 or x == SALA_LARGURA_TILES-1) else 0 
                          for x in range(SALA_LARGURA_TILES)] for y in range(SALA_ALTURA_TILES)]

        deve_ter_portal = (
            self.tipo in (TipoSala.INICIO, TipoSala.LOJA, TipoSala.TESOURO, TipoSala.SAIDA)
            or (self.tipo == TipoSala.COMBATE and random.random() < 0.35)
        )

        if deve_ter_portal:
            tx = SALA_LARGURA_TILES // 2 - 1
            ty = SALA_ALTURA_TILES - 2
            if ty < len(self.grid) and tx < len(self.grid[ty]):
                self.grid[ty][tx] = 6
                self.tem_portal = True
                self.pos_portal = (tx, ty)

    def aplicar_conexoes(self):
        meio_x = SALA_LARGURA_TILES // 2

        if 'N' in self.conexoes:
            for x in range(meio_x - 2, meio_x + 2):
                self.grid[0][x] = 0
            for y in range(1, SALA_ALTURA_TILES - 1):
                self.grid[y][meio_x] = 3

        if 'S' in self.conexoes:
            for x in range(meio_x - 2, meio_x + 2):
                self.grid[SALA_ALTURA_TILES - 1][x] = 0
            for y in range(4, SALA_ALTURA_TILES):
                self.grid[y][meio_x] = 3

        if 'O' in self.conexoes:
            for y in range(SALA_ALTURA_TILES - 5, SALA_ALTURA_TILES - 1):
                self.grid[y][0] = 0

        if 'L' in self.conexoes:
            for y in range(SALA_ALTURA_TILES - 5, SALA_ALTURA_TILES - 1):
                self.grid[y][SALA_LARGURA_TILES - 1] = 0


class GeradorMapaDeadCells:
    def __init__(self, num_salas_principais=30, qtd_ramificacoes=18):
        self.num_salas_principais = num_salas_principais
        self.qtd_ramificacoes = qtd_ramificacoes
        self.salas = {}

    def gerar(self):
        while True:
            self.salas.clear()
            if self._tentar_gerar_layout() and self._validar_caminho_ate_saida():
                for sala in self.salas.values():
                    sala.aplicar_conexoes()
                return self.salas

    def _pode_posicionar(self, nx, ny, origem_x, origem_y):
        if (nx, ny) in self.salas:
            return False
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1)]:
            viz = (nx + dx, ny + dy)
            if viz in self.salas and viz != (origem_x, origem_y):
                return False
        return True

    def _tentar_gerar_layout(self):
        direcoes = {'L': (1, 0, 'O'), 'O': (-1, 0, 'L'), 'S': (0, 1, 'N'), 'N': (0, -1, 'S')}
        self.salas[(0, 0)] = Sala(0, 0, TipoSala.INICIO)
        pilha_caminho = [(0, 0)]
        direcao_atual = 'L'
        passos_na_direcao = 0

        while len(pilha_caminho) < self.num_salas_principais:
            cx, cy = pilha_caminho[-1]
            if direcao_atual in ('N', 'S') and passos_na_direcao >= 2:
                direcao_atual = random.choice(['L', 'L', 'O'])
                passos_na_direcao = 0
            elif direcao_atual in ('L', 'O') and passos_na_direcao >= random.randint(3, 6):
                direcao_atual = random.choice(['S', 'S', 'N'])
                passos_na_direcao = 0

            ordem_tentativa = [direcao_atual] + [d for d in ['L', 'O', 'S', 'N'] if d != direcao_atual]
            avancou = False

            for d in ordem_tentativa:
                dx, dy, oposta = direcoes[d]
                nx, ny = cx + dx, cy + dy
                if self._pode_posicionar(nx, ny, cx, cy):
                    eh_ultima = (len(pilha_caminho) == self.num_salas_principais - 1)
                    tipo = TipoSala.SAIDA if eh_ultima else TipoSala.COMBATE
                    nova_sala = Sala(nx, ny, tipo)
                    self.salas[(cx, cy)].conexoes.add(d)
                    nova_sala.conexoes.add(oposta)
                    self.salas[(nx, ny)] = nova_sala
                    pilha_caminho.append((nx, ny))
                    if d == direcao_atual:
                        passos_na_direcao += 1
                    else:
                        direcao_atual = d
                        passos_na_direcao = 1
                    avancou = True
                    break

            if not avancou:
                if len(pilha_caminho) > 1:
                    pilha_caminho.pop()
                    passos_na_direcao = 0
                else:
                    return False

        for i in range(self.qtd_ramificacoes):
            recompensa_final = TipoSala.TESOURO if i % 3 != 0 else TipoSala.LOJA
            tamanho_ala = random.choices([1, 2, 3, 4], weights=[2, 4, 3, 2])[0]
            candidatos = [pos for pos, s in self.salas.items() if s.tipo in (TipoSala.COMBATE, TipoSala.INICIO) and len(s.conexoes) <= 2]
            if not candidatos:
                continue
            random.shuffle(candidatos)

            for cx, cy in candidatos:
                dirs_iniciais = ['L', 'O', 'S', 'N']
                random.shuffle(dirs_iniciais)
                dir_galho = None
                for d in dirs_iniciais:
                    dx, dy, _ = direcoes[d]
                    if self._pode_posicionar(cx + dx, cy + dy, cx, cy):
                        dir_galho = d
                        break
                if not dir_galho:
                    continue

                atual_x, atual_y = cx, cy
                criou_alguma = False
                for passo in range(tamanho_ala):
                    if passo == 1 and dir_galho in ('N', 'S'):
                        dir_galho = random.choice(['L', 'O'])
                    dx, dy, oposta = direcoes[dir_galho]
                    nx, ny = atual_x + dx, atual_y + dy
                    if self._pode_posicionar(nx, ny, atual_x, atual_y):
                        eh_ponta = (passo == tamanho_ala - 1)
                        tipo_nova = recompensa_final if eh_ponta else TipoSala.COMBATE
                        nova_sala = Sala(nx, ny, tipo_nova)
                        self.salas[(atual_x, atual_y)].conexoes.add(dir_galho)
                        nova_sala.conexoes.add(oposta)
                        self.salas[(nx, ny)] = nova_sala
                        atual_x, atual_y = nx, ny
                        criou_alguma = True
                    else:
                        if criou_alguma and (atual_x, atual_y) != (cx, cy):
                            self.salas[(atual_x, atual_y)].tipo = recompensa_final
                            self.salas[(atual_x, atual_y)].carregar_dados_sala()
                        break
                if criou_alguma:
                    break
        return True

    def _validar_caminho_ate_saida(self):
        direcoes_delta = {'L': (1, 0), 'O': (-1, 0), 'S': (0, 1), 'N': (0, -1)}
        visitados = {(0, 0)}
        fila = [(0, 0)]
        while fila:
            cx, cy = fila.pop(0)
            sala_atual = self.salas[(cx, cy)]
            if sala_atual.tipo == TipoSala.SAIDA:
                return True
            for d in sala_atual.conexoes:
                dx, dy = direcoes_delta[d]
                vizinho = (cx + dx, cy + dy)
                if vizinho in self.salas and vizinho not in visitados:
                    visitados.add(vizinho)
                    fila.append(vizinho)
        return False


class Jogador:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, int(TILE_SIZE * 0.7), int(TILE_SIZE * 1.3))
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.velocidade = 5.5
        self.forca_pulo = -11.5
        self.gravidade = 0.55
        self.no_chao = False
        self.pulos_restantes = 2
        self.na_escada = False
        self.baus_coletados = 0

    def pular(self):
        if self.na_escada:
            self.na_escada = False
            self.vel_y = self.forca_pulo
            self.pulos_restantes = 1
        elif self.pulos_restantes > 0:
            self.vel_y = self.forca_pulo
            self.pulos_restantes -= 1
            self.no_chao = False

    def sala_atual_coord(self):
        sala_largura_px = SALA_LARGURA_TILES * TILE_SIZE
        sala_altura_px = SALA_ALTURA_TILES * TILE_SIZE
        return (int(self.rect.centerx // sala_largura_px), int(self.rect.centery // sala_altura_px))

    def obter_tiles_proximos(self, salas):
        sala_largura_px = SALA_LARGURA_TILES * TILE_SIZE
        sala_altura_px = SALA_ALTURA_TILES * TILE_SIZE
        gx_min = int((self.rect.left - TILE_SIZE) // sala_largura_px)
        gx_max = int((self.rect.right + TILE_SIZE) // sala_largura_px)
        gy_min = int((self.rect.top - TILE_SIZE) // sala_altura_px)
        gy_max = int((self.rect.bottom + TILE_SIZE) // sala_altura_px)

        tiles = []
        for gx in range(gx_min, gx_max + 1):
            for gy in range(gy_min, gy_max + 1):
                sala = salas.get((gx, gy))
                if not sala:
                    continue
                base_x = gx * sala_largura_px
                base_y = gy * sala_altura_px
                tx_min = max(0, int((self.rect.left - base_x) // TILE_SIZE) - 1)
                tx_max = min(SALA_LARGURA_TILES - 1, int((self.rect.right - base_x) // TILE_SIZE) + 1)
                ty_min = max(0, int((self.rect.top - base_y) // TILE_SIZE) - 1)
                ty_max = min(SALA_ALTURA_TILES - 1, int((self.rect.bottom - base_y) // TILE_SIZE) + 1)

                for ty in range(ty_min, ty_max + 1):
                    for tx in range(tx_min, tx_max + 1):
                        tipo = sala.grid[ty][tx]
                        if tipo != 0:
                            rect = pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                            tiles.append((tipo, rect, sala, tx, ty))
        return tiles

    def atualizar(self, salas, teclas):
        self.vel_x = 0
        if teclas[pygame.K_a] or teclas[pygame.K_LEFT]:
            self.vel_x = -self.velocidade
        if teclas[pygame.K_d] or teclas[pygame.K_RIGHT]:
            self.vel_x = self.velocidade

        self.rect.x += int(self.vel_x)
        tiles = self.obter_tiles_proximos(salas)

        tocando_escada = False
        for tipo, tile_rect, sala, tx, ty in tiles:
            if tipo == 1 and self.rect.colliderect(tile_rect):
                if self.vel_x > 0:
                    self.rect.right = tile_rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile_rect.right
            elif tipo == 3 and self.rect.colliderect(tile_rect):
                tocando_escada = True
            elif tipo == 5 and self.rect.colliderect(tile_rect):
                sala.grid[ty][tx] = 0
                self.baus_coletados += 1

        subindo = teclas[pygame.K_w] or teclas[pygame.K_UP]
        descendo = teclas[pygame.K_s] or teclas[pygame.K_DOWN]

        if tocando_escada and (subindo or descendo):
            self.na_escada = True
            self.pulos_restantes = 2
        elif not tocando_escada:
            self.na_escada = False

        if self.na_escada:
            self.vel_y = 0
            if subindo:
                self.vel_y = -4.5
            elif descendo:
                self.vel_y = 4.5
        else:
            self.vel_y = min(self.vel_y + self.gravidade, 15.0)

        fundo_anterior = self.rect.bottom
        self.rect.y += int(self.vel_y)
        self.no_chao = False

        tiles = self.obter_tiles_proximos(salas)
        for tipo, tile_rect, _, _, _ in tiles:
            if tipo == 1 and self.rect.colliderect(tile_rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile_rect.top
                    self.vel_y = 0
                    self.no_chao = True
                    self.pulos_restantes = 2
                elif self.vel_y < 0:
                    self.rect.top = tile_rect.bottom
                    self.vel_y = 0
            elif tipo == 2 and self.vel_y > 0 and not descendo:
                plat_rect = pygame.Rect(tile_rect.x, tile_rect.y, TILE_SIZE, TILE_SIZE // 3)
                if self.rect.colliderect(plat_rect) and fundo_anterior <= plat_rect.top + 6:
                    self.rect.bottom = plat_rect.top
                    self.vel_y = 0
                    self.no_chao = True
                    self.pulos_restantes = 2

        coord_atual = self.sala_atual_coord()
        if coord_atual in salas:
            salas[coord_atual].descoberta = True


def desenhar_mundo(tela, salas, jogador, cam_x, cam_y, fonte):
    cores_tipo = {
        TipoSala.INICIO: COR_INICIO,
        TipoSala.COMBATE: COR_COMBATE,
        TipoSala.TESOURO: COR_TESOURO,
        TipoSala.LOJA: COR_LOJA,
        TipoSala.SAIDA: COR_SAIDA,
    }

    for (gx, gy), sala in salas.items():
        base_px = gx * SALA_LARGURA_TILES * TILE_SIZE - cam_x
        base_py = gy * SALA_ALTURA_TILES * TILE_SIZE - cam_y

        if (base_px + SALA_LARGURA_TILES * TILE_SIZE < 0 or base_px > LARGURA_TELA or
                base_py + SALA_ALTURA_TILES * TILE_SIZE < 0 or base_py > ALTURA_TELA):
            continue

        fundo_rect = pygame.Rect(base_px, base_py, SALA_LARGURA_TILES * TILE_SIZE, SALA_ALTURA_TILES * TILE_SIZE)
        cor_tint = cores_tipo[sala.tipo]
        pygame.draw.rect(tela, (cor_tint[0] // 6, cor_tint[1] // 6, cor_tint[2] // 6), fundo_rect)

        # Renderização correta por camadas usando o pytmx
        if sala.tmx_data is not None:
            for layer_idx, layer in enumerate(sala.tmx_data.layers):
                if hasattr(layer, 'data'):
                    for y in range(sala.tmx_data.height):
                        for x in range(sala.tmx_data.width):
                            img_tile = sala.tmx_data.get_tile_image(x, y, layer_idx)
                            if img_tile:
                                tela.blit(img_tile, (base_px + x * TILE_SIZE, base_py + y * TILE_SIZE))
        else:
            for y in range(len(sala.grid)):
                for x in range(len(sala.grid[y])):
                    tile = sala.grid[y][x]
                    if tile == 0:
                        continue
                    rect = pygame.Rect(base_px + x * TILE_SIZE, base_py + y * TILE_SIZE, TILE_SIZE, TILE_SIZE)
                    if tile == 1:
                        pygame.draw.rect(tela, COR_PAREDE, rect)
                    elif tile == 2:
                        pygame.draw.rect(tela, COR_PLATAFORMA, (rect.x, rect.y, TILE_SIZE, TILE_SIZE // 3))
                    elif tile == 3:
                        pygame.draw.rect(tela, COR_ESCADA, (rect.x + 6, rect.y, TILE_SIZE - 12, TILE_SIZE))
                    elif tile == 4:
                        pygame.draw.rect(tela, COR_INIMIGO, (rect.x + 3, rect.y + 3, TILE_SIZE - 6, TILE_SIZE - 3))
                    elif tile == 5:
                        pygame.draw.rect(tela, COR_BAU, (rect.x + 3, rect.y + 8, TILE_SIZE - 6, TILE_SIZE - 8))
                    elif tile == 6:
                        pygame.draw.rect(tela, COR_PORTAL, (rect.x + 2, rect.y - 8, TILE_SIZE - 4, TILE_SIZE + 8), border_radius=4)

        label = fonte.render(sala.tipo.name, True, cor_tint)
        tela.blit(label, (base_px + 14, base_py + 12))

    jogador_tela = pygame.Rect(jogador.rect.x - cam_x, jogador.rect.y - cam_y, jogador.rect.width, jogador.rect.height)
    pygame.draw.rect(tela, COR_JOGADOR, jogador_tela, border_radius=3)


def desenhar_minimapa(tela, salas, jogador, mostrar_tudo, fonte_mini):
    cores_tipo = {
        TipoSala.INICIO: COR_INICIO,
        TipoSala.COMBATE: COR_COMBATE,
        TipoSala.TESOURO: COR_TESOURO,
        TipoSala.LOJA: COR_LOJA,
        TipoSala.SAIDA: COR_SAIDA,
    }

    painel_w, painel_h = 420, 220
    painel_x = LARGURA_TELA - painel_w - 20
    painel_y = 20

    superficie_mini = pygame.Surface((painel_w, painel_h), pygame.SRCALPHA)
    superficie_mini.fill((12, 14, 20, 225))
    pygame.draw.rect(superficie_mini, (70, 78, 100, 255), (0, 0, painel_w, painel_h), width=2, border_radius=6)

    cel_w, cel_h, espaco = 16, 8, 4
    jx, jy = jogador.sala_atual_coord()
    centro_x = painel_w // 2 - cel_w // 2
    centro_y = painel_h // 2 - cel_h // 2 + 8
    rects_portais = {}

    for (gx, gy), sala in salas.items():
        if not mostrar_tudo and not sala.descoberta:
            continue
        rx = centro_x + (gx - jx) * (cel_w + espaco)
        ry = centro_y + (gy - jy) * (cel_h + espaco)
        if rx < -cel_w or rx > painel_w or ry < 26 or ry > painel_h - 6:
            continue

        cor = cores_tipo[sala.tipo]
        if not sala.descoberta:
            cor = (cor[0] // 2, cor[1] // 2, cor[2] // 2)

        if 'L' in sala.conexoes:
            pygame.draw.rect(superficie_mini, (160, 170, 190), (rx + cel_w, ry + cel_h // 2 - 2, espaco, 4))
        if 'S' in sala.conexoes:
            pygame.draw.rect(superficie_mini, (160, 170, 190), (rx + cel_w // 2 - 2, ry + cel_h, 4, espaco))

        pygame.draw.rect(superficie_mini, cor, (rx, ry, cel_w, cel_h), border_radius=2)
        if sala.tem_portal and (sala.descoberta or mostrar_tudo):
            pygame.draw.circle(superficie_mini, COR_PORTAL, (rx + cel_w // 2, ry + cel_h // 2), 3)
            rects_portais[(gx, gy)] = pygame.Rect(painel_x + rx - 3, painel_y + ry - 3, cel_w + 6, cel_h + 6)
        if (gx, gy) == (jx, jy):
            pygame.draw.rect(superficie_mini, (255, 255, 255), (rx - 2, ry - 2, cel_w + 4, cel_h + 4), width=1, border_radius=3)

    superficie_mini.blit(fonte_mini.render("MAPA COMPLETO [M] | CLIQUE P/ TELEPORTAR", True, COR_TEXTO), (10, 8))
    tela.blit(superficie_mini, (painel_x, painel_y))
    return rects_portais


def teletransportar_jogador(jogador, salas, coord_destino):
    sala = salas.get(coord_destino)
    if not sala or not sala.tem_portal or not sala.pos_portal:
        return False
    tx, ty = sala.pos_portal
    base_x = coord_destino[0] * SALA_LARGURA_TILES * TILE_SIZE
    base_y = coord_destino[1] * SALA_ALTURA_TILES * TILE_SIZE
    jogador.rect.centerx = base_x + tx * TILE_SIZE + TILE_SIZE // 2
    jogador.rect.bottom = base_y + (ty + 1) * TILE_SIZE
    jogador.vel_x = 0
    jogador.vel_y = 0
    jogador.na_escada = False
    sala.descoberta = True
    return True


def main():
    pygame.init()
    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
    pygame.display.set_caption("Dead Cells - Fundo Estético Sem Colisão")
    clock = pygame.time.Clock()
    
    fonte = pygame.font.Font(None, 20)
    fonte_ui = pygame.font.Font(None, 24)
    fonte_mini = pygame.font.Font(None, 18)

    gerador = GeradorMapaDeadCells(num_salas_principais=30, qtd_ramificacoes=20)
    salas = gerador.gerar()

    spawn_x = (SALA_LARGURA_TILES // 2) * TILE_SIZE
    spawn_y = (SALA_ALTURA_TILES - 4) * TILE_SIZE
    jogador = Jogador(spawn_x, spawn_y)

    cam_x = jogador.rect.centerx - LARGURA_TELA // 2
    cam_y = jogador.rect.centery - ALTURA_TELA // 2

    mostrar_mapa_completo = False
    rects_portais = {}
    rodando = True

    while rodando:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                rodando = False
            elif evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:
                    jogador.pular()
                elif evento.key == pygame.K_m:
                    mostrar_mapa_completo = not mostrar_mapa_completo
                elif evento.key == pygame.K_r:
                    salas = gerador.gerar()
                    jogador = Jogador(spawn_x, spawn_y)
            elif evento.type == pygame.MOUSEBUTTONDOWN and evento.button == 1:
                for coord_sala, rect_portal in rects_portais.items():
                    if rect_portal.collidepoint(evento.pos):
                        if teletransportar_jogador(jogador, salas, coord_sala):
                            cam_x = jogador.rect.centerx - LARGURA_TELA // 2
                            cam_y = jogador.rect.centery - ALTURA_TELA // 2
                        break

        teclas = pygame.key.get_pressed()
        jogador.atualizar(salas, teclas)

        alvo_cam_x = jogador.rect.centerx - LARGURA_TELA // 2
        alvo_cam_y = jogador.rect.centery - ALTURA_TELA // 2
        cam_x += (alvo_cam_x - cam_x) * 0.12
        cam_y += (alvo_cam_y - cam_y) * 0.12

        tela.fill(COR_FUNDO)
        desenhar_mundo(tela, salas, jogador, int(cam_x), int(cam_y), fonte)
        rects_portais = desenhar_minimapa(tela, salas, jogador, mostrar_mapa_completo, fonte_mini)

        hud_controles = fonte_ui.render("[A/D] Mover | [ESPAÇO] Pulo | [W/S] Escadas | [R] Novo Mapa", True, COR_TEXTO)
        hud_status = fonte_ui.render(f"Baús Coletados: {jogador.baus_coletados}", True, COR_BAU)
        tela.blit(hud_controles, (20, 20))
        tela.blit(hud_status, (20, 48))

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()