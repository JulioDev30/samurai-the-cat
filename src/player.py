import pygame
from config import *
from config import SALA_LARGURA_TILES, SALA_ALTURA_TILES, TILE_SIZE

from enum import Enum

from typing import TYPE_CHECKING

from arte_e_animacao.Animation import Animation

if TYPE_CHECKING:
    from scene import Scene
    
from combat.sword import Sword

import colisao

"""
    @todo: adicionar sistema de status ao jogador (vida [x] stamina [ ] )
    @todo: testar a realocação da funçao de obter_tiles_proximos para o arquivo de colisao.py, e ver se funciona corretamente,depois remover a função do player.py
"""

import arte_e_animacao.spritesheet as spritesheet

class PlayerStates(Enum):
    IDLE      = 0
    INIT_WALKING = 1
    WALKING   = 2
    RUNNING   = 3
    DAMAGED   = 4
    ATTACKING = 5
    JUMPING   = 6
    FALLING   = 7
    CLIMBING  = 8

class Player:
    def __init__(self, x, y):

        self.vida_maxima = 100
        self.vida = 100
        self.bonus_dano = 0
        self.moedas = 0
        self.manekinekos = 0
        self.nigiris = 0
        self.tem_tocha = False
        self.aneis = []
        self.width = 64
        self.width_atk = 76
        self.height = 85
        self.height_atk = 85
        self.last_width = self.width
        self.last_height = self.height

        self.scale = 0.7  # Escala para reduzir o tamanho do sprite

        self.c_width = 40
        self.c_height = 65
        self.c_offset_x = 0
        self.c_offset_y = 0

        self.rect = pygame.Rect(x + self.c_offset_x, y + self.c_offset_y, self.c_width * self.scale, self.c_height * self.scale)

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
        self.pulos_restantes_max = 2
        
        self.na_escada = False
        self.baus_coletados = 0
        self.estado = PlayerStates.IDLE

        self.keydown = None
        self.mouseDown = 0

        #Cuida do player e sua movimentação na cutscene
        self.em_cutscene = False
        self.dir_cutscene = 0  # -1 esquerda, 0 parado, 1 direita
        
        self.scene: Scene|None = None  # Referência à cena atual, será definida externamente

        sprite_sheet = spritesheet.Spritesheet("assets/sprites/player/spritesheet_meowsashi.png")
        self.sprite = sprite_sheet.get_scaled_image(0, 0, self.width, self.height, self.scale)
        sprite_sheet_atk = spritesheet.Spritesheet("assets/sprites/player/spritesheet_meowsashi_atk.png")
        sprite_sheet_escada = spritesheet.Spritesheet("assets/sprites/player/spritesheet_meowsashi_escada.png")
        
        self.vivo = True  # Estado de vida do jogador, inicialmente vivo
        
    
        self.anchor = spritesheet.Anchor.BOTTOM_CENTER
        spritesheet.set_rect_anchor(self.rect, (x, y), self.anchor)

        # IMPORTANTE: Atualiza pos_x e pos_y com o novo topleft calculado pela âncora
        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)

        self.animations = {
            "idle": Animation(sprite_sheet.get_animation_frames(0, 0, self.width, self.height, 1, self.scale), frame_duration=0.1),
            "init_walking_left": Animation(sprite_sheet.get_flipped_animation_frames(64, 0, self.width, self.height, 3, self.scale), frame_duration=0.1),
            "walking_left": Animation(sprite_sheet.get_flipped_animation_frames(64*3, 0, self.width, self.height, 5, self.scale), frame_duration=0.1),
            "init_walking_right": Animation(sprite_sheet.get_animation_frames(64, 0, self.width, self.height, 3, self.scale), frame_duration=0.1),
            "walking_right": Animation(sprite_sheet.get_animation_frames(64*3, 0, self.width, self.height, 5, self.scale), frame_duration=0.1),
            "jumping": Animation(sprite_sheet.get_animation_frames(64*2, 85, self.width, self.height, 3, self.scale), frame_duration=0.2,loop=False),
            "jumping_walking_left": Animation(sprite_sheet.get_flipped_animation_frames(0, 85*2, self.width, self.height, 3, self.scale), frame_duration=0.2,loop=False),
            "jumping_walking_right": Animation(sprite_sheet.get_animation_frames(0, 85*2, self.width, self.height, 3, self.scale), frame_duration=0.2,loop=False),
            "attacking_left": Animation(sprite_sheet_atk.get_flipped_animation_frames(0, 85, self.width_atk, self.height_atk, 5, self.scale), frame_duration=0.1),
            "attacking": Animation(sprite_sheet_atk.get_animation_frames(0, 85, self.width_atk, self.height_atk, 5, self.scale), frame_duration=0.1),
            "climbing": Animation(sprite_sheet_escada.get_animation_frames(0, 0, self.width, self.height, 4, self.scale), frame_duration=0.1),
            "inverted_climbing": Animation(sprite_sheet_escada.get_flipped_animation_frames(0, 85, self.width, self.height, 4, self.scale), frame_duration=0.1)
        }
        
        self.tempo_inicio_andar = 0.0
        self.direcao_animacao = "right"
        
        self.current_animation = self.animations["idle"]

        self.image_rect = spritesheet.align_image_to_collision(self.sprite, self.rect, self.anchor)
        self.sword = Sword(self, x, y, self.c_width - 30, self.c_height, 0.4)
        self.atacando = False

    def resetar_posicao(self, x, y):
        self.pos_x = float(x)
        self.pos_y = float(y)
        spritesheet.set_rect_anchor(self.rect, (x, y), self.anchor)
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.no_chao = False
        self.pulos_restantes = self.pulos_restantes_max
        self.na_escada = False
        self.estado = PlayerStates.IDLE
        self.image_rect = spritesheet.align_image_to_collision(self.sprite, self.rect, self.anchor)

    def pular(self, dt):
        if self.na_escada:
            self.na_escada = False
            self.pulos_restantes = 1
            if self.scene and self.scene.sfx:
                self.scene.sfx.tocar_pulo()
        elif self.pulos_restantes > 0:
            self.pulos_restantes -= 1
            if self.scene:
                if self.scene.sfx:
                    print("tocando som de pulo")
                    self.scene.sfx.tocar_pulo()
                else:
                    print("sfx não definido na cena")
        else:
            return False

        self.vel_y = self.forca_pulo
        self.no_chao = False
        self.estado = PlayerStates.JUMPING
        return True
            
    def take_damage(self, amount):
        if not self.vivo:
            return
        self.vida -= amount
        if self.vida <= 0:
            self.vida = 0
            self.vivo = False
            if self.scene:
                self.scene.morte = True


    def sala_atual_coord(self):
        sala_largura_px = SALA_LARGURA_TILES * TILE_SIZE
        sala_altura_px = SALA_ALTURA_TILES * TILE_SIZE
        return (int(self.rect.centerx // sala_largura_px), int(self.rect.centery // sala_altura_px))
    ## movido para colisao.py
    # def obter_tiles_proximos(self, salas):
    #     sala_largura_px = SALA_LARGURA_TILES * TILE_SIZE
    #     sala_altura_px = SALA_ALTURA_TILES * TILE_SIZE
        
    #     gx_min = int((self.rect.left - TILE_SIZE) // sala_largura_px)
    #     gx_max = int((self.rect.right + TILE_SIZE) // sala_largura_px)
    #     gy_min = int((self.rect.top - TILE_SIZE) // sala_altura_px)
    #     gy_max = int((self.rect.bottom + TILE_SIZE) // sala_altura_px)

    #     tiles = []
    #     for gx in range(gx_min, gx_max + 1):
    #         for gy in range(gy_min, gy_max + 1):
    #             if TYPE_CHECKING:
    #                 from sala import Sala #serve somente para o intelisense do python, sem impacto no codigo
    #             sala: Sala = salas.get((gx, gy))
    #             if not sala:
    #                 continue
    #             base_x = gx * sala_largura_px
    #             base_y = gy * sala_altura_px
    #             tx_min = max(0, int((self.rect.left - base_x) // TILE_SIZE) - 1)
    #             tx_max = min(SALA_LARGURA_TILES - 1, int((self.rect.right - base_x) // TILE_SIZE) + 1)
    #             ty_min = max(0, int((self.rect.top - base_y) // TILE_SIZE) - 1)
    #             ty_max = min(SALA_ALTURA_TILES - 1, int((self.rect.bottom - base_y) // TILE_SIZE) + 1)

    #             for ty in range(ty_min, ty_max + 1):
    #                 for tx in range(tx_min, tx_max + 1):
    #                     tipo = sala.grid[ty][tx]
    #                     T_especiais = sala.tiles_especiais
                        
    #                     if tipo not in T_especiais["todos"]:
    #                         rect = pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE, TILE_SIZE, TILE_SIZE)
    #                         tiles.append((tipo, rect, sala, tx, ty))
    #                     elif tipo in T_especiais["escada"]:
    #                         rect = pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE, TILE_SIZE, TILE_SIZE)
    #                         tiles.append((tipo, rect, sala, tx, ty))
    #                     elif tipo in T_especiais["espinho"]:
    #                         rect = pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE, TILE_SIZE, TILE_SIZE // 3)
    #                         tiles.append((tipo, rect, sala, tx, ty))
    #                     elif tipo in T_especiais["meio_solidos"]:
    #                         rect = pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE, TILE_SIZE, TILE_SIZE // 2)
    #                         tiles.append((tipo, rect, sala, tx, ty))
    #                     elif tipo in T_especiais["meio_solidos_inverso"]:
    #                         rect = pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE // 2, TILE_SIZE, TILE_SIZE // 2)
    #                         tiles.append((tipo, rect, sala, tx, ty))
            
                                
    #     return tiles

    tilesnaotratados = set()  # Conjunto para armazenar os tipos de tiles não tratados
    def atualizar(self, dt: float):
        # Evita ficar alterando o tamanho do retângulo do jogador a cada frame, o que poderia causar problemas de colisão
        if self.scene is None:
            return

        if self.scene.Imortal_debug:
            self.vida = 100
        self.sword.others = self.scene.entidades  # type: ignore

        if self.sword:
            self.sword.atualizar(dt)
        self.vel_x = 0

        if self.scene and self.scene.Infinite_jump_debug:
            self.pulos_restantes = self.pulos_restantes_max  # Permite pular infinitamente se o debug estiver ativado

        teclas = pygame.key.get_pressed()
        dir_x = (teclas[pygame.K_d] or teclas[pygame.K_RIGHT]) - (teclas[pygame.K_a] or teclas[pygame.K_LEFT])

        pulou_agora = False

        if self.em_cutscene:
            dir_x = self.dir_cutscene
        else:
            if self.keydown == pygame.K_SPACE:
                pulou_agora = self.pular(dt)
                if pulou_agora and self.na_escada:
                    self.na_escada = False
            elif self.keydown == pygame.K_f or self.mouseDown == 1:
                self.sword.Atk()
                self.estado = PlayerStates.ATTACKING
                if self.scene and self.scene.sfx:
                    print("tocando som de espada")
                    self.scene.sfx.tocar_espada()

        subindo = teclas[pygame.K_w] or teclas[pygame.K_UP]
        descendo = teclas[pygame.K_s] or teclas[pygame.K_DOWN]

        self.vel_x = dir_x * self.velocidade

        if dir_x != 0:
            self.last_dir_x = dir_x


        

        # Sincroniza estado da escada com a máquina de estados
        if self.na_escada:
            self.estado = PlayerStates.CLIMBING
        elif self.estado == PlayerStates.CLIMBING:
            self.estado = PlayerStates.IDLE if self.no_chao else PlayerStates.FALLING

        # Garante que animações fora da escada não fiquem pausadas
        self.current_animation.paused = False

        match self.estado:
            case PlayerStates.CLIMBING:
                if subindo:
                    nova_animacao = self.animations["climbing"]
                    if self.current_animation is not nova_animacao:
                        self.current_animation = nova_animacao
                        self.current_animation.reset()
                    self.current_animation.paused = False
                elif descendo:
                    nova_animacao = self.animations["inverted_climbing"]
                    if self.current_animation is not nova_animacao:
                        self.current_animation = nova_animacao
                        self.current_animation.reset()
                    self.current_animation.paused = False
                else:
                    if self.current_animation not in (self.animations["climbing"], self.animations["inverted_climbing"]):
                        self.current_animation = self.animations["climbing"]
                        self.current_animation.reset()
                    self.current_animation.paused = True

            case PlayerStates.IDLE:
                if dir_x == 0:
                    self.current_animation = self.animations["idle"]
                else:
                    self.direcao_animacao = "left" if dir_x < 0 else "right"
                    self.tempo_inicio_andar = 0.0

                    self.current_animation = self.animations[f"init_walking_{self.direcao_animacao}"]
                    self.current_animation.reset()
                    self.estado = PlayerStates.INIT_WALKING

            case PlayerStates.INIT_WALKING:
                if dir_x == 0:
                    self.estado = PlayerStates.IDLE
                    self.current_animation = self.animations["idle"]
                else:
                    self.tempo_inicio_andar += dt
                    self.direcao_animacao = "left" if dir_x < 0 else "right"

                    if self.tempo_inicio_andar >= 0.3:
                        self.estado = PlayerStates.WALKING
                        self.current_animation = self.animations[f"walking_{self.direcao_animacao}"]
                        self.current_animation.reset()
                    else:
                        self.current_animation = self.animations[f"init_walking_{self.direcao_animacao}"]

            case PlayerStates.WALKING:
                if dir_x == 0:
                    self.estado = PlayerStates.IDLE
                    self.current_animation = self.animations["idle"]
                else:
                    self.direcao_animacao = "left" if dir_x < 0 else "right"
                    self.current_animation = self.animations[f"walking_{self.direcao_animacao}"]

            case PlayerStates.ATTACKING:
                if not self.sword.ativo:
                    self.estado = PlayerStates.IDLE
                else:
                    if self.last_dir_x < 0:
                        self.current_animation = self.animations["attacking_left"]
                    else:
                        self.current_animation = self.animations["attacking"]

            case PlayerStates.JUMPING | PlayerStates.FALLING:
                if self.no_chao:
                    self.pulos_restantes = self.pulos_restantes_max

                    if dir_x == 0:
                        self.estado = PlayerStates.IDLE
                        nome_animacao = "idle"
                    else:
                        self.estado = PlayerStates.WALKING
                        nome_animacao = "walking_left" if dir_x < 0 else "walking_right"
                else:
                    if self.vel_y >= 0:
                        self.estado = PlayerStates.FALLING

                    if dir_x < 0:
                        nome_animacao = "jumping_walking_left"
                    elif dir_x > 0:
                        nome_animacao = "jumping_walking_right"
                    else:
                        nome_animacao = "jumping"

                nova_animacao = self.animations[nome_animacao]

                if pulou_agora or self.current_animation is not nova_animacao:
                    self.current_animation = nova_animacao
                    self.current_animation.reset()
            case _:
                pass

        # --- MOVIMENTO E COLISÃO HORIZONTAL (X) ---
        self.pos_x += self.vel_x * dt
        self.rect.x = int(self.pos_x)
        assert self.scene is not None
        tiles = colisao.obter_tiles_proximos(self, self.scene.salas)

        tocando_escada = False

        for tipo, tile_rect, sala, tx, ty in tiles:
            T_especiais = sala.tiles_especiais
            if tipo > 0 and tipo not in T_especiais["todos"] and self.rect.colliderect(tile_rect):
                if self.vel_x > 0:
                    self.rect.right = tile_rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile_rect.right
                self.pos_x = float(self.rect.x)

            elif (tipo in T_especiais["escada"]) and self.rect.colliderect(tile_rect):
                tocando_escada = True

            elif (tipo in T_especiais["espinho"]) and self.rect.colliderect(tile_rect):
                plat_rect = pygame.Rect(tile_rect.x, tile_rect.y, TILE_SIZE, TILE_SIZE // 3)
                if self.rect.colliderect(plat_rect):
                    self.rect.bottom = plat_rect.top
                    self.vel_y = self.forca_pulo
                    self.no_chao = True
                    self.pulos_restantes = self.pulos_restantes_max
                    self.pos_y = float(self.rect.y)
                    self.take_damage(1)

            elif self.rect.colliderect(tile_rect):
                if tipo not in self.tilesnaotratados:
                    self.tilesnaotratados.add(tipo)
                    print(f"Tile não tratado: {tipo}")

        # --- CONTROLE DE ENTRADA/SAÍDA DA ESCADA ---
        if tocando_escada and (subindo or descendo) and not pulou_agora:
            self.na_escada = True
            self.pulos_restantes = self.pulos_restantes_max
        elif not tocando_escada:
            self.na_escada = False

        if self.em_cutscene:
                    dir_x = self.dir_cutscene
        else:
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

        tiles = colisao.obter_tiles_proximos(self, self.scene.salas)
        for tipo, tile_rect, sala, tx, ty in tiles:
            T_especiais = sala.tiles_especiais
            if tipo > 0 and tipo not in T_especiais["todos"] and self.rect.colliderect(tile_rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile_rect.top
                    self.vel_y = 0
                    self.no_chao = True
                    self.pulos_restantes = self.pulos_restantes_max

                    if self.na_escada and descendo:
                        self.na_escada = False

                    if self.estado in (PlayerStates.JUMPING, PlayerStates.FALLING, PlayerStates.CLIMBING):
                        self.estado = PlayerStates.IDLE
                elif self.vel_y < 0:
                    self.rect.top = tile_rect.bottom
                    self.vel_y = 0

                self.pos_y = float(self.rect.y)

            # Topo da escada (plataforma semi-sólida)
            elif (tipo in T_especiais["escada"]) and self.vel_y > 0 and not descendo:
                plat_rect = pygame.Rect(tile_rect.x, tile_rect.y, TILE_SIZE, TILE_SIZE // 3)
                if self.rect.colliderect(plat_rect) and fundo_anterior <= plat_rect.top + 6:
                    self.rect.bottom = plat_rect.top
                    self.vel_y = 0
                    self.no_chao = True
                    if self.estado in (PlayerStates.JUMPING, PlayerStates.FALLING, PlayerStates.CLIMBING):
                        self.estado = PlayerStates.IDLE
                    self.pulos_restantes = self.pulos_restantes_max
                    self.pos_y = float(self.rect.y)

        coord_atual = self.sala_atual_coord()
        if coord_atual in self.scene.salas:
            self.scene.salas[coord_atual].descoberta = True

        # Atualiza a animação antes de alinhar o rect visual
        self.current_animation.update(dt)
        self.sprite = self.current_animation.get_current_frame()

        self.image_rect = spritesheet.align_image_to_collision(
            self.sprite,
            self.rect,
            self.anchor,
            (self.c_offset_x, self.c_offset_y)
        )

    def draw(self, tela, cam_x=0, cam_y=0):
        
        if self.sword and self.scene and self.scene.Entities_colision_debug:
                    
            self.sword.desenhar(tela,cam_x, cam_y)  # Desenha a espada, se existir
        
        # Calcula a posição visual na tela aplicando o deslocamento da câmera
        rect_img_tela = pygame.Rect(
            self.image_rect.x - cam_x,
            self.image_rect.y - cam_y,
            self.image_rect.width,
            self.image_rect.height
        )
        tela.blit(self.sprite, rect_img_tela)

        if not self.scene:
            return  # Se a cena não estiver definida, não faz nada
        if self.scene.All_colision_debug or self.scene.Entities_colision_debug:
            rect_c_tela = pygame.Rect(self.rect.x - cam_x, self.rect.y - cam_y, self.rect.width, self.rect.height)
            pygame.draw.rect(tela, (255, 0, 0), rect_c_tela, 1)

    def usar_nigiri(self, percentual_cura=10):
        if self.nigiris <= 0:
            print("Sem nigiris restantes")
            return False
        if self.vida == self.vida_maxima:
            print("Vida já está cheia")
            return False
        else:
            self.nigiris -= 1
            cura = int(self.vida_maxima * percentual_cura) // 100
            self.vida = min(self.vida_maxima, self.vida + cura)
            print(f"Nigiri consumido! + {cura} HP! {self.nigiris} restantes")
            self.scene.sfx.tocar_nigiri()
            return True
