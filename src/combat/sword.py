from combat.melee import Melee
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from player import Player
    from enemy import Enemy


class Sword(Melee):
    def __init__(self, owner, x, y, largura, altura, duracao):
        super().__init__(x, y, largura, altura, duracao)
        self.owner = owner
        self.dano_base = 20
        dano_jogador = getattr(owner, "dano", 10)
        self.damage = {
            "Player": dano_jogador,  # Dano causado ao jogador (dinâmico por fase quando owner é Enemy)
            "Enemy": self._calcular_dano_enemy,    # Dano causado ao inimigo
            "Boss": 30               # Dano causado ao boss
        }
        self.knockback_x: float = 0.0
        self.knockback_y: float = -220.0
        self.knockback_duracao: float = 0.22
        self._alvos_atingidos_golpe: set[int] = set()
        self.atk = False    # Variável para controlar se o ataque está ativo ou não
        self.ativo = False  # Variável para controlar se o ataque está ativo ou não

    def _calcular_dano_enemy(self) -> int:
        from coletaveis.aneis import calcular_dano_critico

        if self.owner is None:
            return self.dano_base
        bonus_base = getattr(self.owner, "bonus dano", 0)
        bonus_upgrade = getattr(self.owner, "bonus_dano_upgrade", 0)
        dano_com_anel = calcular_dano_critico(getattr(self.owner, "aneis", []), self.dano_base)
        return self.dano_base + bonus_base + bonus_upgrade + dano_com_anel

    def Atk(self):
        if not self.atk:
            self._alvos_atingidos_golpe.clear()
            self.damage["Enemy"] = self._calcular_dano_enemy()
            if hasattr(self.owner, "aneis"):
                print(f"[TESTE] Dano do golpe: {self.damage['Enemy']} | Anéis: {self.owner.aneis}")
            self.atk = True
            self.ativo = True

    def atualizar(self, dt):
        if self.owner is not None and hasattr(self.owner, "dano"):
            self.damage["Player"] = self.owner.dano

        super().atualizar(dt)
        if self.owner is None:
            return  # Se não houver dono, não há colisão a verificar

        if self.owner.last_dir_x > 0:  # Se estiver virado para a direita
            self.rect.topleft = (self.owner.rect.right - self.rect.width / 2, self.owner.rect.top)
            self.rect.width = self.owner.rect.width * 2
            self.rect.height = self.owner.rect.height
        else:  # Se estiver virado para a esquerda
            self.rect.topright = (self.owner.rect.left + self.rect.width / 2, self.owner.rect.top)
            self.rect.width = self.owner.rect.width * 2
            self.rect.height = self.owner.rect.height

        if not self.ativo:
            self._alvos_atingidos_golpe.clear()
            return

        if self.knockback_x > 0 and getattr(self, "others", None):
            for alvo in self.others:
                if alvo is None or alvo is self.owner or not getattr(alvo, "vivo", False):
                    continue
                if id(alvo) in self._alvos_atingidos_golpe:
                    continue
                if hasattr(alvo, "rect") and hasattr(alvo, "aplicar_knockback") and self.rect.colliderect(alvo.rect):
                    self._alvos_atingidos_golpe.add(id(alvo))
                    dir_kb = 1 if alvo.rect.centerx >= self.owner.rect.centerx else -1
                    alvo.aplicar_knockback(
                        dir_kb * self.knockback_x,
                        self.knockback_y,
                        self.knockback_duracao,
                    )