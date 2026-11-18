import pygame
from config import TILE_SIZE, COR_INIMIGO,ALL_COLISION_DEBUG, ENTITIES_colision_DEBUG

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from scene import Scene

class Enemy:
    def __init__(self, x, y):
        self.rect = pygame.Rect(x, y, 16, 24)
        self.vida = 10  # Vida inicial do inimigo
        self.cor = COR_INIMIGO  # Cor do inimigo, definida no arquivo de configuração
        
        self.scene: Scene|None = None  # Referência à cena atual, será definida externamente
        self.vivo = True  # Estado de vida do inimigo, inicialmente vivo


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
        
    def draw(self, tela, cam_x = 0, cam_y = 0):
        rect_tela = pygame.Rect(self.rect.x - cam_x, self.rect.y - cam_y, self.rect.width, self.rect.height)
        pygame.draw.rect(tela, self.cor, rect_tela)  # Desenha o inimigo como um retângulo vermelho
        if not self.scene:
            return  # Se a cena não estiver definida, não faz nada
        if self.scene.All_colision_debug or self.scene.Entities_colision_debug:
            rect_c_tela = pygame.Rect(self.rect.x - cam_x, self.rect.y - cam_y, self.rect.width, self.rect.height)
            pygame.draw.rect(tela, (255, 0, 0), rect_c_tela, 1)