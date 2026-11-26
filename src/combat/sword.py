from combat.melee import Melee
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from player import Player
    from enemy import Enemy


class Sword(Melee):
    def __init__(self,owner, x, y, largura, altura, duracao):
        super().__init__(x, y, largura, altura, duracao)
        self.damage = {
            "Player": 15,  # Dano causado ao jogador
            "Enemy": 25    # Dano causado ao inimigo
        }
        self.owner = owner  # Define o jogador como o dono do ataque corpo a corpo
        self.atk = False  # Variável para controlar se o ataque está ativo ou não
        self.ativo = False  # Variável para controlar se o ataque está ativo ou não
        
    def Atk(self):
        if not self.atk:
            self.atk = True
            self.ativo = True
            
    def atualizar(self, dt):
        super().atualizar(dt)
        if self.owner is None:
            return  # Se não houver dono, não há colisão a verificar
        if self.owner.last_dir_x > 0:  # Se o jogador estiver virado para a direita
            self.rect.topleft = (self.owner.rect.right, self.owner.rect.top)
            self.rect.width = self.owner.rect.width
            self.rect.height = self.owner.rect.height
        else:  # Se o jogador estiver virado para a esquerda
            self.rect.topright = (self.owner.rect.left, self.owner.rect.top)
            self.rect.width = self.owner.rect.width
            self.rect.height = self.owner.rect.height
                