import pygame
from arte_e_animacao.Animation import Animation
from config import TILE_SIZE, COR_INIMIGO
from drops import gerar_drop
from typing import TYPE_CHECKING
from combat.sword import Sword

if TYPE_CHECKING:
    from scene import Scene
    
import arte_e_animacao.spritesheet as spritesheet

from colisao import obter_tiles_proximos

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

        self.speed = 100.0
        self.vel_x = 0.0
        self.vel_y = 0.0
        self.pos_x = float(x)
        self.pos_y = float(y)
        
        self.last_dir_x = 0

        self.gravidade = 1980.0
        self.vel_terminal = 900.5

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
        
        
        self.raio_perceguicao = 500  # Raio de percepção do inimigo em pixels
        self.perto = False  # Flag para indicar se o jogador está próximo do inimigo
        
        self.image_rect = spritesheet.align_image_to_collision(self.sprite, self.rect, self.anchor)
        self.sword = Sword(self, x, y, self.c_width - 30, self.c_height, 0.4)
        self.atacando = False
        
    def set_sprite_and_sprite_sheet(self, sprite_sheet_path, sprite_x, sprite_y, sprite_width, sprite_height):
        sprite_sheet = spritesheet.Spritesheet(sprite_sheet_path)
        self.sprite = sprite_sheet.get_scaled_image(sprite_x, sprite_y, sprite_width, sprite_height, self.scale)
        
    def new_animations(self,Animation_dict:dict[str, Animation]):
        self.animations = Animation_dict
        self.current_animation = self.animations["idle"] # type: ignore


    def die(self):
        self.cor = (0, 255, 0)  # Muda a cor do inimigo para preto quando ele morre
        self.vivo = False  # Marca o inimigo como morto
        gerar_drop(self.scene, self.rect.centerx, self.rect.centery)
    def take_damage(self, amount):
        if not self.vivo:
            return  # Se o inimigo já estiver morto, não faz nada
        print(f"Inimigo recebeu {amount} de dano.")
        self.vida -= amount
        if self.vida <= 0:
            self.vida = 0
            self.die()  # Chama o método de morte quando a vida chega a zero, para evitar matar o inimigo mais de uma vez
            print(self.__hash__())
            
    def atualizar(self, dt):
        if not self.vivo:
            return  # Se o inimigo estiver morto, não atualiza nada
        
        if not self.scene or not self.scene.jogador:
            return  # Se a cena ou o jogador não estiver definido, não atualiza nada
        
        if self.sword:
            self.sword.others = self.scene.entidades#type: ignore
            self.sword.atualizar(dt)
                
        distancia_x = self.scene.jogador.rect.centerx - self.rect.centerx
        distancia_y = self.scene.jogador.rect.centery - self.rect.centery
        
        if abs(distancia_x) <= self.raio_perceguicao and abs(distancia_y) <= self.raio_perceguicao:
            self.perto = True
            if distancia_x < 0:
                self.last_dir_x = -1
                self.current_animation = self.animations["walking_left"]
                self.vel_x = -self.speed  # Move para a esquerda
            elif distancia_x > 0:
                self.last_dir_x = 1
                self.current_animation = self.animations["walking_right"]
                self.vel_x = self.speed  # Move para a direita
        else:
            self.perto = False
            self.vel_x = 0.0
            self.vel_y = 0.0
            self.current_animation = self.animations["idle"]
                
                
        tiles = obter_tiles_proximos(self, self.scene.salas)
        chao = [
            tile_rect
            for tipo, tile_rect, sala, _, _ in tiles
            if tipo > 0 and tipo not in sala.tiles_especiais["todos"]
        ]

        pe_y = self.rect.bottom
        proximo_centro_x = int(self.pos_x + self.vel_x * dt) + self.rect.width // 2

        tem_apoio = any(
            tile.top == pe_y
            and tile.left < self.rect.right
            and tile.right > self.rect.left
            for tile in chao
        )
        tem_apoio_no_proximo_passo = any(
            tile.top == pe_y and tile.left <= proximo_centro_x < tile.right
            for tile in chao
        )

        if self.vel_x != 0 and tem_apoio and not tem_apoio_no_proximo_passo:
            self.vel_x = 0.0
            self.current_animation = self.animations["idle"]
                
        self.pos_x += self.vel_x * dt
        self.rect.x = int(self.pos_x)
        assert self.scene is not None
        tiles = obter_tiles_proximos(self, self.scene.salas)


        for tipo, tile_rect, sala, tx, ty in tiles:
            T_especiais = sala.tiles_especiais
            if tipo > 0 and tipo not in T_especiais["todos"] and self.rect.colliderect(tile_rect):
                if self.vel_x > 0:
                    self.rect.right = tile_rect.left
                elif self.vel_x < 0:
                    self.rect.left = tile_rect.right
                self.pos_x = float(self.rect.x)
                
        self.vel_y = min(self.vel_y + self.gravidade * dt, self.vel_terminal)
        self.pos_y += self.vel_y * dt
        self.rect.y = int(self.pos_y)
        for tipo, tile_rect, sala, tx, ty in tiles:
            T_especiais = sala.tiles_especiais
            if tipo > 0 and tipo not in T_especiais["todos"] and self.rect.colliderect(tile_rect):
                if self.vel_y > 0:
                    self.rect.bottom = tile_rect.top
                elif self.vel_y < 0:
                    self.rect.top = tile_rect.bottom
                self.pos_y = float(self.rect.y)
                
        if abs(distancia_x) <= 50 and abs(distancia_y) <= 50:
            if self.atk_timer > 0:
                self.atk_timer -= dt
                self.atacou = False  # Reseta a flag de ataque quando o cooldown está ativo
                    
            if self.atk_timer <= 0 :
                self.atacou = True
                self.sword.Atk()
                # self.estado = PlayerStates.ATTACKING
                # if self.scene and self.scene.sfx:
                #     print("tocando som de espada")
                #     #self.scene.sfx.tocar_espada()

        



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