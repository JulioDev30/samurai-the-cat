from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from scene import Scene
import pygame
import spritesheet
from config import ALL_COLISION_DEBUG, COLETABLES_COLISION_DEBUG

class Coletavel:
    def __init__(self, x, y,w,h,tipo,scale=0.3):
        self.x = x
        self.y = y
        self.rect = pygame.Rect(x, y, w*scale, h*scale)  # Define o tamanho do coletável
        self.scene: Scene|None = None  # Referência à cena atual, será definida externamente
        self.coletado = False
        self.scale = scale
        self.sprite_sheet: spritesheet.Spritesheet|None = None
        self.sprite: pygame.Surface|None = None


    def coletar(self):
        if not self.coletado:
            self.coletado = True
            # Aqui você pode adicionar lógica para o que acontece quando o coletável é coletado
            # Por exemplo, aumentar a pontuação do jogador, tocar um som, etc.
            print("Coletável coletado!")

    def atualizar(self, dt):
        if not self.scene or not self.scene.jogador:
            return  # Se a cena ou o jogador não estiver definido, não faz nada
        if self.rect.colliderect(self.scene.jogador.rect) and not self.coletado:
            self.coletar()  # Chama o método coletar quando o jogador colide com o coletável
    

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