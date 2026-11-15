from melee import Melee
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
        if self.ativo:
            # Atualiza a posição do ataque corpo a corpo com base na posição do jogador
            # Centraliza perfeitamente na vertical
            self.rect.centery = self.owner.rect.centery

            # Posiciona na esquerda ou na direita baseado para onde o dono está olhando
            if self.owner.last_dir_x >0:  # (Substitua pela variável de direção do seu jogo)
                self.rect.left = self.owner.rect.right
            else:
                self.rect.right = self.owner.rect.left

            
        