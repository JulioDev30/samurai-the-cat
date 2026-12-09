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
            "Enemy": 20,    # Dano causado ao inimigo
            "Boss": 30    # Dano causado ao boss
        }
        self.atk = True  # Variável para controlar se o ataque está ativo ou não
        self.atingidos = set()  # Conjunto para armazenar os inimigos atingidos
        self.tempo_efetivo: list[float] = [0.2, 0.8]  # Intervalo de tempo em que o ataque é efetivo (20% a 80% da duração)


    def get_area(self):
        return self.rect.width, self.rect.height

    def set_area(self, largura, altura):
        self.rect.width = largura
        self.rect.height = altura

    def inicar_ataque(self):
        self.atk = True
        self.ativo = True
        self.tempo_restante = self.duracao
        self.atingidos.clear()

    def Attack(self):
        if self.owner is None:
            return False  # Se não houver dano, não há colisão a verificar

        acertou_alguem = False
        for other in self.others:
            if other == self.owner:
                continue  # Ignora o próprio atacante
            if other in self.atingidos:
                continue
            if hasattr(other,"vivo") and not other.vivo:
                continue  # Ignora inimigos mortos
            if self.rect.colliderect(other.rect) and hasattr(other, 'take_damage'):
                dano = self.damage.get(type(other).__name__, 0)  # .get evita erro se a chave não existir
                if not other.take_damage(dano):
                    continue
                self.atingidos.add(other)
                acertou_alguem = True

                if hasattr(self.owner, "aplicar_roubo_de_vida"):
                    self.owner.aplicar_roubo_de_vida()

                if hasattr(self.owner, "particulas"):
                    direcao = getattr(self.owner, "last_dir_x", 1)
                    self.owner.particulas.emitir_impacto_espada(
                        other.rect.centerx,
                        other.rect.centery,
                        direcao=direcao,
                    )

        return acertou_alguem


    def atualizar(self, dt):
        if self.atk:
            self.tempo_restante -= dt
            # ataque só é efetivo entre 20% e 80% do tempo de duração
            if self.tempo_efetivo[0] * self.duracao <= self.tempo_restante <= self.tempo_efetivo[1] * self.duracao:
                self.Attack()

            # Fim total do ataque
            if self.tempo_restante <= 0:
                self.atk = False
                self.ativo = False
                self.tempo_restante = self.duracao
                self.atingidos.clear()

    def desenhar(self, tela,cam_x=0, cam_y=0):
        if self.ativo:
            rect_tela = pygame.Rect(self.rect.x - cam_x, self.rect.y - cam_y, self.rect.width, self.rect.height)
            pygame.draw.rect(tela, (255, 0, 0), rect_tela)
