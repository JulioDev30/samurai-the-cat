import math
import pygame
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from player import Player
    from enemy import Enemy

class Melee:
    def __init__(self, x, y, largura, altura, duracao):
        self.rect = pygame.Rect(x, y, largura, altura)
        self.duracao = duracao
        self.tempo_restante = duracao
        self.ativo = True
        self.owner = None  # Referência ao jogador que criou o ataque corpo a corpo
        self.others: list[Player | Enemy] = []  # Lista de outros jogadores ou inimigos que podem ser afetados pelo ataque
        self.damage = {
            "Player": 10,  # Dano causado ao jogador
            "Enemy": 20    # Dano causado ao inimigo
        }
        self.atk = False  # Variável para controlar se o ataque está ativo ou não
        
        
    def get_area(self):
        return self.rect.width, self.rect.height
    
    def set_area(self, largura, altura):
        self.rect.width = largura
        self.rect.height = altura
    def Attack(self): 
        if self.owner is None:
            return False  # Se não houver dano, não há colisão a verificar
        elif self.rect.colliderect(self.owner.rect):
            return False  # Evita colisão com o próprio jogador
        # Verifica colisão com inimigos
        for other in self.others:
            if self.rect.colliderect(other.rect) and hasattr(other, 'vivo'):
                if not other.vivo:
                    continue  # Se o inimigo já estiver morto, não faz nada
            if self.rect.colliderect(other.rect) and hasattr(other, 'take_damage'):
                other.take_damage(self.damage[type(other).__name__])  # Método para o inimigo receber dano
                return True
        return False

    def atualizar(self, dt):
        if self.atk:
            self.tempo_restante -= dt
            if self.tempo_restante <= 0:
                self.Attack()  # Verifica colisão e aplica dano
                self.atk = False
                self.ativo = False
                
                self.tempo_restante = self.duracao  # Reinicia o tempo restante para o próximo ataque

    def desenhar(self, tela,cam_x=0, cam_y=0):
        if self.ativo:
            rect_tela = pygame.Rect(self.rect.x - cam_x, self.rect.y - cam_y, self.rect.width, self.rect.height)
            pygame.draw.rect(tela, (255, 0, 0), rect_tela)