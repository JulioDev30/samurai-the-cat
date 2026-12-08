import pygame
from Animation import Animation
from config import TILE_SIZE, COR_INIMIGO, SALA_LARGURA_TILES, SALA_ALTURA_TILES, TILES_ESPECIAIS, TILES_MEIO_SOLIDOS

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from scene import Scene
    
import spritesheet

class Enemy:
    def __init__(self, x, y):
        
        self.width = 64
        self.height = 64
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

        self.vida = 10  # Vida inicial do inimigo
        self.cor = COR_INIMIGO  # Cor do inimigo, definida no arquivo de configuração
        
        self.scene: Scene|None = None  # Referência à cena atual, será definida externamente
        
        sprite_sheet = spritesheet.Spritesheet("assets/sprites/sprites_inimigos/sprites_inimigo.png")
        self.sprite = sprite_sheet.get_scaled_image(0, 0, self.width, self.height, self.scale)
        
        self.vivo = True  # Estado de vida do inimigo, inicialmente vivo
        
        self.anchor = spritesheet.Anchor.BOTTOM_CENTER
        spritesheet.set_rect_anchor(self.rect, (x, y), self.anchor)
        
        # IMPORTANTE: Atualiza pos_x e pos_y com o novo topleft calculado pela âncora
        self.pos_x = float(self.rect.x)
        self.pos_y = float(self.rect.y)

        self.vel_y = 0.0
        self.gravidade = 1980.0
        self.vel_terminal = 900.5
        
        self.animations = {
            "idle": Animation(sprite_sheet.get_animation_frames(0, 0, self.width, self.height, 1, self.scale), frame_duration=0.1),
            "walking_left": Animation(sprite_sheet.get_flipped_animation_frames(64, 0, self.width, self.height, 2, self.scale), frame_duration=0.1),
            "walking_right": Animation(sprite_sheet.get_animation_frames(64, 0, self.width, self.height, 2, self.scale), frame_duration=0.1),
            # Adicione outras animações aqui conforme necessário
        }
        
        self.current_animation = self.animations["idle"]
        
        self.image_rect = spritesheet.align_image_to_collision(self.sprite, self.rect, self.anchor)
        
        self.atk_cooldown = 1.0  # Cooldown de ataque em segundos
        self.atk_timer = 0.0  # Timer para controlar o cooldown de ataque
        self.atacou = False  # Flag para indicar se o inimigo atacou recentemente
        
    def set_sprite_and_sprite_sheet(self, sprite_sheet_path, sprite_x, sprite_y, sprite_width, sprite_height):
        sprite_sheet = spritesheet.Spritesheet(sprite_sheet_path)
        self.sprite = sprite_sheet.get_scaled_image(sprite_x, sprite_y, sprite_width, sprite_height, self.scale)
        
    def new_animations(self,Animation_dict:dict[str, Animation]):
        self.animations = Animation_dict
        self.current_animation = self.animations["idle"] # type: ignore


    def die(self):
        self.cor = (0, 255, 0)  # Muda a cor do inimigo para preto quando ele morre
        self.vivo = False  # Marca o inimigo como morto
    def take_damage(self, amount):
        if not self.vivo:
            return  # Se o inimigo já estiver morto, não faz nada
        print(f"Inimigo recebeu {amount} de dano.")
        self.vida -= amount
        if self.vida <= 0:
            self.vida = 0
            self.die()  # Chama o método de morte quando a vida chega a zero, para evitar matar o inimigo mais de uma vez
            print(self.__hash__())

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
                            if tipo not in TILES_ESPECIAIS: 
                                if tipo not in TILES_MEIO_SOLIDOS:
                                    rect = pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE, TILE_SIZE, TILE_SIZE)
    
                                else:
                                    rect = pygame.Rect(base_x + tx * TILE_SIZE, base_y + ty * TILE_SIZE, TILE_SIZE, TILE_SIZE // 2)
                                tiles.append((tipo, rect, sala, tx, ty))
            return tiles
            
    def atualizar(self, dt):
        if not self.vivo:
            return  # Se o inimigo estiver morto, não atualiza nada
        if self.scene is not None and self.scene.jogador is not None:
            x_jogador = self.scene.jogador.rect.centerx
            x_inimigo = self.rect.centerx
            if x_jogador > x_inimigo:
                direcao_x = 1
            elif x_jogador < x_inimigo:
                direcao_x = -1
            else:
                direcao_x = 0
            if direcao_x > 0:
                sensor_x = self.rect.right + 4
            elif direcao_x < 0:
                sensor_x = self.rect.left - 8
            else:
                sensor_x = self.rect.centerx

            sensor = pygame.Rect(sensor_x, self.rect.bottom + 2, 4, 8)

            tiles_proximos = self.obter_tiles_proximos(self.scene.salas)
            tem_chao = False

            for tipo, tile_rect, sala, tx, ty in tiles_proximos:
                if tipo > 0 and sensor.colliderect(tile_rect):
                    tem_chao = True

            if not tem_chao:
                
                direcao_x = 0

            velocidade = 150
            self.pos_x += direcao_x * velocidade * dt
            self.rect.x = int(self.pos_x)
            tiles = self.obter_tiles_proximos(self.scene.salas)
            for tipo, tile_rect, sala, tx, ty in tiles:
                if tipo > 0 and tipo not in TILES_MEIO_SOLIDOS and self.rect.colliderect(tile_rect):
                    if direcao_x > 0:
                        self.rect.right = tile_rect.left
                    elif direcao_x < 0:
                        self.rect.left = tile_rect.right
                    self.pos_x = float(self.rect.x)
            self.vel_y = min(self.vel_y + self.gravidade * dt, self.vel_terminal) 
            fundo_anterior = self.rect.bottom
            self.pos_y += self.vel_y * dt
            self.rect.y = int(self.pos_y)
            tiles = self.obter_tiles_proximos(self.scene.salas)
            for tipo, tile_rect, sala, tx, ty in tiles:
                if tipo > 0 and tipo not in TILES_MEIO_SOLIDOS and self.rect.colliderect(tile_rect):
                    if self.vel_y > 0:
                        self.rect.bottom = tile_rect.top
                        self.vel_y = 0
                        self.pos_y = float(self.rect.y)
        
        if self.atk_timer > 0:
            self.atk_timer -= dt
        
        if self.atk_timer <= 0 and not self.atacou:
            self.atacou = True
            self.atk_timer = self.atk_cooldown  # Reinicia o cooldown

        if self.scene :  # Verifica se a cena e a lista de entidades existem
            for entidade in self.scene.entidades:
                if entidade is not self and not isinstance(entidade, Enemy) and self.rect.colliderect(entidade.rect):
                    if hasattr(entidade, 'take_damage'):
                        if self.atacou:
                            entidade.take_damage(10)  # Causa 1 de dano à entidade
                            print(f"Inimigo {self.__hash__()} atacou a entidade {entidade.__hash__()}.")
                            self.atacou = False  # Reseta a flag de ataque
        else:
            print("Cena não definida para o inimigo.")


        self.image_rect = spritesheet.align_image_to_collision(
                    self.sprite, 
                    self.rect, 
                    self.anchor, 
                    (self.c_offset_x, self.c_offset_y)
                )
        self.current_animation.update(dt)
        self.sprite = self.current_animation.get_current_frame()
        
    def draw(self, tela, cam_x = 0, cam_y = 0):
        if not self.vivo:
            return  # Se o inimigo estiver morto, não desenha nada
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