from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from scene import Scene
import pygame
import spritesheet

class Coletavel:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.rect = pygame.Rect(x, y, 16, 16)  # Define o tamanho do coletável
        self.scene: Scene|None = None  # Referência à cena atual, será definida externamente
        self.coletado = False
        sprite_sheet = spritesheet.Spritesheet("assets/sprites/Coletaveis/Moeda_coletavel.png")
        self.sprite = sprite_sheet.get_scaled_image(0, 0, 91, 93, 0.3)

    def atualizar(self, dt):
        pass  # Aqui você pode adicionar lógica para atualizar o coletável, se necessário

    def draw(self, tela, cam_x = 0, cam_y = 0):
        if self.coletado:
            return  # Não desenha se o coletável já foi coletado
        #rect_tela = pygame.Rect(self.rect.x - cam_x, self.rect.y - cam_y, self.rect.width, self.rect.height)
        #Stela.blit(pygame.image.load("assets/sprites/Coletaveis/Moeda_coletavel.png"), rect_tela)  # Desenha o coletável como uma imagem
        rect_img_tela = pygame.Rect(
                    self.rect.x - cam_x, 
                    self.rect.y - cam_y, 
                    16, 
                    16
                )
        tela.blit(self.sprite, rect_img_tela)