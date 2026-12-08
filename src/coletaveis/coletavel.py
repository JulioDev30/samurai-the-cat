from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from scene import Scene
import pygame
import arte_e_animacao.spritesheet as spritesheet
from subtitle import distancia_ate_jogador
from config import CONTROLES, controle_pressionado


class Coletavel:
    def __init__(self, x, y, w, h, tipo, scale=0.3, requer_interacao=False, distancia_interacao=150):
        self.x = x
        self.y = y
        self.tipo = tipo
        self.width = w
        self.height = h
        self.scale = scale
        self.spr_scale = scale
        self.rect = pygame.Rect(x, y, self.width * scale, self.height * scale)
        self.scene: Scene | None = None
        self.coletado = False
        self.requer_interacao = requer_interacao
        self.distancia_interacao = distancia_interacao
        self._tecla_e_anterior = False
        self.sprite_sheet: spritesheet.Spritesheet | None = None
        self.sprite: pygame.Surface | None = None
        self.anchor = spritesheet.Anchor.BOTTOM_CENTER
        spritesheet.set_rect_anchor(self.rect, (x, y), self.anchor)

    def set_sprite_for_Sprite_sheet(self, sprite_sheet: spritesheet.Spritesheet):
        self.sprite_sheet = sprite_sheet
        self.sprite = self.sprite_sheet.get_scaled_image(0, 0, self.width, self.height, self.spr_scale)

    def coletar(self):
        if not self.coletado:
            self.coletado = True
            print("Coletável coletado!")

    def atualizar(self, dt):
        if self.coletado or not self.scene or not self.scene.jogador:
            return

        jogador = self.scene.jogador

        if self.requer_interacao:
            teclas = pygame.key.get_pressed()
            botoes_mouse = pygame.mouse.get_pressed(num_buttons=5)
            tecla_interagir = controle_pressionado(CONTROLES["interagir"], teclas, botoes_mouse)
            pressionou_interagir = tecla_interagir and not self._tecla_e_anterior
            self._tecla_e_anterior = tecla_interagir

            distancia = distancia_ate_jogador(self, jogador)
            if pressionou_interagir and distancia <= self.distancia_interacao:
                self.coletar()
    

    def draw(self, tela, cam_x = 0, cam_y = 0):
        if self.coletado:
            return  # Não desenha se o coletável já foi coletado
        if not self.sprite:
            return  # Não desenha se o sprite não estiver definido
        #rect_tela = pygame.Rect(self.rect.x - cam_x, self.rect.y - cam_y, self.rect.width, self.rect.height)
        #Stela.blit(pygame.image.load("assets/sprites/Coletaveis/Moeda_coletavel.png"), rect_tela)  # Desenha o coletável como uma imagem
        rect_img_tela = pygame.Rect(
                    self.rect.x - cam_x, 
                    self.rect.y - cam_y, 
                    self.rect.width*self.scale, 
                    self.rect.height*self.scale
                )
        tela.blit(self.sprite, rect_img_tela)
        if not self.scene:
            return  # Se a cena não estiver definida, não faz nada
        if self.scene.All_colision_debug or self.scene.Coletables_colision_debug:
            rect_c_tela = pygame.Rect(self.rect.x - cam_x, self.rect.y - cam_y, self.rect.width, self.rect.height)
            pygame.draw.rect(tela, (0, 255, 0), rect_c_tela, 1)