import pygame
from config import TILE_SIZE, SALA_LARGURA_TILES, SALA_ALTURA_TILES,COR_JOGADOR

from enum import Enum

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from scene import Scene
    
from sword import Sword

"""
    @todo: adicionar animações e sprites para o jogador
    @todo: adicionar combate ao jogador
    @todo: adicionar sistema de status ao jogador (vida, stamina, etc)
"""

class PlayerStates(Enum):
    IDLE      = 0
    WALKING   = 1
    RUNNING   = 2
    DAMAGED   = 3
    ATTACKING = 4
    JUMPING   = 5
    FALLING   = 6
    CLIMBING  = 7

class Player:
    def __init__(self, x, y):
        
        self.rect = pygame.Rect(x, y, int(TILE_SIZE * 0.7), int(TILE_SIZE * 1.3))
        
        self.pos_x = float(x)
        self.pos_y = float(y)
        
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.last_dir_x = 1  # Última direção horizontal do jogador (1 para direita, -1 para esquerda)
        
        self.velocidade = 300
        
        self.forca_pulo = -690.0
        self.gravidade = 1980.0
        self.vel_terminal = 900.5
        self.vel_escada = 270.0
        
        self.no_chao = False
        self.pulos_restantes = 2
        
        self.na_escada = False
        self.baus_coletados = 0
        self.estado = PlayerStates.IDLE
        
        self.keydown = None
        self.mouseDown = 0
        
        self.scene: Scene|None = None  # Referência à cena atual, será definida externamente
        
        
        self.sword = Sword(self, x, y, 32*0.7, 32*1.3, 0.4)  # Cria a espada com referência ao jogador
        self.atacando = False  # Variável para controlar se o jogador está atacando
        

    def pular(self,dt):
        if self.na_escada:
            self.na_escada = False
            self.vel_y = self.forca_pulo
            self.pulos_restantes = 1
        elif self.pulos_restantes > 0:
            self.vel_y = self.forca_pulo
            self.pulos_restantes -= 1
            self.no_chao = False
            
    def take_damage(self, amount):
        # Implementar lógica de redução de vida do jogador
        pass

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

    def atualizar(self,dt:float, salas):
        
        if self.scene is not None:
            self.sword.others = self.scene.entidades  # Atualiza a lista de outros jogadores ou inimigos na cena
        if self.sword:
            self.sword.atualizar(dt)
        self.vel_x = 0
        
        if self.keydown == pygame.K_SPACE:
            self.pular(dt)
        elif self.keydown == pygame.K_f:
            self.sword.Atk()  # Ativa o ataque da espada
            self.estado = PlayerStates.ATTACKING
            
        
        
        teclas = pygame.key.get_pressed()
        #(-1,0,1)(    [0|1]         or           [0|1]       ) - (        [0|1]      or          [0|1]       )
        #dir_x=                  (1 or 0)                      -                  (1 or 0)
        dir_x = (teclas[pygame.K_d] or teclas[pygame.K_RIGHT]) - (teclas[pygame.K_a] or teclas[pygame.K_LEFT])
        
        self.vel_x = dir_x * self.velocidade
        
        if dir_x != 0:
            self.estado = PlayerStates.WALKING
            self.last_dir_x = dir_x
        
        
        match self.estado:
            case PlayerStates.IDLE:
                if dir_x != 0:
                    self.estado = PlayerStates.WALKING
            case PlayerStates.WALKING:
                if dir_x == 0:
                    self.estado = PlayerStates.IDLE
            case PlayerStates.ATTACKING:
                if not self.sword.ativo:
                    self.estado = PlayerStates.IDLE
            case PlayerStates.JUMPING:
                if self.vel_y > 0:
                    self.estado = PlayerStates.FALLING
            case _:
                pass
            
        
        self.pos_x += self.vel_x * dt
        self.rect.x = int(self.pos_x)
        tiles = self.obter_tiles_proximos(salas)

        tocando_escada = False
        
        for tipo, tile_rect, sala, tx, ty in tiles:
            if tipo == 1 and self.rect.colliderect(tile_rect):
                if self.vel_x > 0:
                    self.rect.right = tile_rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile_rect.right
                self.pos_x = float(self.rect.x)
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
                self.vel_y = -self.vel_escada
            elif descendo:
                self.vel_y = self.vel_escada
        else:
            self.vel_y = min(self.vel_y + self.gravidade * dt, self.vel_terminal)

        fundo_anterior = self.rect.bottom
        self.pos_y += self.vel_y * dt
        self.rect.y = int(self.pos_y)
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
                self.pos_y = float(self.rect.y) #sicroniza a posição vertical com o retângulo após a colisão
            elif tipo == 2 and self.vel_y > 0 and not descendo:
                plat_rect = pygame.Rect(tile_rect.x, tile_rect.y, TILE_SIZE, TILE_SIZE // 3)
                if self.rect.colliderect(plat_rect) and fundo_anterior <= plat_rect.top + 6:
                    self.rect.bottom = plat_rect.top
                    self.vel_y = 0
                    self.no_chao = True
                    self.pulos_restantes = 2
                    self.pos_y = float(self.rect.y) #sicroniza a posição vertical com o retângulo após a colisão

        coord_atual = self.sala_atual_coord()
        if coord_atual in salas:
            salas[coord_atual].descoberta = True

    def draw(self, tela, cam_x=0, cam_y=0):
        # entidade_tela = pygame.Rect(entidade.rect.x - cam_x, entidade.rect.y - cam_y, entidade.rect.width, entidade.rect.height)
        
        rect_tela = pygame.Rect(self.rect.x - cam_x, self.rect.y - cam_y, self.rect.width, self.rect.height)
        pygame.draw.rect(tela, COR_JOGADOR, rect_tela, border_radius=3)  # Desenha o jogador como um retângulo azul
        
        if self.sword:
            self.sword.desenhar(tela,cam_x, cam_y)  # Desenha a espada, se existir
