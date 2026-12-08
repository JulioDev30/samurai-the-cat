import math
import random
import pygame


class Particula:
    def __init__(self, x: float, y: float, vx: float, vy: float, cor: tuple, tamanho: float, vida: float, gravidade: float = 450.0):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.cor = cor
        self.tamanho_inicial = tamanho
        self.tamanho = tamanho
        self.vida_max = vida
        self.vida = vida
        self.gravidade = gravidade

    def atualizar(self, dt: float) -> bool:
        """Atualiza posição e tempo de vida. Retorna False quando a partícula morre."""
        self.vida -= dt
        if self.vida <= 0:
            return False

        self.vy += self.gravidade * dt
        self.x += self.vx * dt
        self.y += self.vy * dt

        # Encolhe gradualmente conforme perde vida
        proporcao = max(0.0, self.vida / self.vida_max)
        self.tamanho = max(1.0, self.tamanho_inicial * proporcao)
        return True

    def desenhar(self, tela: pygame.Surface, cam_x: float = 0, cam_y: float = 0):
        proporcao = max(0.0, self.vida / self.vida_max)
        alpha = int(255 * proporcao)
        lado = int(self.tamanho)

        surf = pygame.Surface((lado, lado), pygame.SRCALPHA)
        surf.fill((*self.cor[:3], alpha))
        tela.blit(surf, (int(self.x - cam_x - lado / 2), int(self.y - cam_y - lado / 2)))


class SistemaParticulas:
    def __init__(self):
        self.particulas: list[Particula] = []

    def emitir_cortes(self, x: float, y: float, direcao: int = 1, quantidade: int = 12):

        cores_corte = [
            (255, 250, 220),  # Branco quente
            (255, 215, 110),  # Dourado
            (170, 230, 255),  # Brilho azulado de aço
        ]

        angulo_base = 0.0 if direcao >= 0 else math.pi

        for _ in range(quantidade):
            angulo = angulo_base + random.uniform(-0.65, 0.65)
            velocidade = random.uniform(140.0, 340.0)
            vx = math.cos(angulo) * velocidade
            vy = math.sin(angulo) * velocidade

            cor = random.choice(cores_corte)
            tamanho = random.uniform(3.0, 6.0)
            vida = random.uniform(0.14, 0.28)

            self.particulas.append(
                Particula(x, y, vx, vy, cor, tamanho, vida, gravidade=80.0)
            )

    def emitir_impacto_espada(self, x: float, y: float, direcao: int = 1, quantidade: int = 16):
        cores_impacto = [
            (235, 45, 45),   # Vermelho vivo
            (180, 20, 30),   # Vermelho escuro
            (255, 110, 90),  # Claro/impacto
            (255, 240, 220), # Brilho central
        ]

        for _ in range(quantidade):
            angulo = random.uniform(0, math.tau)
            velocidade = random.uniform(120.0, 320.0)
            vx = math.cos(angulo) * velocidade + (direcao * 60.0)
            vy = math.sin(angulo) * velocidade - random.uniform(20.0, 90.0)

            cor = random.choice(cores_impacto)
            tamanho = random.uniform(3.5, 7.0)
            vida = random.uniform(0.18, 0.35)

            self.particulas.append(
                Particula(x, y, vx, vy, cor, tamanho, vida, gravidade=380.0)
            )

    def emitir_dano(self, x: float, y: float, quantidade: int = 18):

        cores_dano = [
            (235, 45, 45),   # Vermelho vivo
            (180, 20, 30),   # Vermelho escuro
            (255, 110, 90),  # Claro/impacto
            (255, 240, 220), # Brilho central
        ]

        for _ in range(quantidade):
            angulo = random.uniform(0, math.tau)
            velocidade = random.uniform(90.0, 280.0)
            vx = math.cos(angulo) * velocidade
            vy = math.sin(angulo) * velocidade - random.uniform(40.0, 120.0)

            cor = random.choice(cores_dano)
            tamanho = random.uniform(4.0, 8.0)
            vida = random.uniform(0.25, 0.55)

            self.particulas.append(
                Particula(x, y, vx, vy, cor, tamanho, vida, gravidade=520.0)
            )

    def atualizar(self, dt: float):
        self.particulas = [p for p in self.particulas if p.atualizar(dt)]

    def desenhar(self, tela: pygame.Surface, cam_x: float = 0, cam_y: float = 0):
        for p in self.particulas:
            p.desenhar(tela, cam_x, cam_y)
