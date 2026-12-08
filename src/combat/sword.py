from combat.melee import Melee
from typing import TYPE_CHECKING
if TYPE_CHECKING:
    from player import Player
    from enemy import Enemy


class Sword(Melee):
    def __init__(self,owner, x, y, largura, altura, duracao):
        super().__init__(x, y, largura, altura, duracao)
        self.owner = owner
        self.dano_base = 25
        self.damage = {
            "Player": 10,  # Dano causado ao jogador
            "Enemy": self._calcular_dano_enemy    # Dano causado ao inimigo
        }
        self.owner = owner  # Define o jogador como o dono do ataque corpo a corpo
        self.atk = False  # Variável para controlar se o ataque está ativo ou não
        self.ativo = False  # Variável para controlar se o ataque está ativo ou não

    def _calcular_dano_enemy(self) -> int:
        from coletaveis.aneis import calcular_dano_critico

        if self.owner is None:
            return self.dano_base
        bonus_base = getattr(self.owner, "bonus dano", 0)
        dano_com_anel = calcular_dano_critico(getattr(self.owner, "aneis", []), self.dano_base)
        return self.dano_base + bonus_base + dano_com_anel
      
    def Atk(self):
        if not self.atk:
            self.damage["Enemy"] = self._calcular_dano_enemy()
            if hasattr(self.owner, "aneis"):
                print(f"[TESTE] Dano do golpe: {self.damage['Enemy']} | Anéis: {self.owner.aneis}")
            self.atk = True
            self.ativo = True
            
    def atualizar(self, dt):
        super().atualizar(dt)
        if self.owner is None:
            return  # Se não houver dono, não há colisão a verificar
        if self.owner.last_dir_x > 0:  # Se o jogador estiver virado para a direita
            self.rect.topleft = (self.owner.rect.right-self.rect.width/2, self.owner.rect.top) # Posiciona a espada à direita do jogador
            self.rect.width = self.owner.rect.width *2# Ajusta a largura da espada para ser igual à largura do jogador
            self.rect.height = self.owner.rect.height # Ajusta a altura da espada para ser igual à altura do jogador
        else:  # Se o jogador estiver virado para a esquerda
            self.rect.topright = (self.owner.rect.left+self.rect.width/2, self.owner.rect.top)
            self.rect.width = self.owner.rect.width*2 # Ajusta a largura da espada para ser igual à largura do jogador
            self.rect.height = self.owner.rect.height # Ajusta a altura da espada para ser igual à altura do jogador