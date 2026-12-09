import math
import random
import pygame


class Particula:
    def __init__(
        self,
        x: float,
        y: float,
        vx: float,
        vy: float,
        cor: tuple,
        tamanho: float,
        vida: float,
        gravidade: float = 450.0,
        tipo: str = "quadrado",
        arrasto: float = 1.0,
    ):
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
        self.tipo = tipo
        self.arrasto = arrasto

    def atualizar(self, dt: float) -> bool:
        """Atualiza posição e tempo de vida. Retorna False quando a partícula morre."""
        self.vida -= dt
        if self.vida <= 0:
            return False

        self.vx *= self.arrasto
        self.vy = self.vy * self.arrasto + self.gravidade * dt
        self.x += self.vx * dt
        self.y += self.vy * dt

        proporcao = max(0.0, self.vida / self.vida_max)
        if self.tipo == "anel":
            # O anel cresce conforme perde vida
            self.tamanho = self.tamanho_inicial + (1.0 - proporcao) * 28.0
        else:
            self.tamanho = max(1.0, self.tamanho_inicial * proporcao)
        return True

    def desenhar(self, tela: pygame.Surface, cam_x: float = 0, cam_y: float = 0):
        proporcao = max(0.0, self.vida / self.vida_max)
        alpha = int(255 * proporcao)
        px = int(self.x - cam_x)
        py = int(self.y - cam_y)

        if self.tipo == "anel":
            raio = max(2, int(self.tamanho))
            tam = raio * 2 + 4
            centro = tam // 2
            surf = pygame.Surface((tam, tam), pygame.SRCALPHA)
            pygame.draw.circle(surf, (*self.cor[:3], int(alpha * 0.85)), (centro, centro), raio, 2)
            tela.blit(surf, (px - centro, py - centro))
            return

        if self.tipo == "estrela":
            raio = max(2, int(self.tamanho))
            tam = raio * 2 + 2
            centro = tam // 2
            surf = pygame.Surface((tam, tam), pygame.SRCALPHA)
            cor_alpha = (*self.cor[:3], alpha)

            # Cruz principal + brilho central branco
            pygame.draw.line(surf, cor_alpha, (centro - raio, centro), (centro + raio, centro), 1)
            pygame.draw.line(surf, cor_alpha, (centro, centro - raio), (centro, centro + raio), 1)
            pygame.draw.circle(surf, (255, 255, 245, alpha), (centro, centro), 1)
            tela.blit(surf, (px - centro, py - centro))
            return

        lado = int(self.tamanho)
        surf = pygame.Surface((lado, lado), pygame.SRCALPHA)
        surf.fill((*self.cor[:3], alpha))
        tela.blit(surf, (int(px - lado / 2), int(py - lado / 2)))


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

    def emitir_coleta_moeda(self, x: float, y: float, quantidade: int = 18):
        """Efeito de coleta: anel de luz dourada + explosão ascendente de estrelinhas e faíscas."""
        cores_ouro = [
            (255, 250, 200),  # Flash branco-dourado
            (255, 225, 80),   # Ouro brilhante
            (245, 185, 35),   # Ouro intenso
            (215, 140, 20),   # Âmbar/bronze
        ]

        # 1. Anel de luz que expande rápido no ponto da coleta
        self.particulas.append(
            Particula(
                x=x,
                y=y,
                vx=0.0,
                vy=0.0,
                cor=(255, 235, 110),
                tamanho=4.0,
                vida=0.26,
                gravidade=0.0,
                tipo="anel",
            )
        )

        # 2. Explosão radial que sobe em fonte e desacelera no ar
        for i in range(quantidade):
            angulo = (math.tau / quantidade) * i + random.uniform(-0.2, 0.2)
            velocidade = random.uniform(80.0, 190.0)
            vx = math.cos(angulo) * velocidade
            vy = math.sin(angulo) * velocidade - random.uniform(60.0, 130.0)

            cor = random.choice(cores_ouro)
            tipo = "estrela" if i % 2 == 0 else "quadrado"
            tamanho = random.uniform(4.0, 6.5) if tipo == "estrela" else random.uniform(3.0, 5.0)
            vida = random.uniform(0.32, 0.55)

            self.particulas.append(
                Particula(
                    x=x,
                    y=y,
                    vx=vx,
                    vy=vy,
                    cor=cor,
                    tamanho=tamanho,
                    vida=vida,
                    gravidade=190.0,
                    tipo=tipo,
                    arrasto=0.94,
                )
            )

    def emitir_pulo_chao(self, x: float, y: float, quantidade: int = 8):
        """Poeira nos pés ao pular do chão"""
        cores_poeira = [
            (215, 210, 195),
            (185, 180, 165),
            (155, 165, 140),
        ]

        for i in range(quantidade):
            lado = -1 if i % 2 == 0 else 1
            vx = lado * random.uniform(35.0, 115.0)
            vy = random.uniform(-45.0, -10.0)
            self.particulas.append(
                Particula(
                    x=x + random.uniform(-6, 6),
                    y=y - random.uniform(0, 3),
                    vx=vx,
                    vy=vy,
                    vida=random.uniform(0.18, 0.32),
                    tamanho=random.choice([2, 3, 4]),
                    cor=random.choice(cores_poeira),
                    gravidade=120.0,
                )
            )

    def emitir_pulo_ar(self, x: float, y: float, quantidade: int = 12):
            """Anel de ar/vento sob os pés ao dar pulo duplo no ar."""
            cores_ar = [
                (235, 248, 255),
                (190, 225, 250),
                (150, 200, 240),
            ]
            for i in range(quantidade):
                # Distribui em elipse horizontal achatada (efeito de onda de choque)
                angulo = (2 * math.pi * i) / quantidade
                vx = math.cos(angulo) * random.uniform(75.0, 125.0)
                vy = math.sin(angulo) * random.uniform(14.0, 26.0) + 18.0
                self.particulas.append(
                    Particula(
                        x=x + math.cos(angulo) * 6,
                        y=y + math.sin(angulo) * 2,
                        vx=vx,
                        vy=vy,
                        vida=random.uniform(0.16, 0.26),
                        tamanho=random.choice([2, 3]),
                        cor=random.choice(cores_ar),
                        gravidade=0.0,
                    )
                )

    def emitir_compra(self, x: float, y: float, quantidade: int = 16):
            """Emite brilhos dourados e verdes ao comprar um item ou upgrade na loja."""
            cores_compra = [
                (255, 225, 90),   # Dourado brilhante
                (255, 190, 45),   # Ouro quente
                (110, 235, 145),  # Verde esmeralda claro
                (255, 250, 220),  # Brilho branco-amarelado
            ]
            for i in range(quantidade):
                angulo = random.uniform(0, 2 * math.pi)
                velocidade = random.uniform(45.0, 120.0)
                vx = math.cos(angulo) * velocidade
                # Tendência a subir suavemente
                vy = math.sin(angulo) * velocidade - random.uniform(35.0, 75.0)
                self.particulas.append(
                    Particula(
                        x=x + random.uniform(-10, 10),
                        y=y + random.uniform(-10, 10),
                        vx=vx,
                        vy=vy,
                        vida=random.uniform(0.28, 0.48),
                        tamanho=random.choice([2, 3, 4]),
                        cor=random.choice(cores_compra),
                        gravidade=-40.0,  # Flutua levemente para cima antes de sumir
                    )
                )
    def atualizar(self, dt: float):
        self.particulas = [p for p in self.particulas if p.atualizar(dt)]

    def desenhar(self, tela: pygame.Surface, cam_x: float = 0, cam_y: float = 0):
        for p in self.particulas:
            p.desenhar(tela, cam_x, cam_y)

    #Particulas do boss
    def emitir_onda_choque_boss(self, x: float, y: float, furia: bool = False):
            """Explosão de poeira + elipse de impacto no chão (semelhante ao pulo do player, em escala de boss)."""
            cores_poeira = [
                (235, 225, 205),
                (200, 185, 165),
                (165, 150, 135),
            ]
            cores_energia = [
                (255, 245, 210),
                (255, 185, 85),
                (255, 110, 45) if furia else (255, 150, 60),
            ]

            # 1. Poeira pesada espalhando pelos dois lados nos pés do boss (estilo emitir_pulo_chao)
            qtd_poeira = 22 if furia else 16
            for i in range(qtd_poeira):
                lado = -1 if i % 2 == 0 else 1
                vx = lado * random.uniform(70.0, 240.0)
                vy = random.uniform(-110.0, -20.0)
                self.particulas.append(
                    Particula(
                        x=x + random.uniform(-18, 18),
                        y=y - random.uniform(0, 5),
                        vx=vx,
                        vy=vy,
                        cor=random.choice(cores_poeira),
                        tamanho=random.choice([3, 4, 5]),
                        vida=random.uniform(0.28, 0.48),
                        gravidade=260.0,
                        arrasto=0.95,
                    )
                )

            # 2. Elipse horizontal achatada de onda de choque (estilo emitir_pulo_ar)
            qtd_elipse = 24 if furia else 18
            for i in range(qtd_elipse):
                angulo = (math.tau * i) / qtd_elipse
                vx = math.cos(angulo) * random.uniform(150.0, 260.0)
                vy = math.sin(angulo) * random.uniform(14.0, 28.0) - 8.0
                self.particulas.append(
                    Particula(
                        x=x + math.cos(angulo) * 14,
                        y=y - 4 + math.sin(angulo) * 3,
                        vx=vx,
                        vy=vy,
                        cor=random.choice(cores_energia),
                        tamanho=random.choice([3, 4]),
                        vida=random.uniform(0.22, 0.36),
                        gravidade=40.0,
                        arrasto=0.93,
                    )
                )

    def emitir_rastro_onda_boss(self, x: float, y: float, dir_x: int, furia: bool = False):
            """Partículas rasteiras de poeira e faíscas enquanto a onda de choque desliza pelo chão."""
            cores_rastro = [
                (255, 235, 175),
                (255, 165, 65),
                (225, 210, 190),
                (255, 95, 40) if furia else (255, 130, 50),
            ]
            for _ in range(2):
                vx = -dir_x * random.uniform(25.0, 85.0) + random.uniform(-15.0, 15.0)
                vy = random.uniform(-75.0, -15.0)
                self.particulas.append(
                    Particula(
                        x=x + random.uniform(-8, 8),
                        y=y - random.uniform(0, 6),
                        vx=vx,
                        vy=vy,
                        cor=random.choice(cores_rastro),
                        tamanho=random.choice([2, 3, 4]),
                        vida=random.uniform(0.16, 0.28),
                        gravidade=220.0,
                        arrasto=0.94,
                    )
                )
    def emitir_frente_onda_choque(self, x: float, y: float, dir_x: int, furia: bool = False):
        """Forma a crista visual da onda de choque rasteira usando apenas partículas."""
        cores_poeira = [
            (240, 232, 215),
            (210, 195, 175),
            (175, 160, 145),
        ]
        cores_crista = [
            (255, 250, 225),
            (255, 200, 95),
            (255, 95, 45) if furia else (255, 140, 55),
        ]

        # 1. Pluma de poeira levantando do chão na frente da onda
        for _ in range(4):
            vx = dir_x * random.uniform(20.0, 95.0) + random.uniform(-25.0, 25.0)
            vy = random.uniform(-125.0, -35.0)
            self.particulas.append(
                Particula(
                    x=x + random.uniform(-10, 10),
                    y=y - random.uniform(0, 10),
                    vx=vx,
                    vy=vy,
                    cor=random.choice(cores_poeira),
                    tamanho=random.choice([3, 4, 5]),
                    vida=random.uniform(0.18, 0.30),
                    gravidade=340.0,
                    arrasto=0.93,
                )
            )

        # 2. Núcleo energético / faíscas da crista da onda
        for _ in range(3):
            vx = dir_x * random.uniform(40.0, 130.0)
            vy = random.uniform(-95.0, -15.0)
            self.particulas.append(
                Particula(
                    x=x + dir_x * random.uniform(0, 8),
                    y=y - random.uniform(2, 18),
                    vx=vx,
                    vy=vy,
                    cor=random.choice(cores_crista),
                    tamanho=random.choice([2, 3, 4]),
                    vida=random.uniform(0.12, 0.22),
                    gravidade=180.0,
                    arrasto=0.92,
                )
            )