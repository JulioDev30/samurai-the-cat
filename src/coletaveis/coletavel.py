from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from scene import Scene
import pygame
import spritesheet

class Coletavel:
    def __init__(self, x, y,w,h,tipo):
        self.x = x
        self.y = y
        self.rect = pygame.Rect(x, y, w, h)  # Define o tamanho do coletável
        self.scene: Scene|None = None  # Referência à cena atual, será definida externamente
        self.coletado = False
        sprite_sheet = spritesheet.Spritesheet("assets/sprites/Coletaveis/Moeda_coletavel.png")
        self.sprite = sprite_sheet.get_scaled_image(0, 0, 91, 93, 0.3)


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
        #rect_tela = pygame.Rect(self.rect.x - cam_x, self.rect.y - cam_y, self.rect.width, self.rect.height)
        #Stela.blit(pygame.image.load("assets/sprites/Coletaveis/Moeda_coletavel.png"), rect_tela)  # Desenha o coletável como uma imagem
        rect_img_tela = pygame.Rect(
                    self.rect.x - cam_x, 
                    self.rect.y - cam_y, 
                    self.rect.width, 
                    self.rect.height
                )
        tela.blit(self.sprite, rect_img_tela)